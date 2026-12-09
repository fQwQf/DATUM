"""Export and verify the stand-alone A14 USB loader fixture with KiCad 9."""
import argparse
import csv
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "prototypes/A14/USB-loader/A14-USB-loader-fixture"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
CABLE = "05-06-A-0050-A-4-06-4-T-HF"


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as scratch:
        work = Path(scratch) / "manufacturing"
        work.mkdir()
        board = PROJECT.with_suffix(".kicad_pcb")
        schematic = PROJECT.with_suffix(".kicad_sch")

        def run(*args):
            subprocess.run(["kicad-cli", *args], check=True, stdout=subprocess.DEVNULL)

        run("sch", "erc", "--exit-code-violations", "-o", work/"erc.rpt", schematic)
        run("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", work/"drc.rpt", board)
        run("sch", "export", "pdf", "-o", work/"schematic.pdf", schematic)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", work/"netlist.xml", schematic)
        run("pcb", "export", "gerbers", "-l", LAYERS, "-o", work/"gerber", board)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", work/"gerber", board)
        run("pcb", "export", "pos", "--exclude-dnp", "--format", "csv", "--units", "mm",
            "-o", work/"placement.csv", board)

        design = ET.parse(work/"netlist.xml")
        expected = {
            "GND": "D1.2 J1.5 J1.6 J2.2 J2.5 Q1.2 R1.2 SW1.2",
            "KEY_CABLE": "J2.6 SW1.1",
            "PRESENT_N": "J2.1 Q1.3",
            "USB_5V": "D1.5 J1.1 Q1.1 R1.1",
            "USB_DM": "D1.1 D1.6 J1.2 J2.3",
            "USB_DP": "D1.3 D1.4 J1.3 J2.4",
            "unconnected-(J1-ID-Pad4)": "J1.4",
        }
        actual = {net.get("name").lstrip("/"): {p.get("ref")+"."+p.get("pin") for p in net}
                  for net in design.findall(".//nets/net")}
        assert actual == {name: set(nodes.split()) for name, nodes in expected.items()}
        components = design.findall(".//components/comp")
        with (work/"bom.csv").open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(("Reference", "Value", "MPN", "Footprint", "Qty"))
            for part in components:
                mpn = part.findtext("fields/field[@name='MPN']")
                assert mpn, part.get("ref")
                writer.writerow((part.get("ref"), part.findtext("value"), mpn, part.findtext("footprint"), 1))
            writer.writerow(("Cable", "GCT 6-way 50mm FFC", CABLE, "Off-board", 1))
        with (work/"placement.csv").open() as stream:
            assert {row["Ref"] for row in csv.DictReader(stream)} == {p.get("ref") for p in components}
        films = list((work/"gerber").glob("*"))
        for ext in [".gtl", ".g1", ".g2", ".gbl", ".gtp", ".gm1", ".gbrjob"]:
            assert any(p.suffix == ext for p in films), (ext, films)
        assert len([p for p in films if p.suffix == ".drl"]) == 2
        shutil.copyfile(PROJECT.parent/"README.md", work/"assembly.md")
        archive = Path(scratch)/"A14-USB-loader-EVT.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for file in sorted(work.rglob("*")):
                if file.is_file():
                    package.write(file, file.relative_to(work))
        with ZipFile(archive) as package:
            assert package.testzip() is None
        destination = output/archive.name
        archive.replace(destination)
        print(destination)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
