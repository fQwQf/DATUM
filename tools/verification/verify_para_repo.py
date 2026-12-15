#!/usr/bin/env python3
"""
7-Gate Full-Stack Unified QA Verifier for the Para Open Hardware Family:
  Gate 1 [PCB 0-DRC] : All 18 consolidated modular & production KiCad 9 PCBs pass kicad-cli DRC (0 errors, 0 unconnected).
  Gate 2 [DTB BUILD] : All 6 host Linux Device Trees (.dts) compile cleanly via `dtc` with 16MB NOR partitions.
  Gate 3 [ARM64 HAL] : C11 HAL & Board Daemon cross-compiles via `aarch64-linux-gnu-gcc -Werror` & passes `qemu-aarch64 --self-test`.
  Gate 4 [BARE EC]   : Laptop Cortex-M0+ EC firmware compiles via `arm-none-eabi-gcc -ffreestanding -nostdlib -Werror` (< 8 KB).
  Gate 5 [RUST+FFI]  : Rust 2021 `paraboot-rs` passes `cargo test --release`, verifies stripped `parainstaller` < 512 KB,
                       and builds & verifies a 16,777,216-byte (16 MB) SPI NOR factory image.
  Gate 6 [MD LINKS]  : Every Markdown file in the repository (excluding third-party LICENSE.md) has 0 broken relative links.
  Gate 7 [NAMING/GIT]: Active docs strictly use canonical Para product names and git ls-files has 0 versioned/build-junk paths.
"""

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

REPO_ROOT = Path(__file__).resolve().parents[2]

MODULAR_BOARDS = [
    "shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pcb",
    "shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pcb",
    "Box/pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pcb",
    "Box/pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pcb",
    "Cube/pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pcb",
    "Cube/pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pcb",
    "A14/pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pcb",
    "A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pcb",
    "P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pcb",
    "Cube/pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pcb",
    "Box/pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pcb",
    "Hub/pcb/hub-iso/Para_Hub_Iso_2L.kicad_pcb",
    "shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pcb",
    "Box/pcb/carrier-mainboard/Para_Box_Carrier_4L.kicad_pcb",
    "Hub/pcb/hub/Para_Hub_4L.kicad_pcb",
    "Hub/pcb/hub-kvm/Para_Hub_KVM_2L.kicad_pcb",
    "Link/pcb/para-bit/Para_Bit_Coupler_4L.kicad_pcb",
    "Link/pcb/para-console-tail/Para_Console_Tail_2L.kicad_pcb",
]

HOST_DTS_FILES = [
    "Card/firmware/para-card-rk3572.dts",
    "Box/firmware/para-box-rk3572.dts",
    "Box/firmware/para-box-r3572a.dts",
    "Cube/firmware/para-cube-cd8180.dts",
    "A14/firmware/para-book-lite-rk3588.dts",
    "P15/firmware/para-book-cd8180.dts",
]

ACTIVE_DOCS_FOR_NAMING = [
    "README.md",
    "项目交接.md",
    "firmware/README.md",
    "A14/README.md",
    "P15/README.md",
    "Cube/README.md",
    "Box/README.md",
    "Card/README.md",
    "Card/BOM_PowerTree.md",
    "Hub/README.md",
    "Link/README.md",
    "Link/OEM_and_Manufacturing_Spec.md",
    "shared/README.md",
    "tools/README.md",
    "docs/README.md",
    "docs/System_Boot_and_OS_Provisioning.md",
    "docs/Laptop_Supply_Chain_and_Sourcing.md",
    "docs/Para四机型模块化架构与工程总规范.md",
    "Box/BOM_PowerTree.md",
    "Cube/BOM_PowerTree.md",
    "prototypes/README.md",
]

FORBIDDEN_NAME_DRIFT = [
    "MiniCube",
    "Para Hub Dock",
    "Para Box v1.3 Compact",
    "Para Box Compact",
    "Para Book Lite A14",
    "Para Book P15",
    "Book Lite A14",
    "Book P15",
]


