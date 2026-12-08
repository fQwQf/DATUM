"""Verify and plot the unpowered Cube SATA receptacle coupon for small-lot fabrication."""
import argparse
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "Cube/pcb/sata-fit/Cube-SATA-fit.kicad_pcb"


def export(dest):
    board = k.LoadBoard(str(PCB))
    jack = board.FindFootprintByReference("J1")
    assert len(list(jack.Pads())) == 24
    polygon = k.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(polygon) and polygon.OutlineCount() == 1
    outline = polygon.Outline(0).BBox()
    assert (outline.GetWidth(), outline.GetHeight()) == (54000000, 14000000)
    # The maker draws 15 and 7 contacts on a common 1.27 mm grid.
    for number, index in enumerate([*range(15), *range(19, 26)], 1):
        pad = jack.FindPadByNumber(f"M{number:02}")
        probe = next(iter(board.FindFootprintByReference(f"TP{number}").Pads()))
        assert pad.GetPosition().x == round((-15.875 + 1.27 * index) * 1e6)
        assert pad.GetSize() == k.VECTOR2I(900000, 3400000)
        assert pad.GetNetname() == probe.GetNetname() == f"M{number:02}"
    for name, x in [("H1", -20750000), ("H2", 20750000)]:
        hold = jack.FindPadByNumber(name)
        assert hold.GetPosition() == k.VECTOR2I(x, 0)
        assert hold.GetDrillSize() == k.VECTOR2I(1600000, 1600000)
    dest.mkdir(exist_ok=True, parents=True)
    run(["kicad-cli","pcb","drc","--exit-code-violations","-o",str(dest/"DRC.rpt"),str(PCB)],check=True)
    with TemporaryDirectory() as temp:
        work = Path(temp)
        run(["kicad-cli","pcb","export","gerbers","-l",
             "F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts",
             "-o",temp,str(PCB)],check=True)
        run(["kicad-cli","pcb","export","drill","--excellon-separate-th",
             "--excellon-units","mm","-o",temp,str(PCB)],check=True)
        drill = (work / (PCB.stem + "-PTH.drl")).read_text().splitlines()
        assert any("C1.600" in line for line in drill)
        assert sum(line.startswith("X") for line in drill) == 2
        with ZipFile(dest/"Cube-SATA-fit-Gerber.zip","w",ZIP_DEFLATED) as out:
            for file in sorted(work.iterdir()):
                out.write(file,file.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    export(parser.parse_args().output)
