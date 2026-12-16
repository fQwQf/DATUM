//! UEFI GPT LBA1 Header & Partition Scanner + Deterministic 5-Host Dual-OS Boot Selector
//! (Supports A20OS Direct-FIT/UEFI, Mainline Linux UEFI ESP, and Tow-Boot USB Mass Storage Mode).

use crate::crc32::crc32_ieee;
use crate::flash_map::EcBootLatch;

pub const LBA_SIZE: usize = 512;
pub const GPT_SIGNATURE: &[u8; 8] = b"EFI PART";

/// Mixed-endian UEFI EFI System Partition Type GUID: C12A7328-F81F-11D2-BA4B-00A0C93EC93B
pub const ESP_TYPE_GUID_LE: [u8; 16] = [
    0x28, 0x73, 0x2A, 0xC1, 0x1F, 0xF8, 0xD2, 0x11,
    0xBA, 0x4B, 0x00, 0xA0, 0xC9, 0x3E, 0xC9, 0x3B,
];

/// Linux / A20OS AArch64 Root Partition Type GUID: B921B045-1DF0-41C3-AF44-4C6F280D3FAE
pub const LINUX_ARM64_ROOT_GUID_LE: [u8; 16] = [
    0x45, 0xB0, 0x21, 0xB9, 0xF0, 0x1D, 0xC3, 0x41,
    0xAF, 0x44, 0x4C, 0x6F, 0x28, 0x0D, 0x3F, 0xAE,
];

/// Basic Data / Preserved User Data Partition Type GUID: 0FC63DAF-8483-4772-8E79-3D69D8477DE4
pub const LINUX_DATA_GUID_LE: [u8; 16] = [
    0xAF, 0x3D, 0xC6, 0x0F, 0x83, 0x84, 0x72, 0x47,
    0x8E, 0x79, 0x3D, 0x69, 0xD8, 0x47, 0x7D, 0xE4,
];

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BootMediumKind {
    ExternalUsbOrMicroSd,
    InternalNvmeOrEmmc,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum BootDecision {
    BootEsp {
        medium: BootMediumKind,
        esp_first_lba: u64,
        esp_last_lba: u64,
    },
    ExposeTowBootUms {
        reason: &'static str,
    },
    EnterParaInstallerRescue {
        reason: &'static str,
    },
}

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct GptSummary {
    pub disk_usable_first_lba: u64,
    pub disk_usable_last_lba: u64,
    pub esp_range: Option<(u64, u64)>,
    pub para_data_range: Option<(u64, u64)>,
    pub root_partitions: usize,
}

fn entry_name_matches_ascii(utf16le_name: &[u8], target: &str) -> bool {
    let mut decoded = [0u8; 36];
    let mut len = 0usize;
    for chunk in utf16le_name.chunks_exact(2) {
        let ch = u16::from_le_bytes([chunk[0], chunk[1]]);
        if ch == 0 {
            break;
        }
        if ch > 0x7F || len >= decoded.len() {
            return false;
        }
        decoded[len] = ch as u8;
        len += 1;
    }
    &decoded[..len] == target.as_bytes()
}

/// Parses and cryptographically validates LBA 1 GPT Header + LBA 2.. Partition Entry Array.
pub fn parse_and_verify_gpt(disk_head: &[u8]) -> Result<GptSummary, &'static str> {
    if disk_head.len() < 4 * LBA_SIZE {
        return Err("disk buffer smaller than 4 LBAs");
    }
    if disk_head[510] != 0x55 || disk_head[511] != 0xAA {
        return Err("missing LBA0 protective MBR 0x55AA signature");
    }

    let hdr = &disk_head[LBA_SIZE..2 * LBA_SIZE];
    if &hdr[0..8] != GPT_SIGNATURE {
        return Err("missing EFI PART signature at LBA1");
    }
    let header_size = u32::from_le_bytes([hdr[12], hdr[13], hdr[14], hdr[15]]) as usize;
    if !(92..=LBA_SIZE).contains(&header_size) {
        return Err("invalid GPT header_size");
    }

    let stored_hdr_crc = u32::from_le_bytes([hdr[16], hdr[17], hdr[18], hdr[19]]);
    let mut hdr_zeroed = [0u8; LBA_SIZE];
    hdr_zeroed[..header_size].copy_from_slice(&hdr[..header_size]);
    hdr_zeroed[16..20].fill(0);
    if crc32_ieee(&hdr_zeroed[..header_size]) != stored_hdr_crc {
        return Err("GPT header CRC32 mismatch");
    }

    let first_usable = u64::from_le_bytes(hdr[40..48].try_into().unwrap());
    let last_usable = u64::from_le_bytes(hdr[48..56].try_into().unwrap());
    let part_entry_lba = u64::from_le_bytes(hdr[72..80].try_into().unwrap()) as usize;
    let num_entries = u32::from_le_bytes(hdr[80..84].try_into().unwrap()) as usize;
    let entry_size = u32::from_le_bytes(hdr[84..88].try_into().unwrap()) as usize;
    let stored_array_crc = u32::from_le_bytes(hdr[88..92].try_into().unwrap());

    if entry_size < 128 || (entry_size % 8) != 0 {
        return Err("invalid GPT partition entry size");
    }
    let array_start = part_entry_lba * LBA_SIZE;
    let array_bytes = num_entries.checked_mul(entry_size).ok_or("GPT array overflow")?;
    if disk_head.len() < array_start + array_bytes {
        return Err("disk buffer truncated before GPT entry array end");
    }

    let entries_slice = &disk_head[array_start..array_start + array_bytes];
    if crc32_ieee(entries_slice) != stored_array_crc {
        return Err("GPT partition entry array CRC32 mismatch");
    }

    let mut esp_range = None;
    let mut para_data_range = None;
    let mut root_partitions = 0usize;
    for i in 0..num_entries {
        let e = &entries_slice[i * entry_size..(i + 1) * entry_size];
        let type_guid = &e[0..16];
        if type_guid.iter().all(|&b| b == 0) {
            continue;
        }
        let first_lba = u64::from_le_bytes(e[32..40].try_into().unwrap());
        let last_lba = u64::from_le_bytes(e[40..48].try_into().unwrap());
        if first_lba < first_usable || last_lba > last_usable || first_lba > last_lba {
            return Err("GPT partition LBA out of usable bounds");
        }
        if type_guid == ESP_TYPE_GUID_LE && esp_range.is_none() {
            esp_range = Some((first_lba, last_lba));
        } else if type_guid == LINUX_ARM64_ROOT_GUID_LE {
            root_partitions += 1;
        }
        if entry_name_matches_ascii(&e[56..128], "PARA_DATA") && para_data_range.is_none() {
            para_data_range = Some((first_lba, last_lba));
        }
    }

    Ok(GptSummary {
        disk_usable_first_lba: first_usable,
        disk_usable_last_lba: last_usable,
        esp_range,
        para_data_range,
        root_partitions,
    })
}

