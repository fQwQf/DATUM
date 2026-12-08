"""Export four circuit-free PCB shape samples, using KiCad 9's pcbnew and CLI."""
import argparse
from pathlib import Path
import re
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "A14": "A14/pcb/A14-zoned-placement.kicad_pcb",
    "P15": "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb",
    "Cube": "Cube/pcb/Para_Cube_v1.1_CD8180_Mainboard.kicad_pcb",
    "Box": "Box/pcb/Para_Box_v1.2_RK3572_Mainboard.kicad_pcb",
}


def contour(board):
    poly = k.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(poly) or poly.OutlineCount() != 1 or poly.HoleCount(0):
        raise ValueError("Expected a single closed board outline")
    return [(point.x, point.y) for point in poly.Outline(0).CPoints()]


def export(model, source, dest):
    original = k.LoadBoard(str(ROOT/source))
    blank = k.BOARD()
    blank.SetCopperLayerCount(2)
    thickness = original.GetDesignSettings().GetBoardThickness()
    blank.GetDesignSettings().SetBoardThickness(thickness)
    for edge in original.GetDrawings():
        if edge.GetLayer() == k.Edge_Cuts:
            blank.Add(edge.Duplicate())
    holes = set()
    for footprint in original.GetFootprints():
        if footprint.GetFPID().GetLibNickname() == "MountingHole":
            pad, = footprint.Pads()
            if pad.GetAttribute() != k.PAD_ATTRIB_NPTH or pad.GetDrillSize() != k.VECTOR2I(2200000,2200000):
                raise ValueError("Check mount hole specification")
            xy = pad.GetPosition()
            holes.add((k.ToMM(xy.x), -k.ToMM(xy.y)))
            blank.Add(footprint.Duplicate())
    assert len(holes) == 4
    outline = contour(original)
    centre = original.GetBoardEdgesBoundingBox().GetCenter()
    text = k.PCB_TEXT(blank)
    text.SetText(f"{model}   MECHANICAL FIT ONLY   {k.ToMM(thickness):.1f} mm")
    text.SetTextSize(k.VECTOR2I(k.FromMM(1), k.FromMM(1)))
    text.SetTextThickness(k.FromMM(.18))
    text.SetLayer(k.F_SilkS)
    text.SetPosition(centre)
    blank.Add(text)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        board_file = work/f"{model}-fit-only.kicad_pcb"
        k.SaveBoard(str(board_file),blank)
        loaded = k.LoadBoard(str(board_file))
        assert set(contour(loaded)) == set(outline) and len(contour(loaded)) == len(outline)
        assert loaded.GetCopperLayerCount() == 2 and not list(loaded.GetTracks())
        assert loaded.GetDesignSettings().GetBoardThickness() == thickness
        plots = work/"plots"
        plots.mkdir()
        run = lambda args: subprocess.run(args,capture_output=True,text=True,check=True)
        run(["kicad-cli","pcb","drc","--exit-code-violations","-o",str(work/"drc.rpt"),str(board_file)])
        run(["kicad-cli","pcb","export","gerbers","-l","F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts",
             "-o",str(plots),str(board_file)])
        run(["kicad-cli","pcb","export","drill","--excellon-separate-th","--excellon-units","mm",
             "-o",str(plots),str(board_file)])
        drill, = plots.glob("*-NPTH.drl")
        contents = drill.read_text()
        hits = re.findall(r"^X([-\d.]+)Y([-\d.]+)$",contents,re.M)
        assert len(hits) == 4 and {(float(x), float(y)) for x,y in hits} == holes
        assert re.findall(r"^T\d+C([\d.]+)$",contents,re.M) == ["2.200"]
        archive = dest/f"{model}-fit-only.zip"
        with ZipFile(archive,"w",ZIP_DEFLATED) as z:
            for item in sorted(plots.iterdir()):
                z.write(item,item.name)
        with ZipFile(archive) as z:
            assert z.testzip() is None
        print(f"{model}: {k.ToMM(thickness):.1f} mm, four Ø2.20 NPTH, DRC clear -> {archive.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT/"build/evt/fit-boards")
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    for model, source in SOURCES.items():
        export(model, source, args.output)
