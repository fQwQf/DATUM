"""Collect local Linux bring-up evidence from a reference carrier or a Para prototype."""

import argparse
import json
import platform
import re
import time
from pathlib import Path


def read(path):
    try:
        return path.read_bytes().decode(errors="replace").strip("\0\n ")
    except OSError:
        return None


def capture(sysroot, procroot, target, board_revision, kind):
    dt = sysroot / "firmware/devicetree/base"
    compatible = (read(dt / "compatible") or "").split("\0")
    dmi = sysroot / "class/dmi/id"
    identity = {
        "device_tree_model": read(dt / "model"),
        "device_tree_compatible": [v for v in compatible if v],
        "dmi_board_name": read(dmi / "board_name"),
        "dmi_product_name": read(dmi / "product_name"),
        "soc_id": read(sysroot / "devices/soc0/soc_id"),
    }
    pci = []
    for path in sorted((sysroot / "bus/pci/devices").glob("*")):
        code = read(path / "class") or ""
        if not code.startswith(("0x0108", "0x0200", "0x0280", "0x0106", "0x0c03")):
            continue
        pci.append(
            {
                "bdf": path.name,
                "pci_class": code,
                "vendor": read(path / "vendor"),
                "device": read(path / "device"),
                "link_width": read(path / "current_link_width"),
                "link_speed": read(path / "current_link_speed"),
            }
        )
    mmc = []
    for disk in sorted((sysroot / "class/block").glob("mmcblk*")):
        if not re.fullmatch(r"mmcblk[0-9]+", disk.name):
            continue
        sectors = read(disk / "size")
        mmc.append(
            {
                "block": disk.name,
                "type": read(disk / "device/type"),
                "product": read(disk / "device/name"),
                "capacity_bytes": int(sectors) * 512
                if sectors and sectors.isdecimal()
                else None,
            }
        )
    mem = read(procroot / "meminfo") or ""
    ram = next(
        (
            int(line.split()[1])
            for line in mem.splitlines()
            if line.startswith("MemTotal:")
        ),
        None,
    )
    display = []
    for p in sorted((sysroot / "class/drm").glob("card*-*")):
        if status := read(p / "status"):
            display.append(
                {
                    "port": p.name,
                    "status": status,
                    "modes": (read(p / "modes") or "").splitlines(),
                }
            )
    return {
        "timestamp_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "intended_model": target,
        "hardware_kind": kind,
        "board_revision_as_marked": board_revision,
        "kernel": platform.release(),
        "machine": platform.machine(),
        "identity": identity,
        "efi_sysfs_present": (sysroot / "firmware/efi").is_dir(),
        "memtotal_kib": ram,
        "mmc_storage": mmc,
        "boot_id": read(procroot / "sys/kernel/random/boot_id"),
        "pci_storage_network_usb": pci,
        "drm_connectors": display,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=["A14", "P15", "Cube", "Box"])
    parser.add_argument(
        "kind", choices=["reference", "prototype"], help="Actual hardware under test"
    )
    parser.add_argument(
        "board_revision", help="Copy the PCB model and revision from its silkscreen"
    )
    args = parser.parse_args()
    print(
        json.dumps(
            capture(
                Path("/sys"), Path("/proc"), args.model, args.board_revision, args.kind
            ),
            ensure_ascii=False,
            indent=2,
        )
    )
