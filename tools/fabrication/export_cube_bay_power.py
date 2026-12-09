"""Verify and export the two identical Cube SATA bay protection boards (one design)."""

import argparse
import csv
import math
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from shutil import copy2
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/verification"))
from cube_spinup_budget import copper_resistivity, divider_volts, route

PROJECT = ROOT / "Cube/pcb/sata-bay/Cube-SATA-bay.kicad_pro"


def verify(board, netlist):
    gnd, vin, out = "GND", "IN_5V", "DRIVE_5V"
    pins = {
        "U1": [gnd, None, gnd]
        + [out] * 5
        + [vin] * 5
        + ["EN", "OVP", gnd, "ILIM", "SLEW", "IMON", "FAULT_N", gnd],
        "J1": [vin, gnd],
        "J2": [out, gnd],
        "D1": [out, gnd],
        "C1": [vin, gnd],
        "C2": [out, gnd],
        "C3": ["SLEW", gnd],
        "R1": ["EN", vin],
        "R2": [gnd, "EN"],
        "R3": ["OVP", vin],
        "R4": ["OVP", gnd],
        "R5": ["ILIM", gnd],
        "R6": ["IMON", gnd],
        "R7": ["FAULT_N", vin],
        "TP1": ["EN"],
        "TP2": ["IMON"],
        "TP3": ["FAULT_N"],
        "TP4": [gnd],
    }
    expected = {
        (r, str(i)): net or "unconnected-(U1-PGOOD-Pad2)"
        for r, nets in pins.items()
        for i, net in enumerate(nets, 1)
    }
    footprints = {fp.GetReference(): fp for fp in board.GetFootprints()}
    actual = {
        (r, p.GetNumber()): p.GetNetname() for r, fp in footprints.items() for p in fp.Pads() if p.GetNumber()
    }
    tree = ET.parse(netlist)
    schematic = {
        (n.get("ref"), n.get("pin")): net.get("name")
        for net in tree.findall(".//nets/net")
        for n in net.findall("node")
    }
    assert expected == actual == schematic, (
        "RVC pinout, protection topology or solder terminal polarity changed"
    )
    with PROJECT.with_name("sourcing.csv").open() as f:
        bought = {r: row["料号"] for row in csv.DictReader(f) for r in row["位号"].split()}
    specified = {
        c.get("ref"): c.findtext('./fields/field[@name="MPN"]')
        for c in tree.findall("./components/comp")
        if c.find('./fields/field[@name="MPN"]') is not None
    }
    assert bought == specified
    ic = footprints["U1"]
    assert bought["U1"] == "TPS25940LRVCR"
    # Independent reconstruction of the TI RVC0020A recommended land pattern.
    lands = {}
    for i in range(6):
        lands[str(i + 1)] = (-1.25 + i * 0.5, 1.4, 0.20, 0.60)
        lands[str(i + 11)] = (1.25 - i * 0.5, -1.4, 0.20, 0.60)
    for i in range(4):
        lands[str(i + 7)] = (1.9, 0.75 - i * 0.5, 0.60, 0.20)
        lands[str(i + 17)] = (-1.9, -0.75 + i * 0.5, 0.60, 0.20)
    lands["21"] = (0, 0, 2.60, 1.60)

    def xy(v):
        return pcbnew.ToMM(v.x), pcbnew.ToMM(v.y)

    for pin, geometry in lands.items():
        pad = ic.FindPadByNumber(pin)
        assert all(
            abs(a - b) < 1e-5
            for a, b in zip((*xy(pad.GetPosition() - ic.GetPosition()), *xy(pad.GetSize())), geometry)
        )
    assert not ic.FindPadByNumber("21").IsOnLayer(pcbnew.F_Paste)
    windows = sorted(
        (*xy(p.GetPosition() - ic.GetPosition()), *xy(p.GetSize()))
        for p in ic.Pads()
        if not p.GetNumber() and p.IsOnLayer(pcbnew.F_Paste)
    )
    assert windows == [(-0.675, 0, 1.15, 1.47), (0.675, 0, 1.15, 1.47)]
    vias = {
        xy(t.GetPosition() - ic.GetPosition())
        for t in board.GetTracks()
        if isinstance(t, pcbnew.PCB_VIA)
        and t.GetDrillValue() == pcbnew.FromMM(0.20)
        and t.GetNetname() == gnd
    }
    assert vias == {(x, y) for x in (-1, 0, 1) for y in (-0.5, 0.5)}
    planes = [z for z in board.Zones() if not z.GetIsRuleArea()]
    assert {z.GetLayer() for z in planes} == {pcbnew.F_Cu, pcbnew.B_Cu} and all(
        z.GetNetname() == gnd and z.IsFilled() for z in planes
    )


