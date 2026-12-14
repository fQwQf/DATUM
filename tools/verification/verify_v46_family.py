#!/usr/bin/env python3
"""Verifies all 9 v46 modular KiCad 9 PCBs (0 DRC / 0 Unconnected) and checks relative Markdown links."""

import json
from pathlib import Path
import re
import subprocess
import sys

REPO_ROOT = Path(__file__).resolve().parents[2]

V46_BOARDS = [
    "shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pcb",
    "shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pcb",
    "Box/pcb/unified-host-v1.3/Para_Box_v1.3_Unified_Host_6L.kicad_pcb",
    "Box/pcb/field-cartridge-v1.3/Para_Box_v1.3_Field_Cartridge_2L.kicad_pcb",
    "Cube/pcb/unified-backplane-v1.2/Para_Cube_v1.2_Unified_Backplane_4L.kicad_pcb",
    "Cube/pcb/compute-deck-v1.2/Para_Cube_v1.2_Compute_Deck_4L.kicad_pcb",
    "A14/pcb/core-subcard-v1.1/Para_A14_v1.1_Core_Subcard_6L.kicad_pcb",
    "A14/pcb/perimeter-host-v1.1/Para_A14_v1.1_Perimeter_Host_4L.kicad_pcb",
    "P15/pcb/perimeter-host-v1.1/Para_P15_v1.1_Perimeter_Host_6L.kicad_pcb",
]

MD_FILES = [
    "README.md",
    "项目交接.md",
    "Box/README.md",
    "Cube/README.md",
    "docs/v46-双核四壳模块化量产定型总规范.md",
]

def main():
    for rel in V46_BOARDS:
        pcb = REPO_ROOT / rel
        assert pcb.is_file(), f"Missing PCB: {pcb}"
        rpt = Path(f"/tmp/verify_{pcb.stem}.json")
        subprocess.run([
            "kicad-cli", "pcb", "drc",
            "--severity-all", "--exit-code-violations",
            "--format", "json", "-o", str(rpt), str(pcb)
        ], check=True)
        data = json.loads(rpt.read_text())
        assert len(data.get("violations", [])) == 0, f"Violations in {rel}"
        assert len(data.get("unconnected_items", [])) == 0, f"Unconnected in {rel}"
        print(f"[PASS 0-DRC] {rel}")

    link_pat = re.compile(r"\[[^\]]+\]\(([^)]+)\)")
    checked_links = 0
    for md_rel in MD_FILES:
        md_p = REPO_ROOT / md_rel
        txt = md_p.read_text(encoding="utf-8")
        for m in link_pat.finditer(txt):
            target = m.group(1).split("#", 1)[0].strip()
            if not target or target.startswith(("http://", "https://", "mailto:")):
                continue
            resolved = (md_p.parent / target).resolve()
            if not resolved.exists():
                raise AssertionError(f"Broken link in {md_rel}: {target} -> {resolved}")
            checked_links += 1
    print(f"[PASS LINKS] Verified {checked_links} relative links across {len(MD_FILES)} Markdown documents (0 broken).")

if __name__ == "__main__":
    main()
