//! Builds and verifies a complete 16 MB (16,777,216-byte) QSPI NOR Flash factory image
//! (`GD25Q128ESIGR` / `W25Q128JVSIQ` LCSC C97521) with hardware WP# RO boot regions,
//! ParaInstaller FIT slot, and dual-redundant CRC32 A/B NVRAM sectors.

use paraboot::flash_map::{
    verify_partition_table_invariants, BootNvramRecord, NOR_TOTAL_BYTES, NVRAM_SLOT_A_OFFSET,
    NVRAM_SLOT_B_OFFSET, PARA_NOR_PARTITIONS,
};
use paraboot::sha256_flasher::{hex_encode, sha256_digest};
use std::env;
use std::fs;
use std::path::PathBuf;

fn write_region_header(img: &mut [u8], offset: usize, tag: &[u8], payload: &[u8]) {
    img[offset..offset + tag.len()].copy_from_slice(tag);
    let len = payload.len().min(img.len() - (offset + tag.len()));
    img[offset + tag.len()..offset + tag.len() + len].copy_from_slice(&payload[..len]);
}

fn main() {
    verify_partition_table_invariants().expect("16MB partition table invariant check");

    let args: Vec<String> = env::args().collect();
    let mut out_bin = PathBuf::from("paraboot_16mb_factory.bin");
    let mut rescue_payload: Option<PathBuf> = None;

    let mut i = 1;
    while i < args.len() {
        match args[i].as_str() {
            "--output" | "-o" => {
                i += 1;
                out_bin = PathBuf::from(&args[i]);
            }
            "--rescue-bin" => {
                i += 1;
                rescue_payload = Some(PathBuf::from(&args[i]));
            }
            _ => {}
        }
        i += 1;
    }

    // Erased NOR Flash state is 0xFF
    let mut nor = vec![0xFFu8; NOR_TOTAL_BYTES];

    // 1. Populate RO hardware-write-protected boot partitions (0x000000 .. 0x27FFFF = 2.50 MB)
    write_region_header(&mut nor, 0x000000, b"RKNS_SPL_DDR_V1\0", b"RK3572/RK3588/CD8180_IDBLOCK");
    write_region_header(&mut nor, 0x040000, b"BL31_OPTEE_V210\0", b"ARM_TRUSTED_FIRMWARE_A_PSCI");
    write_region_header(&mut nor, 0x0C0000, b"PARABOOT_UEFI_1\0", b"UBOOT_2025_04_EDK2_ACPI_DT");

    // 2. Embed real compiled parainstaller binary inside 13.00 MB rescue slot (0x280000 .. 0xF7FFFF)
    let rescue_bytes = if let Some(p) = rescue_payload {
        fs::read(&p).expect("failed reading compiled parainstaller binary")
    } else {
        b"PARAINSTALLER_DEFAULT_INITRAMFS_STUB".to_vec()
    };
    assert!(
        rescue_bytes.len() + 64 <= PARA_NOR_PARTITIONS[3].size,
        "rescue payload exceeds 13.00 MB parainstaller_fit partition"
    );
    let mut fit_hdr = Vec::with_capacity(32);
    fit_hdr.extend_from_slice(b"PARAFIT1");
    fit_hdr.extend_from_slice(&(rescue_bytes.len() as u32).to_le_bytes());
    fit_hdr.extend_from_slice(&sha256_digest(&rescue_bytes)[0..20]);
    write_region_header(&mut nor, PARA_NOR_PARTITIONS[3].offset, &fit_hdr, &rescue_bytes);

    // 3. Populate A/B dual-sector CRC32 NVRAM (0xF80000 & 0xFC0000)
    let nv_a = BootNvramRecord::default_for_sku(1, [0x02, 0x50, 0x41, 0x52, 0x41, 0x10], "PARA-CARD-EVT01");
    let mut nv_b = nv_a;
    nv_b.generation = 2;
    let enc_a = nv_a.encode();
    let enc_b = nv_b.encode();
    nor[NVRAM_SLOT_A_OFFSET..NVRAM_SLOT_A_OFFSET + enc_a.len()].copy_from_slice(&enc_a);
    nor[NVRAM_SLOT_B_OFFSET..NVRAM_SLOT_B_OFFSET + enc_b.len()].copy_from_slice(&enc_b);

    // Verify NVRAM round-trip before saving
    let (resolved, enter_rescue) = BootNvramRecord::resolve_and_step_boot(
        &nor[NVRAM_SLOT_A_OFFSET..NVRAM_SLOT_A_OFFSET + 64],
        &nor[NVRAM_SLOT_B_OFFSET..NVRAM_SLOT_B_OFFSET + 64],
    )
    .expect("A/B NVRAM round-trip failed");
    assert!(!enter_rescue && resolved.generation == 3);

    let full_sha = hex_encode(&sha256_digest(&nor));
    fs::write(&out_bin, &nor).expect("failed writing 16MB SPI NOR binary");

    println!(
        "{{\"image\":\"{}\",\"size_bytes\":{},\"size_mb\":16,\"rescue_bin_bytes\":{},\"rescue_slot_free_bytes\":{},\"sha256\":\"{}\"}}",
        out_bin.display(),
        nor.len(),
        rescue_bytes.len(),
        PARA_NOR_PARTITIONS[3].size - rescue_bytes.len() - 32,
        full_sha
    );
}
