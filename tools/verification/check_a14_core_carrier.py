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


def draw_aperture(path, support, components, new_cut):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Patch, PathPatch
    from matplotlib.path import Path as PlotPath

    # Previous rounded opening, in A14 CAD coordinates, at revision 94520e8.
    old_cut = mf.CrossSection.square((21.6, 25.6)).offset(.5, circular_segments=64).translate((125.2, 159.9))
    outlines = []
    for shape in [support, components, old_cut, new_cut]:
        rings = []
        for contour in shape.to_polygons():
            points = list(contour) + [contour[0]]
            rings.append(PlotPath(points, closed=True))
        outlines.append(PlotPath.make_compound_path(*rings))
    panel_titles = ["原开窗   22.60 × 26.60 mm", "修订开窗   19.05 × 22.85 mm"]
    with plt.rc_context({"font.family": ["Noto Sans CJK JP", "DejaVu Sans"]}):
        fig, axes = plt.subplots(1, 2, figsize=(8, 4.8))
        for ax, title, opening, edge in zip(axes, panel_titles, outlines[2:], ["#b13e37", "#12694d"]):
            ax.set_facecolor("#f6f4ee")
            ax.add_patch(PathPatch(outlines[0], facecolor="#dfbf77", edgecolor="#896d31", lw=.8))
            ax.add_patch(PathPatch(outlines[1], facecolor="#9cabbc", edgecolor="#526578", lw=.8))
            ax.add_patch(PathPatch(opening, fill=False, edgecolor=edge, linewidth=2, linestyle="--"))
            ax.set(xlim=(122.75, 148.85), ylim=(157.7, 188.1), aspect="equal")
            ax.set(xticks=[], yticks=[])
            ax.set_title(title, fontsize=12, pad=9, color=edge)
            for spine in ax.spines.values():
                spine.set_visible(False)
        handles = [Patch(facecolor="#dfbf77", label="金属区保留范围（估算）"),
                   Patch(facecolor="#9cabbc", label="背面器件包络（估算）"),
                   Patch(facecolor="none", edgecolor="#333", linestyle="--", label="载板铣边")]
        fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, fontsize=9)
        fig.subplots_adjust(left=.03, right=.97, bottom=.12, top=.91, wspace=.08)
        fig.savefig(path, dpi=170, facecolor="white")
        plt.close(fig)


def check(output, drawing=None):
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
        "CORE_4V": "U1.DA31 U1.DA32 U1.DA33 U1.DB31 U1.DB32 TP1.1 TP3.1 TP5.1 TP20.1",
        "GND": "TP21.1 U1.A1 U1.AA2 U1.AA7 TP2.1 TP4.1 TP6.1 TP15.1 C1.2 J1.2 J1.5 U2.3",
        "PMIC_BIAS": "U1.DD3 TP7.1",
        "VDC_EXT": "U1.DD4 TP8.1",
        "PWRON_L": "U1.DC29 TP9.1",
        "RESET_L": "U1.BD15 TP10.1",
        "MODULE_TX": "U1.AB10 TP11.1 R2.1",
        "DEBUG_TX": "R2.2 TP12.1",
        "MODULE_RX": "U1.AC8 TP13.1 R1.1",
        "USB loader/DM_CABLE": "J1.3 R5.1",
        "USB loader/DP_CABLE": "J1.4 R6.1",
        "USB loader/KEY_CABLE": "J1.6 R7.1",
        "USB loader/PRESENT_N": "J1.1 R3.2 U2.2",
        "USB0_DM": "R5.2 U1.CD18",
        "USB0_DP": "R6.2 U1.CD17",
        "VBUS_DET": "TP18.1 U1.CC18 U2.4",
        "RECOVERY_ADC": "R4.2 R7.2 TP19.1 U1.CD11",
        "VDD3V3_S3": "C1.1 R3.1 TP16.1 U1.AA3 U2.5",
        "VDD1V8_S3": "R4.1 TP17.1 U1.AA5",
        "unconnected-(U2-NC-Pad1)": "U2.1",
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
        support = render(work, CAD, 'PART="support"').slice(4.375)
        # The router must leave the entire metal support envelope on substrate.
        # 0.24 mm proof distance allows for polygon tessellation of the nominal 0.25 mm.
        assert (support.offset(.24) - board_face).is_empty()
        if drawing:
            aperture = mf.CrossSection([contours[1]], mf.FillRule.EvenOdd)
            draw_aperture(drawing, support, ribs, aperture)
        # Bounding boxes include assembly allowance and follow each native footprint orientation.
        for ref, (w, d, h) in {
            "R1": (1.25, 2.20, .65), "R2": (1.25, 2.20, .65),
            "R3": (1.25, 2.20, .65), "R4": (1.25, 2.20, .65),
            "R7": (1.25, 2.20, .65), "R5": (.70, 1.20, .50), "R6": (.70, 1.20, .50),
            "U2": (2.45, 2.40, 1.10), "C1": (2.20, 1.25, 1.05),
        }.items():
            fp = board.FindFootprintByReference(ref)
            assert fp.GetLayer() == pcbnew.B_Cu
            x, y = xy(fp.GetPosition())
            body = mf.Manifold.cube((w, d, h)).translate((x-w/2, y-d/2, 4.35-h))
            assert (body ^ host).is_empty() and (body ^ module).is_empty(), ref
        socket = board.FindFootprintByReference("J1")
        assert socket.GetLayer() == pcbnew.B_Cu and xy(socket.GetPosition()) == (108, 151.25)
        closed = render(work, CAD, 'PART="loader"')
        opened = render(work, CAD, 'PART="loader_open"')
        assert (closed ^ host).is_empty() and (closed ^ module).is_empty()
        assert not (opened ^ host).is_empty()
        assert abs(closed.bounding_box()[2] - host.bounding_box()[5] - .40) < .001
    print(f"20 connected nets checked; U1 footprint outstanding; PCB/CAD difference {delta:.4f} mm².")



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--drawing", type=Path)
    args = parser.parse_args()
    check(args.output, args.drawing)
