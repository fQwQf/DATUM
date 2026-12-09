"""Export the four current full-size, unpowered mechanical fit boards (OpenSCAD and KiCad 9)."""
import argparse
from collections import Counter
from itertools import pairwise
from math import dist
from pathlib import Path
import re
import subprocess
import shutil
import struct
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
# KiCad component-side coordinates: x = case X - ox; y = oy - case Y.
BOARDS = {
    "A14": ("A14/cad/internal-assembly.scad", "power_bay_board()", (30, 202),
            "A14/pcb/A14-zoned-placement.kicad_pcb"),
    "P15": ("P15/cad/internal-fit.scad", 'p15_internal_fit("board")', (37, 222),
            "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"),
    "Cube": ("Cube/cad/Para_Cube_v1.1.scad", "board()", (7, 149),
             "Cube/pcb/Para_Cube_v1.1_CD8180_Mainboard.kicad_pcb"),
    "Box": ("Box/cad/field-terminal.scad", "port_main()", (4, 78),
            "Box/pcb/Para_Box_v1.2_RK3572_Mainboard.kicad_pcb"),
}


def mesh_bounds(path):
    data = path.read_bytes()
    count, = struct.unpack_from("<I", data, 80)
    if count == 0 or len(data) != 84 + 50 * count:
        raise ValueError(f"Invalid binary STL: {path}")
    vertices = [row[i:i+3] for row in struct.iter_unpack("<12fH", data[84:])
                for i in (3, 6, 9)]
    return [(min(axis), max(axis)) for axis in zip(*vertices)]


def cad_profile(model, work):
    cad, module, (ox, oy), _ = BOARDS[model]
    wrapper = work / "profile.scad"
    flags = ["-D", "POSITIONS=7"] if model == "Box" else []
    solid = work / "board-solid.stl"
    wrapper.write_text(f"use <{ROOT/cad}>\n$fn=36; {module};\n")
    subprocess.run(["openscad", "--hardwarnings", *flags, "--export-format", "binstl", "-o", solid, wrapper],
                   check=True, capture_output=True)
    zmin, zmax = mesh_bounds(solid)[2]
    wrapper.write_text(f'use <{ROOT/cad}>\n$fn=36; projection() scale([1,-1,1]) '
                       f'translate([{-ox},{-oy},0]) {module};\n')
    dxf = work / "profile.dxf"
    subprocess.run(["openscad", "--hardwarnings", *flags, "-o", dxf, wrapper], check=True, capture_output=True)
    # OpenSCAD exports ordered LINE entities for each closed projected contour.
    rings, ring = [], []
    lines = [line.strip() for line in dxf.read_text().splitlines()]
    entities = []
    for code, value in zip(lines[::2], lines[1::2], strict=True):
        if code == "0":
            entities.append({})
        entities[-1][code] = value
    for fields in entities:
        if fields["0"] != "LINE":
            continue
        a, b = [(float(fields[x]), float(fields[y])) for x, y in (("10", "20"), ("11", "21"))]
        if ring and ring[-1] != a:
            raise ValueError(f"{model}: open or unordered CAD contour")
        if not ring:
            ring.append(a)
        if b == ring[0]:
            rings.append(ring)
            ring = []
        else:
            ring.append(b)
    if ring or not rings:
        raise ValueError(f"{model}: invalid CAD projection")
    outer = max(rings, key=lambda r: abs(sum(x*v-y*u for (x,y),(u,v) in pairwise(r+[r[0]]))))
    drills = Counter()
    for points in rings:
        if points is outer:
            continue
        xs, ys = zip(*points)
        cx, cy = (min(xs)+max(xs))/2, (min(ys)+max(ys))/2
        diameter = max(xs)-min(xs)
        if any(abs(dist((cx, cy), p)-diameter/2) > .002 for p in points):
            raise ValueError(f"{model}: unexpected non-circular cutout")
        drills[round(cx, 3), round(cy, 3), round(diameter, 3)] += 1
    return outer, drills, zmax-zmin


def drill_hits(data):
    sizes, tool = {}, None
    for line in data.splitlines():
        if m := re.fullmatch(r"T(\d+)C([\d.]+)", line):
            sizes[m[1]] = float(m[2])
        elif m := re.fullmatch(r"T(\d+)", line):
            tool = m[1]
        elif m := re.fullmatch(r"X(-?[\d.]+)Y(-?[\d.]+)", line):
            yield float(m[1]), -float(m[2]), sizes[tool]


