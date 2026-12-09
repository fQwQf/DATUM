"""Export the A14 4 V host for an unpopulated-compute, electronic-load test."""
import argparse
import csv
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT/"A14/pcb/core-host/A14-Core-host"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"
NETS = {
    "VSYS": "C1.1 C2.1 C3.1 R4.1 TP1.1 U1.8",
    "GND": "C1.2 C2.2 C3.2 C5.2 C6.2 C7.2 J2.1 NT1.2 TP2.1 TP4.1 TP6.1 U1.9",
    "AGND": "NT1.1 R2.2 R3.2 R5.2 U1.3",
    "EN": "R4.2 R5.1 TP8.1 U1.1",
    "FB": "C8.2 R1.2 R2.1 U1.2",
    "MODE": "R3.1 U1.10",
    "BOOT": "C4.1 U1.7",
    "SW": "C4.2 L1.1 U1.6",
    "CORE_4V": "C5.1 C6.1 C7.1 C8.1 J1.1 L1.2 R1.1 R6.1 TP3.1 TP5.1",
    "POWER_GOOD": "R6.2 TP7.1 U1.4",
    "unconnected-(U1-SS-Pad5)": "U1.5",
}


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as tmp:
        work = Path(tmp)/"files"
        work.mkdir()
        sch = PROJECT.with_suffix(".kicad_sch")
        board = PROJECT.with_suffix(".kicad_pcb")

        def run(*args):
            subprocess.run(["kicad-cli", *args], check=True, stdout=subprocess.DEVNULL)

        run("sch", "erc", "--exit-code-violations", "-o", work/"erc.rpt", sch)
        run("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", work/"drc.rpt", board)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", work/"netlist.xml", sch)
        run("sch", "export", "pdf", "-o", work/"schematic.pdf", sch)
        run("pcb", "export", "gerbers", "-l", LAYERS, "-o", work/"gerber", board)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", work/"gerber", board)
        run("pcb", "export", "pos", "--exclude-dnp", "--format", "csv", "--units", "mm",
            "-o", work/"placement.csv", board)

        design = ET.parse(work/"netlist.xml")
        nets = {n.get("name").lstrip("/"): {p.get("ref")+"."+p.get("pin") for p in n}
                for n in design.findall(".//nets/net")}
        assert nets == {k: set(v.split()) for k, v in NETS.items()}
        populated = set()
        with (work/"bom.csv").open("w", newline="", encoding="utf-8-sig") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Reference", "Value", "MPN", "Footprint", "Qty"])
            for item in design.findall(".//components/comp"):
                ref = item.get("ref")
                if ref.startswith(("TP", "NT")):
                    continue
                mpn = item.findtext("fields/field[@name='MPN']")
                assert mpn, ref
                populated.add(ref)
                writer.writerow([ref, item.findtext("value"), mpn, item.findtext("footprint"), 1])
        with (work/"placement.csv").open() as stream:
            placed = list(csv.DictReader(stream))
        assert {p["Ref"] for p in placed} == populated and len(placed) == 18
        files = list((work/"gerber").iterdir())
        for ext in [".gtl", ".g1", ".g2", ".gbl", ".gtp", ".gm1", ".gbrjob"]:
            assert any(p.suffix == ext for p in files), ext
        assert len([p for p in files if p.suffix == ".drl"]) == 2
        job = json.loads(next(p for p in files if p.suffix == ".gbrjob").read_text())
        assert job["GeneralSpecs"]["LayerNumber"] == 4 and job["GeneralSpecs"]["BoardThickness"] == .8
        shutil.copy(PROJECT.parent/"README.md", work/"assembly.md")
        shutil.copy(ROOT/"docs/engineering/a14-host-power.png", work/"placement-guide.png")
        archive = Path(tmp)/"A14-core-host-4V-EVT.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as package:
            for file in sorted(work.rglob("*")):
                if file.is_file():
                    package.write(file, file.relative_to(work))
        with ZipFile(archive) as package:
            assert package.testzip() is None
        dest = output/archive.name
        archive.replace(dest)
        print(dest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
