//! 16 MB (128 Mbit) QSPI NOR Flash Partition Map & Dual-Redundant A/B CRC32 NVRAM.
//! Standardized across all 5 Para Hosts (GD25Q128ESIGR ¥6.98 / W25Q128JVSIQ JLC Basic C97521 ¥12.85,
//! strictly under the ¥15 Rescue OS cost ceiling).

use crate::crc32::crc32_ieee;

pub const NOR_TOTAL_BYTES: usize = 16 * 1024 * 1024; // 0x0100_0000 (16 MB)

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct NorPartition {
    pub name: &'static str,
    pub offset: usize,
    pub size: usize,
    pub hw_write_protected: bool,
}

pub const PARA_NOR_PARTITIONS: [NorPartition; 5] = [
    NorPartition {
        name: "idblock_spl",
        offset: 0x000000,
        size: 0x040000, // 256 KB
        hw_write_protected: true,
    },
    NorPartition {
        name: "tfa_optee",
        offset: 0x040000,
        size: 0x080000, // 512 KB
        hw_write_protected: true,
    },
    NorPartition {
        name: "paraboot_uefi_uboot",
        offset: 0x0C0000,
        size: 0x1C0000, // 1,792 KB (total RO boot firmware = 2.50 MB)
        hw_write_protected: true,
    },
    NorPartition {
        name: "parainstaller_fit",
        offset: 0x280000,
        size: 0xD00000, // 13,312 KB (13.00 MB rescue slot; ~5.85 MB used!)
        hw_write_protected: false,
    },
    NorPartition {
        name: "nvram_ab_state",
        offset: 0xF80000,
        size: 0x080000, // 512 KB (Slot A @ 0xF80000, Slot B @ 0xFC0000)
        hw_write_protected: false,
    },
];

pub const NVRAM_SLOT_A_OFFSET: usize = 0xF80000;
pub const NVRAM_SLOT_B_OFFSET: usize = 0xFC0000;
pub const NVRAM_MAGIC: u32 = 0x5041_5241; // "PARA"
pub const MAX_BOOT_ATTEMPTS: u8 = 3;

#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct BootNvramRecord {
    pub generation: u32,
    pub active_slot: u8,       // 0 = Slot-A rootfs, 1 = Slot-B rootfs
    pub remaining_tries: u8,   // Decremented by SPL/UEFI before jump; reset to 3 on OS boot OK
    pub force_rescue_once: u8, // 1 = boot into ParaInstaller on next reset
    pub board_sku_id: u8,      // 1=Card, 2=Box, 3=Cube, 4=BookLite(A14), 5=Book(P15)
    pub mac0: [u8; 6],
    pub serial_ascii: [u8; 18],
}

impl BootNvramRecord {
    pub const ENCODED_LEN: usize = 44;

    pub fn default_for_sku(board_sku_id: u8, mac0: [u8; 6], serial: &str) -> Self {
        let mut serial_ascii = [0u8; 18];
        let bytes = serial.as_bytes();
        let n = bytes.len().min(18);
        serial_ascii[..n].copy_from_slice(&bytes[..n]);
        Self {
            generation: 1,
            active_slot: 0,
            remaining_tries: MAX_BOOT_ATTEMPTS,
            force_rescue_once: 0,
            board_sku_id,
            mac0,
            serial_ascii,
        }
    }

    pub fn encode(&self) -> [u8; Self::ENCODED_LEN] {
        let mut buf = [0u8; Self::ENCODED_LEN];
        buf[0..4].copy_from_slice(&NVRAM_MAGIC.to_le_bytes());
        buf[4..8].copy_from_slice(&self.generation.to_le_bytes());
        buf[8] = self.active_slot;
        buf[9] = self.remaining_tries;
        buf[10] = self.force_rescue_once;
        buf[11] = self.board_sku_id;
        buf[12..18].copy_from_slice(&self.mac0);
        buf[18..36].copy_from_slice(&self.serial_ascii);
        buf[36..40].copy_from_slice(&0u32.to_le_bytes()); // reserved
        let crc = crc32_ieee(&buf[0..40]);
        buf[40..44].copy_from_slice(&crc.to_le_bytes());
        buf
    }

    pub fn decode(raw: &[u8]) -> Option<Self> {
        if raw.len() < Self::ENCODED_LEN {
            return None;
        }
        let magic = u32::from_le_bytes([raw[0], raw[1], raw[2], raw[3]]);
        if magic != NVRAM_MAGIC {
            return None;
        }
        let expected_crc = u32::from_le_bytes([raw[40], raw[41], raw[42], raw[43]]);
        if crc32_ieee(&raw[0..40]) != expected_crc {
            return None;
        }
        let generation = u32::from_le_bytes([raw[4], raw[5], raw[6], raw[7]]);
        let mut mac0 = [0u8; 6];
        mac0.copy_from_slice(&raw[12..18]);
        let mut serial_ascii = [0u8; 18];
        serial_ascii.copy_from_slice(&raw[18..36]);
        Some(Self {
            generation,
            active_slot: raw[8],
            remaining_tries: raw[9],
            force_rescue_once: raw[10],
            board_sku_id: raw[11],
            mac0,
            serial_ascii,
        })
    }

    /// Resolves A/B dual-sector NVRAM and applies hardware-watchdog boot counter rollback.
    pub fn resolve_and_step_boot(slot_a: &[u8], slot_b: &[u8]) -> Option<(Self, bool)> {
        let a = Self::decode(slot_a);
        let b = Self::decode(slot_b);
        let mut rec = match (a, b) {
            (Some(ra), Some(rb)) => {
                if rb.generation > ra.generation { rb } else { ra }
            }
            (Some(ra), None) => ra,
            (None, Some(rb)) => rb,
            (None, None) => return None,
        };

        if rec.force_rescue_once != 0 {
            rec.force_rescue_once = 0;
            rec.generation = rec.generation.saturating_add(1);
            return Some((rec, true)); // Enter ParaInstaller Rescue OS
        }

        if rec.remaining_tries == 0 {
            // 3 consecutive failed kernel handoffs: flip A/B rootfs slot or fall back to Rescue OS!
            rec.active_slot ^= 1;
            rec.remaining_tries = MAX_BOOT_ATTEMPTS;
            rec.generation = rec.generation.saturating_add(1);
            return Some((rec, true));
        }

        rec.remaining_tries -= 1;
        rec.generation = rec.generation.saturating_add(1);
        Some((rec, false))
    }
}

pub fn verify_partition_table_invariants() -> Result<(), &'static str> {
    let mut cursor = 0usize;
    for part in &PARA_NOR_PARTITIONS {
        if part.offset != cursor {
            return Err("NOR partition gap or overlap");
        }
        if (part.offset % 4096) != 0 || (part.size % 4096) != 0 {
            return Err("NOR partition not 4KB sector-aligned");
        }
        cursor += part.size;
    }
    if cursor != NOR_TOTAL_BYTES {
        return Err("NOR partitions do not sum to exact 16MB (0x01000000)");
    }
    Ok(())
}