def budget(board, output):
    """Use the highest single-pin path resistance per side, without credit for parallel pins."""
    worst = []
    with (output / "pin-paths.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["terminal", "U1_pin", "route_mm", "copper_squares"])
        for net, ref, pins in [("IN_5V", "J1", range(9, 14)), ("DRIVE_5V", "J2", range(4, 9))]:
            resistances = []
            for pin in pins:
                path = route(board, net, (ref, "1"), ("U1", str(pin)))
                lengths = [math.dist(a, b) for a, b, _ in path]
                squares = sum(length / edge[2] for length, edge in zip(lengths, path))
                resistances.append(squares)
                w.writerow([ref, pin, round(sum(lengths) / 1e6, 4), round(squares, 5)])
            worst.append(max(resistances))
    with (output / "disk-voltage.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "copper_um",
                "temperature_C",
                "positive_pcb_mV",
                "feed_pair_mV",
                "drive_pair_mV",
                "efuse_mV",
                "ground_contacts_mV",
                "dynamic_mV",
                "disk_min_V",
                "upper_screen_V",
            ]
        )
        for um, temp in [(35, 20), (30, 70)]:
            e = 0.001 + 25e-6 * abs(temp - 25)
            j = 0.005 + 100e-6 * abs(temp - 25)
            lo = divider_volts(0.591, 1 - e, 1 + e, 1 - j, 49.9 * (1 + j))
            hi = divider_volts(0.609, 1 + e, 1 - e, 1 + j, 49.9 * (1 - j))
            rho = copper_resistivity(temp)
            # Each bay has its own pair from the regulator star point.
            drops = [
                1.2 * rho * sum(worst) / (um / 1000),
                1.2 * rho * 160 / 0.75,
                1.2 * rho * 200 / 0.50,
                1.2 * 64,
                1.2 * 20,
                50,
            ]
            w.writerow(
                [
                    um,
                    temp,
                    *[round(v, 4) for v in drops],
                    round(lo - sum(drops) / 1000, 5),
                    round(hi + 0.050, 5),
                ]
            )


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    sch = PROJECT.with_suffix(".kicad_sch")
    pcb = PROJECT.with_suffix(".kicad_pcb")

    def cli(*args):
        run(["kicad-cli", *map(str, args)], check=True)

    cli("sch", "erc", "--exit-code-violations", "-o", output / "ERC.rpt", sch)
    cli("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", output / "DRC.rpt", pcb)
    cli("sch", "export", "pdf", "-o", output / "schematic.pdf", sch)
    cli(
        "pcb",
        "export",
        "pos",
        "--format",
        "csv",
        "--units",
        "mm",
        "--smd-only",
        "-o",
        output / "placement.csv",
        pcb,
    )
    cli(
        "pcb",
        "export",
        "svg",
        "--mode-single",
        "--layers",
        "F.Cu,F.Silkscreen,Edge.Cuts",
        "--page-size-mode",
        "2",
        "--exclude-drawing-sheet",
        "-o",
        output / "top-copper.svg",
        pcb,
    )
    with TemporaryDirectory() as temp:
        tmp = Path(temp)
        cli("sch", "export", "netlist", "--format", "kicadxml", "-o", tmp / "pins.xml", sch)
        board = pcbnew.LoadBoard(str(pcb))
        verify(board, tmp / "pins.xml")
        budget(board, output)
        # Draw assembly references on a temporary fabrication view; keep source silkscreen readable.
        locations = {
            "U1": (24.2, 15.4),
            "R1": (26.5, 7.7),
            "R2": (21.2, 2.4),
            "R3": (20.3, 5.6),
            "R4": (16.7, 5.1),
            "R5": (16, 8),
            "R6": (15.2, 15.5),
            "R7": (18.5, 18.55),
            "C1": (33, 3),
            "C2": (32, 22.4),
            "C3": (16, 10.6),
            "D1": (36, 14.9),
            "J1": (44, 6.2),
            "J2": (44, 17.8),
            "TP1": (25.9, 1.65),
            "TP2": (12, 12.8),
            "TP3": (12.5, 20.1),
            "TP4": (8, 15.5),
        }
        for ref, (x, y) in locations.items():
            footprint = board.FindFootprintByReference(ref)
            for graphic in list(footprint.GraphicalItems()):
                if isinstance(graphic, pcbnew.PCB_TEXT) and graphic.GetLayer()==pcbnew.F_Fab:
                    graphic.SetText("")
            field = footprint.Reference()
            field.SetLayer(pcbnew.F_Fab)
            field.SetTextAngle(pcbnew.EDA_ANGLE(0, pcbnew.DEGREES_T))
            field.SetPosition(pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)))
            field.SetTextSize(pcbnew.VECTOR2I(pcbnew.FromMM(0.7), pcbnew.FromMM(0.7)))
            field.SetTextThickness(pcbnew.FromMM(0.12))
            field.SetVisible(True)
        diagram = tmp / "assembly.kicad_pcb"
        pcbnew.SaveBoard(str(diagram), board)
        cli(
            "pcb",
            "export",
            "svg",
            "--mode-single",
            "--layers",
            "F.Fab,Edge.Cuts",
            "--black-and-white",
            "--sketch-pads-on-fab-layers",
            "--page-size-mode",
            "2",
            "--exclude-drawing-sheet",
            "-o",
            output / "assembly-top.svg",
            diagram,
        )
        plots = tmp / "plots"
        plots.mkdir()
        cli(
            "pcb",
            "export",
            "gerbers",
            "-l",
            "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts",
            "-o",
            plots,
            pcb,
        )
        cli("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm", "-o", plots, pcb)
        npth = (plots / (pcb.stem + "-NPTH.drl")).read_text()
        assert (
            "C2.800" in npth and "C2.200" in npth and sum(s.startswith("X") for s in npth.splitlines()) == 7
        )
        with ZipFile(output / "Cube-SATA-bay-Gerber.zip", "w", ZIP_DEFLATED) as z:
            for file in sorted(plots.iterdir()):
                z.write(file, file.name)
    copy2(PROJECT.with_name("sourcing.csv"), output / "sourcing.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