def check_cam(plots, outline, holes, lands):
    def file(suffix):
        item, = plots.glob("*." + suffix)
        return item.read_text()

    def segment(a, b):
        return tuple(sorted((a, b)))

    def cam_point(p):
        return (round(p[0]*1e6), -round(p[1]*1e6))

    expected = Counter(segment(cam_point(a), cam_point(b)) for a,b in pairwise(outline+[outline[0]]))
    actual = Counter()
    previous = None
    profile = file("gm1")
    if "%FSLAX46Y46*%" not in profile or "%MOMM*%" not in profile:
        raise ValueError("Expected KiCad metric 4.6 profile coordinates")
    for x, y, op in re.findall(r"^X(-?\d+)Y(-?\d+)D(01|02)\*$", profile, re.M):
        xy = (int(x), int(y))
        if op == "01":
            actual[segment(previous, xy)] += 1
        previous = xy
    if actual != expected:
        raise ValueError("Plotted routing centreline differs from the CAD perimeter")

    found = Counter()
    for path in plots.glob("*.drl"):
        for x, y, size in drill_hits(path.read_text()):
            if not path.name.endswith("-NPTH.drl"):
                raise ValueError("Unexpected plated drill")
            found[x, y, size] += 1
    if found != holes:
        raise ValueError(f"Drill file differs from mechanical CAD: {found} / {holes}")
    openings = Counter(cam_point((x, y)) for x, y, _ in holes.elements())
    expected_flashes = {"gtl": lands, "gbl": Counter(), "gts": lands + openings, "gbs": openings}
    if lands:
        expected_flashes["gtp"] = lands
    for suffix, wanted in expected_flashes.items():
        data = file(suffix)
        points = Counter((int(x), int(y)) for x, y in
                         re.findall(r"^X(-?\d+)Y(-?\d+)D03\*$", data, re.M))
        if points != wanted:
            raise ValueError(f"Unexpected {suffix} flashes")
        if suffix in ("gtl", "gbl") and re.search(r"(?m)(?:^G36\*|D01\*$)", data):
            raise ValueError("Unexpected copper tracks or regions on fit board")


def export(model, dest, records=None):
    source = ROOT / BOARDS[model][3]
    original = k.LoadBoard(str(source))
    blank = k.BOARD()
    blank.SetCopperLayerCount(2)
    thickness = original.GetDesignSettings().GetBoardThickness()
    blank.GetDesignSettings().SetBoardThickness(thickness)
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        outline, holes, cad_thickness = cad_profile(model, work)
        if abs(k.ToMM(thickness) - cad_thickness) > .001:
            raise ValueError(f"{model}: CAD and PCB material thickness differ")
        for a, b in pairwise(outline + [outline[0]]):
            edge = k.PCB_SHAPE(blank)
            edge.SetShape(k.SHAPE_T_SEGMENT)
            edge.SetStart(k.VECTOR2I(*(round(v * 1e6) for v in a)))
            edge.SetEnd(k.VECTOR2I(*(round(v * 1e6) for v in b)))
            edge.SetLayer(k.Edge_Cuts)
            edge.SetWidth(k.FromMM(.15))
            blank.Add(edge)
        selected = {"H1", "H2", "H3", "H4"}
        if model == "P15":
            selected.update(("H_SSD1", "H_SSD2", "J_NVME1", "J_NVME2"))
        lands = Counter()
        for ref in sorted(selected):
            original_fp = original.FindFootprintByReference(ref)
            if not original_fp:
                raise ValueError(f"{model}: missing {ref}")
            fp = original_fp.Duplicate()
            fp.SetParent(blank)
            blank.Add(fp)
            for pad in fp.Pads():
                if pad.GetAttribute() == k.PAD_ATTRIB_SMD:
                    xy = pad.GetPosition()
                    lands[xy.x, -xy.y] += 1
                    pad.SetNetCode(0)
        if sum(lands.values()) != (138 if model == "P15" else 0):
            raise ValueError(f"{model}: socket pad count mismatch")
        text = k.PCB_TEXT(blank)
        text.SetText(f"{model}   MECHANICAL FIT ONLY   {k.ToMM(thickness):.1f} mm")
        text.SetTextSize(k.VECTOR2I(k.FromMM(1), k.FromMM(1)))
        text.SetTextThickness(k.FromMM(.18))
        text.SetLayer(k.F_SilkS)
        text.SetPosition(blank.GetBoardEdgesBoundingBox().GetCenter())
        blank.Add(text)
        board = work/f"{model}-fit-only.kicad_pcb"
        k.SaveBoard(str(board), blank)
        if model == "P15":
            (work/"fp-lib-table").write_text((source.parent/"fp-lib-table").read_text()
                                             .replace("${KIPRJMOD}", str(source.parent)))
            board.with_suffix(".kicad_pro").write_text("{}")
        def run(*args):
            subprocess.run(["kicad-cli", *map(str, args)], check=True)
        run("pcb", "drc", "--exit-code-violations", "-o", work/"drc.rpt", board)
        plots = work/"plots"
        plots.mkdir()
        layers = "F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts"
        if lands:
            layers += ",F.Paste"
        run("pcb", "export", "gerbers", "-l", layers, "-o", plots, board)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", plots, board)
        check_cam(plots, outline, holes, lands)
        if records is not None:
            records.mkdir(parents=True, exist_ok=True)
            shutil.copy2(work/"drc.rpt", records/"fit-DRC.rpt")
            if lands:
                run("pcb", "export", "pos", "--smd-only", "--units", "mm", "--format", "csv",
                    "-o", records/"fit-SMT.csv", board)
        archive = work/f"{model}-fit-only.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as z:
            for item in sorted(plots.iterdir()):
                z.write(item, item.name)
        with ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("Damaged Gerber archive")
        dest.mkdir(parents=True, exist_ok=True)
        (dest/archive.name).write_bytes(archive.read_bytes())
        print(f"{model}: {k.ToMM(thickness):.1f} mm, {sum(holes.values())} NPTH, "
              f"{sum(lands.values())} SMT lands, verified -> {archive.name}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT/"build/evt/fit-boards")
    args = parser.parse_args()
    for model in BOARDS:
        export(model, args.output)
