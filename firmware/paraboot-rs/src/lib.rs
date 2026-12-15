pub mod crc32;
pub mod ffi_hal;
pub mod flash_map;
pub mod gpt_boot;
pub mod sha256_flasher;

#[cfg(test)]
mod tests {
    use super::crc32::crc32_ieee;
    use super::ffi_hal::{
        eval_sbu, para_pd_make_fixed_pdo, run_c11_hal_selftest, select_pd_contract, step_ups,
        ParaCPort, ParaSbuState, ParaUpsSample,
    };
    use super::flash_map::{
        verify_partition_table_invariants, BootNvramRecord, MAX_BOOT_ATTEMPTS, NOR_TOTAL_BYTES,
    };
    use super::gpt_boot::{parse_and_verify_gpt, select_boot_target, BootDecision, BootMediumKind};
    use super::sha256_flasher::{
        atomic_flash_gpt_image, hex_encode, sha256_digest, synthesize_bootable_gpt_image,
    };

    #[test]
    fn test_crc32_ieee_standard_check_value() {
        assert_eq!(crc32_ieee(b"123456789"), 0xCBF4_3926);
    }

    #[test]
    fn test_sha256_nist_fips_180_4_vectors() {
        assert_eq!(
            hex_encode(&sha256_digest(b"")),
            "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"
        );
        assert_eq!(
            hex_encode(&sha256_digest(b"abc")),
            "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"
        );
        assert_eq!(
            hex_encode(&sha256_digest(b"abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq")),
            "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"
        );
    }

    #[test]
    fn test_16mb_qspi_nor_layout_and_ab_nvram_watchdog_rollback() {
        verify_partition_table_invariants().expect("16MB NOR partitions valid");
        assert_eq!(NOR_TOTAL_BYTES, 16 * 1024 * 1024);

        let a = BootNvramRecord::default_for_sku(1, [0x02, 0x50, 0x41, 0x52, 0x41, 0x01], "PARA-CARD-0001");
        let mut b = a;
        b.generation = 5;
        b.remaining_tries = 0; // Simulate 3 failed boots on Slot-A!

        let (stepped, enter_rescue) =
            BootNvramRecord::resolve_and_step_boot(&a.encode(), &b.encode()).expect("valid NVRAM");
        assert!(enter_rescue, "exhausted tries must trigger rescue / rollback");
        assert_eq!(stepped.active_slot, 1, "active rootfs slot flipped A -> B");
        assert_eq!(stepped.remaining_tries, MAX_BOOT_ATTEMPTS);
        assert_eq!(stepped.generation, 6);
    }

    #[test]
    fn test_gpt_boot_scanner_and_atomic_last_lba1_flasher() {
        let img = synthesize_bootable_gpt_image(256, b"PARA_OS_KERNEL_AND_ROOTFS_V1");
        let gpt = parse_and_verify_gpt(&img).expect("synthesized GPT valid");
        assert_eq!(gpt.esp_range, Some((34, 65)));
        assert_eq!(gpt.root_partitions, 1);

        // Blank disk auto-falls back to ParaInstaller Rescue OS
        let mut target_nvme = vec![0u8; 256 * 512];
        assert_eq!(
            select_boot_target(false, None, Some(&target_nvme)),
            BootDecision::EnterParaInstallerRescue {
                reason: "no bootable UEFI ESP found on external or internal media"
            }
        );

        // Atomic SHA-256 verified flash commits LBA0+LBA1 last and makes NVMe bootable
        let digest = sha256_digest(&img);
        let written = atomic_flash_gpt_image(&img, &digest, &mut target_nvme).expect("atomic flash OK");
        assert_eq!(written, img.len());
        assert_eq!(
            select_boot_target(false, None, Some(&target_nvme)),
            BootDecision::BootEsp {
                medium: BootMediumKind::InternalNvmeOrEmmc,
                esp_first_lba: 34,
                esp_last_lba: 65,
            }
        );
    }

    #[test]
    fn test_hybrid_c11_hal_ffi_sbu_pd_and_staggered_sata() {
        run_c11_hal_selftest().expect("C11 HAL selftest via Rust FFI");

        let c1 = eval_sbu(ParaCPort::C1Uart2, 1600, 680, true);
        assert_eq!(c1.state, ParaSbuState::Dam0Deg);
        assert_eq!(c1.tmux_en_n, 0);
        assert_eq!(c1.tmux_sel, 0);

        let c2_flip = eval_sbu(ParaCPort::C2Can0Fd, 680, 1600, true);
        assert_eq!(c2_flip.state, ParaSbuState::Dam180Deg);
        assert_eq!(c2_flip.tmux_sel, 1);

        let ovp = eval_sbu(ParaCPort::C1Uart2, 1600, 680, false);
        assert_eq!(ovp.state, ParaSbuState::OvpLockout);
        assert_eq!(ovp.tmux_en_n, 1);

        let pdos = unsafe {
            [
                para_pd_make_fixed_pdo(5000, 3000),
                para_pd_make_fixed_pdo(12000, 3000),
                para_pd_make_fixed_pdo(20000, 5000),
            ]
        };
        let card_pd = select_pd_contract(&pdos, 20000, 15000).expect("20V TPS54302 contract");
        assert_eq!(card_pd.voltage_mv, 20000);
        assert_eq!(card_pd.power_mw, 100000);

        let early = step_ups(ParaUpsSample {
            ac_vbus_present: true,
            vbat_2s_mv: 8200,
            ibat_ma: 400,
            rail_12v_mv: 12010,
            elapsed_ms: 500,
            sata_enable_req: true,
        });
        assert!(early.sata_bay0_en && !early.sata_bay1_en);

        let staggered = step_ups(ParaUpsSample { elapsed_ms: 1450, ..ParaUpsSample {
            ac_vbus_present: true,
            vbat_2s_mv: 8200,
            ibat_ma: 400,
            rail_12v_mv: 12010,
            elapsed_ms: 1450,
            sata_enable_req: true,
        }});
        assert!(staggered.sata_bay0_en && staggered.sata_bay1_en);
    }
}
