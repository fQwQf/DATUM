"""Check the Cube 5 V power board against its component pinout and export a pilot build."""
import argparse
import csv
from pathlib import Path
import shutil
from subprocess import run
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Cube/pcb/sata-power/Cube-SATA-5V.kicad_pro"


def check_design(board, xml):
    sch = ET.parse(xml)
    schematic = {(node.get("ref"), node.get("pin")): net.get("name")
                 for net in sch.findall(".//nets/net") for node in net.findall("node")}
    copper = {(fp.GetReference(), pad.GetNumber()): pad.GetNetname()
              for fp in board.GetFootprints() for pad in fp.Pads() if pad.GetNumber()}
    expected = {("J1", "1"): "VIN_5V1", ("J1", "2"): "GND"}
    for bay in (1, 2):
        gnd, vin = "GND", "VIN_5V1"
        slew, en, out, fault, limit, select, mid = [
            f"{name}_{bay}" for name in ("SLEW", "EN", "SATA5V", "FAULT_N", "ILM", "OVC", "OVCMID")]
        # TPS259620DDA top view and exposed pad, then the other components in this channel.
        pins = {f"U{bay}": [gnd, slew, en, vin, out, fault, limit, select, gnd],
                f"C{bay}1": [vin,gnd], f"C{bay}2": [slew,gnd], f"C{bay}3": [out,gnd],
                f"R{bay}1": [limit,gnd], f"R{bay}2": [select,mid], f"R{bay}3": [mid,gnd],
                f"R{bay}4": [en,gnd], f"R{bay}5": [fault,vin], f"D{bay}1": [out,gnd],
                f"J{bay}1": [vin,en,gnd], f"J{bay}2": [out,gnd],
                f"TP{bay}1": [fault], f"TP{bay}2": [gnd]}
        for ref, nets in pins.items():
            expected.update({(ref,str(pin)):net for pin,net in enumerate(nets,1)})
    assert schematic == copper == expected, "Schematic, pads or branch topology has changed"
    with PROJECT.with_name("sourcing.csv").open() as handle:
        mpns = {ref:row["料号"] for row in csv.DictReader(handle) for ref in row["位号"].split()
                if not ref.startswith("JP")}
    schematic_mpns = {comp.get("ref"): field.text for comp in sch.findall(".//components/comp")
                      for field in comp.findall('./fields/field[@name="MPN"]')}
    assert schematic_mpns == mpns
    assert board.GetCopperLayerCount() == 2
    assert all(zone.IsFilled() and zone.GetNetname()=="GND" for zone in board.Zones())
    assert {zone.GetLayer() for zone in board.Zones()} == {pcbnew.F_Cu,pcbnew.B_Cu}


def export(out):
    out.mkdir(parents=True, exist_ok=True)
    pcb = PROJECT.with_suffix(".kicad_pcb")
    schematic = PROJECT.with_suffix(".kicad_sch")
    def cli(*args):
        run(["kicad-cli", *map(str,args)],check=True)
    cli("sch","erc","--exit-code-violations","-o",out/"ERC.rpt",schematic)
    cli("pcb","drc","--schematic-parity","--exit-code-violations","-o",out/"DRC.rpt",pcb)
    cli("sch","export","pdf","-o",out/"schematic.pdf",schematic)
    cli("pcb","export","pos","--format","csv","--units","mm","--smd-only",
        "-o",out/"SMT-position.csv",pcb)
    cli("pcb","export","svg","--layers","F.Fab,Edge.Cuts","--page-size-mode","2",
        "--exclude-drawing-sheet","-o",out/"assembly-top.svg",pcb)
    shutil.copy2(PROJECT.with_name("sourcing.csv"),out/"sourcing.csv")
    with TemporaryDirectory() as temp:
        work = Path(temp)
        cli("sch","export","netlist","--format","kicadxml","-o",work/"nets.xml",schematic)
        check_design(pcbnew.LoadBoard(str(pcb)),work/"nets.xml")
        plots = work/"plots"
        plots.mkdir()
        cli("pcb","export","gerbers","-l","F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts",
            "-o",plots,pcb)
        cli("pcb","export","drill","--excellon-separate-th","--excellon-units","mm","-o",plots,pcb)
        drills = (plots/(pcb.stem+"-NPTH.drl")).read_text().splitlines()
        assert any("C3.200" in line for line in drills) and sum(l.startswith("X") for l in drills)==4
        with ZipFile(out/"Cube-SATA-5V-Gerber.zip","w",ZIP_DEFLATED) as archive:
            for file in sorted(plots.iterdir()):
                archive.write(file,file.name)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    export(parser.parse_args().output)