pub fn select_boot_target_with_latch(
    latch: EcBootLatch,
    external_disk_head: Option<&[u8]>,
    internal_disk_head: Option<&[u8]>,
) -> BootDecision {
    match latch {
        EcBootLatch::TowBootUms => {
            return BootDecision::ExposeTowBootUms {
                reason: "Fn+U / 6s SW_PWRON Tow-Boot USB Mass Storage latch asserted",
            };
        }
        EcBootLatch::RescueA20Os => {
            return BootDecision::EnterParaInstallerRescue {
                reason: "recovery button / EC Fn+R chord / NVRAM flag asserted",
            };
        }
        EcBootLatch::Normal => {}
    }

    if let Some(ext) = external_disk_head {
        if let Ok(gpt) = parse_and_verify_gpt(ext) {
            if let Some((s, e)) = gpt.esp_range {
                return BootDecision::BootEsp {
                    medium: BootMediumKind::ExternalUsbOrMicroSd,
                    esp_first_lba: s,
                    esp_last_lba: e,
                };
            }
        }
    }
    if let Some(int_disk) = internal_disk_head {
        if let Ok(gpt) = parse_and_verify_gpt(int_disk) {
            if let Some((s, e)) = gpt.esp_range {
                return BootDecision::BootEsp {
                    medium: BootMediumKind::InternalNvmeOrEmmc,
                    esp_first_lba: s,
                    esp_last_lba: e,
                };
            }
        }
    }
    BootDecision::EnterParaInstallerRescue {
        reason: "no bootable UEFI ESP found on external or internal media",
    }
}

pub fn select_boot_target(
    recovery_requested: bool,
    external_disk_head: Option<&[u8]>,
    internal_disk_head: Option<&[u8]>,
) -> BootDecision {
    let latch = if recovery_requested {
        EcBootLatch::RescueA20Os
    } else {
        EcBootLatch::Normal
    };
    select_boot_target_with_latch(latch, external_disk_head, internal_disk_head)
}
