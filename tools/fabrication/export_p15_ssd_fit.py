"""Export a 1.2 mm unpowered P15 storage coupon from the current board, including a Gerber readback."""

import argparse
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"


def point(x, y):
    return k.VECTOR2I(k.FromMM(x), k.FromMM(y))


def cli(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True, capture_output=True)


def export(dest):
    dest.mkdir(parents=True, exist_ok=True)
    host = k.LoadBoard(str(SOURCE))
    trial = k.BOARD()
    trial.GetDesignSettings().SetBoardThickness(
        host.GetDesignSettings().GetBoardThickness()
    )
    # Move one actual bay, including the board edge caught by its removable clip.
    for ref in ("J_NVME1", "H_SSD1"):
        fp = host.FindFootprintByReference(ref).Duplicate()
        fp.SetPosition(fp.GetPosition() - point(54, 24))
        fp.SetParent(trial)
        trial.Add(fp)
        for pad in fp.Pads():
            pad.SetNetCode(0)
    corners = [point(0, 0), point(30, 0), point(30, 90), point(0, 90)]
    for a, b in zip(corners, corners[1:] + corners[:1], strict=True):
        edge = k.PCB_SHAPE(trial)
        edge.SetShape(k.SHAPE_T_SEGMENT)
        edge.SetLayer(k.Edge_Cuts)
        edge.SetWidth(k.FromMM(0.1))
        edge.SetStart(a)
        edge.SetEnd(b)
        trial.Add(edge)
    text = k.PCB_TEXT(trial)
    text.SetText("P15  /  2280  /  FIT ONLY")
    text.SetLayer(k.F_SilkS)
    text.SetPosition(point(15, 50))
    text.SetTextSize(point(1, 1))
    text.SetTextThickness(k.FromMM(0.16))
    trial.Add(text)
    # Plot from a disposable KiCad project so generated files stay out of the checkout.
    with TemporaryDirectory() as directory:
        work = Path(directory)
        board = work / "P15-2280-fit.kicad_pcb"
        k.SaveBoard(str(board), trial)
        libs = (
            (SOURCE.parent / "fp-lib-table")
            .read_text()
            .replace("${KIPRJMOD}", str(SOURCE.parent))
        )
        (work / "fp-lib-table").write_text(libs)
        (work / "P15-2280-fit.kicad_pro").write_text("{}")
        cli("pcb", "drc", "--exit-code-violations", "-o", dest / "fit-DRC.rpt", board)
        fab = work / "CAM"
        cli(
            "pcb",
            "export",
            "gerbers",
            "--layers",
            "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts",
            "-o",
            fab,
            board,
        )
        cli("pcb", "export", "drill", "--excellon-units", "mm", "-o", fab, board)
        copper_fp = trial.FindFootprintByReference("J_NVME1")
        expected = {
            (round(k.ToMM(p.GetPosition().x), 5), round(-k.ToMM(p.GetPosition().y), 5))
            for p in copper_fp.Pads()
            if p.GetNumber()
        }
        assert len(expected) == 69
        for suffix in ("gtl", "gts", "gtp"):
            data = next(fab.glob(f"*.{suffix}")).read_text()
            assert "%FSLAX46Y46" in data and "%MOMM" in data
            points = {
                (int(x) / 1e6, int(y) / 1e6)
                for x, y in re.findall(r"^X(-?\d+)Y(-?\d+)D03\*", data, re.MULTILINE)
            }
            # Mask may also open the three mechanical holes.
            assert points == expected if suffix != "gts" else expected <= points
        holes = {}
        for path in fab.glob("*.drl"):
            tool = None
            diameters = {}
            for line in path.read_text().splitlines():
                if m := re.fullmatch(r"T(\d+)C([\d.]+)", line):
                    diameters[m[1]] = float(m[2])
                elif m := re.fullmatch(r"T(\d+)", line):
                    tool = m[1]
                elif m := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
                    holes[float(m[1]), float(m[2])] = diameters[tool]
        assert holes == {(5, -7.25): 1.1, (25, -7.25): 1.6, (15, -85.5): 2.2}, holes
        with ZipFile(dest / "P15-2280-fit-Gerber.zip", "w", ZIP_DEFLATED) as z:
            for p in sorted(fab.iterdir()):
                z.write(p, p.name)
        with ZipFile(dest / "P15-2280-fit-Gerber.zip") as z:
            assert z.testzip() is None
        print(
            "30 x 90 x 1.20 mm; front edge 4.50 mm from retention hole; 69 lands and three drills verified."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
