"""Export the P15 one-socket power coupon and check its fabrication and placement files."""

import argparse
import csv
import json
import re
from pathlib import Path
from shutil import copy2
from subprocess import run
from tempfile import TemporaryDirectory
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k
from export_fit_boards import ROOT, drill_hits

PROJECT = ROOT / "P15/pcb/ssd-power/P15-2280-power.kicad_pro"
POWER = set("2 4 12 14 16 18 70 72 74".split())
GROUND = set("1 3 9 15 21 27 33 39 45 51 57 71 73 75 MP".split())


def run_kicad(*args):
    run(["kicad-cli", *map(str, args)], check=True)


def flashes(data):
    if "%FSLAX46Y46" not in data or "%MOMM" not in data:
        raise ValueError("Unexpected Gerber units or precision")
    return {(int(x), -int(y)) for x, y in re.findall(r"^X(-?\d+)Y(-?\d+)D03\*", data, re.M)}


def verify_socket(board):
    contacts = [p for p in board.FindFootprintByReference("J1").Pads() if p.GetNumber()]
    assert len(contacts) == 69
    assert {p.GetNumber() for p in contacts if p.GetNetname() == "SSD_3V3"} == POWER
    assert {p.GetNumber() for p in contacts if p.GetNetname() == "GND"} == GROUND
    assert sum(p.GetNetname().startswith("unconnected-") for p in contacts) == 44
    assert sum(p.GetNumber() == "MP" and p.GetNetname() == "GND" for p in contacts) == 2
    return {(p.GetPosition().x, p.GetPosition().y) for p in contacts}


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    pcb = PROJECT.with_suffix(".kicad_pcb")
    sch = PROJECT.with_suffix(".kicad_sch")
    board = k.LoadBoard(str(pcb))
    contacts = verify_socket(board)
    run_kicad("sch", "erc", "--exit-code-violations", "-o", output / "ERC.rpt", sch)
    run_kicad("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", output / "DRC.rpt", pcb)
    run_kicad("sch", "export", "pdf", "-o", output / "schematic.pdf", sch)
    placement = output / "placement-mm.csv"
    run_kicad("pcb", "export", "pos", "--smd-only", "--format", "csv", "--units", "mm", "-o", placement, pcb)
    with placement.open() as f:
        placed = {r["Ref"]: r["Side"] for r in csv.DictReader(f)}
    assert placed == {r: ("top" if r == "J1" else "bottom") for r in ["J1","U1","C1","C2","C3","R1"]}
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        xml = work / "netlist.xml"
        run_kicad("sch", "export", "netlist", "--format", "kicadxml", "-o", xml, sch)
        with PROJECT.with_name("sourcing.csv").open() as f:
            purchased = {r["位号"]: r["料号"] for r in csv.DictReader(f)}
        components = ElementTree.parse(xml).findall("./components/comp")
        assert purchased == {c.get("ref"): c.findtext('./fields/field[@name="MPN"]') for c in components if c.get("ref") in placed}
        pads = [p for f in board.GetFootprints() for p in f.Pads()]
        back_paste = {(p.GetPosition().x,p.GetPosition().y) for p in pads if p.IsOnLayer(k.B_Paste)}
        fab = work / "fab"
        layers = "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
        run_kicad("pcb","export","gerbers","-l",layers,"-o",fab,pcb)
        run_kicad("pcb","export","drill","--excellon-separate-th","--excellon-units","mm","-o",fab,pcb)
        def layer(ext):
            file, = fab.glob("*." + ext)
            return file.read_text()
        assert contacts == flashes(layer("gtp"))
        assert contacts <= flashes(layer("gtl")) and contacts <= flashes(layer("gts"))
        assert back_paste == flashes(layer("gbp"))
        assert set(drill_hits((fab/(pcb.stem+"-NPTH.drl")).read_text())) == {(5,7.25,1.1),(25,7.25,1.6),(15,85.5,2.2)}
        vias = {(k.ToMM(v.GetPosition().x),k.ToMM(v.GetPosition().y),k.ToMM(v.GetDrillValue()))
                for v in board.GetTracks() if isinstance(v, k.PCB_VIA)}
        assert vias == set(drill_hits((fab/(pcb.stem+"-PTH.drl")).read_text()))
        specs = json.loads(layer("gbrjob"))["GeneralSpecs"]
        assert specs["LayerNumber"] == 2 and abs(specs["BoardThickness"]-1.2) < .001
        target = output/"P15-2280-power-Gerber.zip"
        with ZipFile(target, "w", ZIP_DEFLATED) as z:
            for item in sorted(fab.iterdir()):
                z.write(item,item.name)
        with ZipFile(target) as z:
            assert z.testzip() is None
    copy2(PROJECT.with_name("sourcing.csv"),output/"sourcing.csv")
    print(f"69 front lands, {len(back_paste)} back paste openings, {len(vias)} vias, three mechanical drills and six placements verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