def verify_firmware_and_dtbs():
    with tempfile.TemporaryDirectory(prefix="para_fw_qa_") as tmpd:
        tmp = Path(tmpd)
        # Gate 2: All 6 Host Device Trees
        for rel_dts in HOST_DTS_FILES:
            dts_p = REPO_ROOT / rel_dts
            dtb_tracked = dts_p.with_suffix(".dtb")
            assert dts_p.is_file() and dtb_tracked.is_file(), f"Missing DTS/DTB: {rel_dts}"
            dts_txt = dts_p.read_text(encoding="utf-8")
            assert "0xf80000 0x080000" in dts_txt, f"16MB NVRAM end partition missing in {rel_dts}"
            out_dtb = tmp / f"{dts_p.stem}.dtb"
            subprocess.run(
                ["dtc", "-I", "dts", "-O", "dtb", "-Wno-unit_address_vs_reg", "-o", str(out_dtb), str(dts_p)],
                check=True,
            )
            assert out_dtb.stat().st_size > 800
        print(f"[PASS DTB] All {len(HOST_DTS_FILES)} host Linux Device Trees compiled cleanly with 16MB ParaBoot layout.")

        # Gate 3: ARM64 C11 HAL & QEMU self-test
        if shutil.which("aarch64-linux-gnu-gcc") and shutil.which("qemu-aarch64"):
            arm64_bin = tmp / "para-board-daemon-aarch64"
            subprocess.run([
                "aarch64-linux-gnu-gcc", "-std=c11", "-O2", "-static", "-Wall", "-Wextra", "-Werror",
                "-I", str(REPO_ROOT / "firmware/hal-c/include"),
                str(REPO_ROOT / "firmware/hal-c/src/sbu_mux_hal.c"),
                str(REPO_ROOT / "firmware/hal-c/src/fusb302_pd.c"),
                str(REPO_ROOT / "firmware/hal-c/src/ups_sata_pwr.c"),
                str(REPO_ROOT / "firmware/hal-c/src/board_daemon_main.c"),
                "-o", str(arm64_bin),
            ], check=True)
            q_out = subprocess.check_output(["qemu-aarch64", str(arm64_bin), "--self-test"], text=True).strip()
            q_json = json.loads(q_out)
            assert q_json.get("selftest") == "PASS" and q_json.get("arch_ptr_bits") == 64
            print(f"[PASS ARM64-HAL] C11 HAL cross-compiled (-Werror) & passed qemu-aarch64 self-test: {q_out}")

        # Gate 4: Bare-metal Cortex-M0+ EC firmware
        if shutil.which("arm-none-eabi-gcc"):
            ec_elf = tmp / "para_ec.elf"
            ec_bin = tmp / "para_ec.bin"
            subprocess.run([
                "arm-none-eabi-gcc", "-std=c11", "-mcpu=cortex-m0plus", "-mthumb", "-Os",
                "-ffreestanding", "-nostdlib", "-Wall", "-Wextra", "-Werror",
                f"-Wl,-T,{REPO_ROOT / 'firmware/para-ec/linker.ld'}", "-Wl,--gc-sections",
                str(REPO_ROOT / "firmware/para-ec/startup_cm0.c"),
                str(REPO_ROOT / "firmware/para-ec/ec_main.c"),
                "-lgcc", "-o", str(ec_elf),
            ], check=True)
            subprocess.run(["arm-none-eabi-objcopy", "-O", "binary", str(ec_elf), str(ec_bin)], check=True)
            assert 100 < ec_bin.stat().st_size < 8192
            print(f"[PASS CORTEX-M0-EC] Bare-metal EC firmware compiled cleanly ({ec_bin.stat().st_size} B Flash).")

        # Gate 5: Hybrid Rust 2021 + C11 FFI ParaBoot & ParaInstaller
        if shutil.which("cargo"):
            default_cargo_dir = REPO_ROOT.parent / "cargo_target"
            env = os.environ.copy()
            env.setdefault("CARGO_TARGET_DIR", str(default_cargo_dir))
            manifest = str(REPO_ROOT / "firmware/paraboot-rs/Cargo.toml")
            subprocess.run(["cargo", "test", "--manifest-path", manifest, "--release", "-q"], env=env, check=True)
            subprocess.run(["cargo", "build", "--manifest-path", manifest, "--release", "-q"], env=env, check=True)
            rel_dir = Path(env["CARGO_TARGET_DIR"]) / "release"
            inst_copy = tmp / "parainstaller"
            shutil.copy2(rel_dir / "parainstaller", inst_copy)
            subprocess.run(["strip", str(inst_copy)], check=True)
            assert inst_copy.stat().st_size < 512 * 1024, f"parainstaller exceeded 512KB: {inst_copy.stat().st_size}"
            st_json = json.loads(subprocess.check_output([str(inst_copy), "--self-test"], text=True).strip())
            assert st_json.get("result") == "PASS"
            nor_out = tmp / "paraboot_16mb.bin"
            subprocess.run(
                [str(rel_dir / "paraboot-mkimage"), "--rescue-bin", str(inst_copy), "-o", str(nor_out)],
                check=True, stdout=subprocess.DEVNULL,
            )
            assert nor_out.stat().st_size == 16 * 1024 * 1024
            print(
                f"[PASS RUST+FFI] paraboot-rs tests passed, parainstaller={inst_copy.stat().st_size:,} B, "
                f"16MB SPI NOR image verified ({nor_out.stat().st_size:,} B)."
            )


