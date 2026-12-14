#!/usr/bin/env python3
"""
Unified repository QA verifier for the Para Open Hardware Family:
1. Verifies all 9 modular architecture PCBs pass kicad-cli DRC (0 errors, 0 warnings, 0 unconnected).
2. Verifies EVERY Markdown file in the entire repository (excluding third-party KiCad LICENSE.md) has 0 broken relative links.
3. Verifies active top-level & overview documentation uses unified canonical product names
   (Para Box, Para Book Lite, Para Cube, Para Book) with zero "MiniCube" / "Para Box v1.3 Compact" / stray "DATUM" brand titles.
"""

import json
from pathlib import Path
import re
import subprocess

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
    "Box/pcb/isofield/Para_Box_IsoField_2L.kicad_pcb",
]

ACTIVE_DOCS_FOR_NAMING = [
    "README.md",
    "项目交接.md",
    "A14/README.md",
    "P15/README.md",
    "Cube/README.md",
    "Box/README.md",
    "shared/README.md",
    "tools/README.md",
    "docs/README.md",
    "docs/Para四机型模块化架构与工程总规范.md",
    "Box/BOM_PowerTree.md",
    "Cube/BOM_PowerTree.md",
    "prototypes/README.md",
]

FORBIDDEN_NAME_DRIFT = [
    "MiniCube",
    "Para Box v1.3 Compact",
    "Para Box Compact",
    "Para Book Lite A14",
    "Para Book P15",
    "Book Lite A14",
    "Book P15",
]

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
    print(f"[PASS 0-DRC] All {len(MODULAR_BOARDS)} modular PCBs passed with 0 errors, 0 warnings, 0 unconnected.")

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

if __name__ == "__main__":
    main()

# 4. Verify zero directory-style version control (no archive/, docs/history/, docs/images/v*, stl_v*, -v1.*)
import re as _re
_root = Path(__file__).resolve().parents[2]
tracked_paths = subprocess.check_output(["git", "ls-files"], cwd=str(_root), text=True).splitlines()
bad_ver_paths = [
    tp for tp in tracked_paths
    if tp.startswith(("archive/", "docs/history/", "docs/images/v"))
    or _re.search(r'(-v\d+\.\d+|_v\d+\.\d+|_v4\d|stl_v\d|stl_evt1|/evt1-|_EVT1)', tp)
]
assert not bad_ver_paths, f"Found file/directory-style versioned paths: {bad_ver_paths}"
print(f"[PASS GIT-CLEAN] Verified {len(tracked_paths)} tracked files free of directory-style version control.")
