"""Export only the Box rear input board, including its assembly and inspection notes."""
import argparse
import csv
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parents[2]
BASE = ROOT / "Box/pcb/rear-power/Box-rear-power"
LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def export(output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory() as scratch:
        work = Path(scratch)
        board = str(BASE.with_suffix(".kicad_pcb"))
        sch = str(BASE.with_suffix(".kicad_sch"))

        def run(*args):
            subprocess.run(["kicad-cli", *args], check=True, stdout=subprocess.DEVNULL)

        run("sch", "erc", "--exit-code-violations", "-o", str(work/"erc.rpt"), sch)
        run("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", str(work/"drc.rpt"), board)
        run("pcb", "export", "gerbers", "-l", LAYERS, "-o", str(work/"gerber"), board)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", str(work/"gerber"), board)
        run("sch", "export", "pdf", "-o", str(work/"rear-input.pdf"), sch)
        run("pcb", "export", "pos", "--exclude-dnp", "--smd-only", "--format", "csv", "--units", "mm",
            "-o", str(work/"placement.csv"), board)
        with (work/"placement.csv").open() as stream:
            assert [row["Ref"] for row in csv.DictReader(stream)] == ["J1"]
        assert len(list((work/"gerber").glob("*.drl"))) == 2
        paste = next((work/"gerber").glob("*-F_Paste.gtp")).read_text()
        assert "TO.C,J1" in paste and "TO.C,J2" not in paste
        release = output/"Box-rear-USB-C-EVT.zip"
        with ZipFile(release, "w", ZIP_DEFLATED) as archive:
            for file in sorted(work.rglob("*")):
                if file.is_file():
                    archive.write(file, file.relative_to(work))
            archive.write(ROOT/"docs/engineering/box-rear-power.md", "assembly.md")
        with ZipFile(release) as archive:
            assert archive.testzip() is None
        print(release)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