def main():
    for rel in MODULAR_BOARDS:
        pcb = REPO_ROOT / rel
        assert pcb.is_file(), f"Missing PCB: {pcb}"
        rpt = Path(f"/tmp/verify_{pcb.stem}.json")
        subprocess.run([
            "kicad-cli", "pcb", "drc",
            "--format", "json", "-o", str(rpt), str(pcb)
        ], check=True)
        data = json.loads(rpt.read_text())
        errs = [v for v in data.get("violations", []) if v.get("severity") == "error"]
        assert len(errs) == 0, f"DRC errors in {rel}: {errs}"
        assert len(data.get("unconnected_items", [])) == 0, f"Unconnected in {rel}"
    print(f"[PASS 0-DRC] All {len(MODULAR_BOARDS)} PCBs passed with 0 errors and 0 unconnected items.")

    verify_firmware_and_dtbs()

    link_pat = re.compile(r"\[[^\]]*\]\(([^)]+)\)")
    md_files = [p for p in sorted(REPO_ROOT.rglob("*.md")) if "LICENSE.md" not in p.name]
    total_links = 0
    for md_p in md_files:
        txt = md_p.read_text(encoding="utf-8")
        for m in link_pat.finditer(txt):
            target = m.group(1).split("#", 1)[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md_p.parent / target).resolve()
            if not resolved.exists():
                raise AssertionError(f"Broken link in {md_p.relative_to(REPO_ROOT)}: {target} -> {resolved}")
            total_links += 1
    print(f"[PASS LINKS] Verified {total_links} relative links across ALL {len(md_files)} Markdown files in repository (0 broken).")

    for rel_d in ACTIVE_DOCS_FOR_NAMING:
        txt = (REPO_ROOT / rel_d).read_text(encoding="utf-8")
        prose_only = re.sub(r"\([^)]+\)", "()", txt)
        prose_only = re.sub(r"`[^`]+`", "``", prose_only)
        for bad in FORBIDDEN_NAME_DRIFT:
            if bad in prose_only:
                raise AssertionError(f"Naming drift '{bad}' found in {rel_d}")
    print(f"[PASS NAMING] All {len(ACTIVE_DOCS_FOR_NAMING)} active entry/spec documents strictly use canonical Para product names.")

    tracked_paths = subprocess.check_output(["git", "ls-files"], cwd=str(REPO_ROOT), text=True).splitlines()
    bad_ver_paths = [
        tp for tp in tracked_paths
        if tp.startswith(("archive/", "docs/history/", "docs/images/v"))
        or "/target/" in tp
        or re.search(r"(-v\d+\.\d+|_v\d+\.\d+|_v4\d|stl_v\d|stl_evt1|/evt1-|_EVT1)", tp)
    ]
    assert not bad_ver_paths, f"Found file/directory-style versioned or build-junk paths: {bad_ver_paths}"
    print(f"[PASS GIT-CLEAN] Verified {len(tracked_paths)} tracked files free of directory-style version control & build junk.")


if __name__ == "__main__":
    main()
