"""Check the A14 Core-3588L carrier's boot nets, copper, and native CAD outline."""

import argparse
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import pcbnew

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/fit"))
from check_internals import render

PROJECT = ROOT / "A14/pcb/core-3588l/A14-Core-3588L"
CAD = ROOT / "A14/cad/core-module-fit.scad"


def check(output):
    output.mkdir(exist_ok=True, parents=True)
    sch = PROJECT.with_suffix(".kicad_sch")
    pcb = PROJECT.with_suffix(".kicad_pcb")
    for args in [
        [
            "sch",
            "erc",
            "--exit-code-violations",
            "--format",
            "json",
            "-o",
            output / "erc.json",
            sch,
        ],
        [
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            output / "nets.xml",
            sch,
        ],
        [
            "pcb",
            "drc",
            "--schematic-parity",
            "--format",
            "json",
            "-o",
            output / "drc.json",
            pcb,
        ],
        ["sch", "export", "pdf", "-o", output / "schematic.pdf", sch],
    ]:
        subprocess.run(["kicad-cli", *args], check=True, stdout=subprocess.DEVNULL)
    drc = json.loads((output / "drc.json").read_text())
    assert not drc["violations"] and not drc["unconnected_items"]
    [missing] = drc["schematic_parity"]
    assert missing["type"] == "missing_footprint" and "U1 " in missing["description"]
    expected = {
        "CORE_4V": "U1.DA31 U1.DA32 U1.DA33 U1.DB31 U1.DB32 TP1.1 TP3.1 TP5.1",
        "GND": "U1.A1 U1.AA2 U1.AA7 TP2.1 TP4.1 TP6.1 TP15.1",
        "PMIC_BIAS": "U1.DD3 TP7.1",
        "VDC_EXT": "U1.DD4 TP8.1",
        "PWRON_L": "U1.DC29 TP9.1",
        "RESET_L": "U1.BD15 TP10.1",
        "MODULE_TX": "U1.AB10 TP11.1 R2.1",
        "DEBUG_TX": "R2.2 TP12.1",
        "MODULE_RX": "U1.AC8 TP13.1 R1.1",
        "DEBUG_RX": "R1.2 TP14.1",
    }
    actual = {
        net.get("name").lstrip("/"): {
            f"{pin.get('ref')}.{pin.get('pin')}" for pin in net.findall("node")
        }
        for net in ET.parse(output / "nets.xml").findall(".//nets/net")
    }
    assert actual == {name: set(pins.split()) for name, pins in expected.items()}
    board = pcbnew.LoadBoard(str(pcb))
    assert board.GetDesignSettings().GetBoardThickness() == pcbnew.FromMM(0.80)
    assert board.FindFootprintByReference("R1").IsDNP()
    assert not board.FindFootprintByReference("R2").IsDNP()
    shape = pcbnew.SHAPE_POLY_SET()
    assert (
        board.GetBoardPolygonOutlines(shape)
        and shape.OutlineCount() == 1
        and shape.HoleCount(0) == 1
    )

    # CAD X increases rightwards, CAD Y towards the hinge. KiCad origin (20,20)
    # coincides with the carrier's back-left corner (105,194) in the A14.
    def xy(pt):
        return (85 + pcbnew.ToMM(pt.x), 214 - pcbnew.ToMM(pt.y))

    contours = [
        [xy(pt) for pt in chain.CPoints()]
        for chain in [shape.Outline(0), shape.Hole(0, 0)]
    ]
    board_face = mf.CrossSection(contours, mf.FillRule.EvenOdd)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        carrier, host, module = [
            render(work, CAD, f'PART="{part}"')
            for part in ["carrier", "host", "module"]
        ]
        face = carrier.slice(4.75)
        delta = (face - board_face).area() + (board_face - face).area()
        assert delta < 0.10, delta  # KiCad arc approximation vs OpenSCAD's 64 facets.
        assert (carrier ^ module).is_empty() and (carrier ^ host).is_empty()
        ribs = module.slice(4.55)
        assert (ribs.offset(0.20) ^ face).is_empty()
        for ref in ("R1", "R2"):
            fp = board.FindFootprintByReference(ref)
            assert fp.GetLayer() == pcbnew.B_Cu
            x, y = xy(fp.GetPosition())
            # Both resistors mounted lengthwise along Y. Include solder and tolerance.
            body = mf.Manifold.cube((1.25, 2.20, 0.65)).translate(
                (x - 0.625, y - 1.10, 3.70)
            )
            assert (body ^ host).is_empty() and (body ^ module).is_empty()
    print(
        f"10 nets checked; U1 footprint outstanding; PCB/CAD outline difference {delta:.4f} mm²."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    check(parser.parse_args().output)
