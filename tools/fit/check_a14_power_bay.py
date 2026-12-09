"""Test a short-board outline option against all three battery and service envelopes."""
import argparse
import csv
import re
from uuid import NAMESPACE_URL, uuid5
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import pcbnew
import numpy as np
from board_mounts import with_mount_holes
from check_internals import ROOT, render, TOL_MM3
from check_zoned import clear

ENTRY = ROOT / "A14/cad/internal-assembly.scad"
LEAD = ENTRY.with_name("A14-lemur-fit.scad")
RETAIL = ENTRY.with_name("A14-stock-retail.scad")


def export_placement(board_solid, dest):
    """Build a mechanical board outline from the tested solid, retaining footprints and NPTH."""
    source = ROOT / "A14/pcb/A14-zoned-placement.kicad_pcb"
    if dest.resolve().is_relative_to((ROOT / "A14/pcb").resolve()):
        raise ValueError("Write the generated trial board outside the source PCB directory")
    # Outer polygon only. The four existing NPTH footprints form the holes.
    rings = board_solid.project().to_polygons()
    def area(ring):
        x, y = ring.T
        return abs(np.dot(x, np.roll(y, 1)) - np.dot(y, np.roll(x, 1)))
    outer = max(rings, key=area)
    points = [f"{x - 30:.6f} {202 - y:.6f}" for x, y in outer]
    edges = []
    for start, end in zip(points, points[1:] + points[:1]):
        uid = uuid5(NAMESPACE_URL, f"Para/A14/bay/{start}/{end}")
        edges.append(f'  (gr_line (start {start}) (end {end}) (stroke (width 0.15) '
                     f'(type solid)) (layer "Edge.Cuts") (tstamp {uid}))')
    # The source placement template uses four single-line edges. Preserve its
    # original footprint data and reject changes to the template format.
    source_lines = source.read_text().splitlines()
    indices = [i for i, line in enumerate(source_lines)
               if line.lstrip().startswith("(gr_line ") and '(layer "Edge.Cuts")' in line]
    if len(indices) != 4:
        raise ValueError("Check the source placement outline before exporting")
    text = "\n".join(line for i, line in enumerate(source_lines) if i not in indices)
    text = re.sub(r'\(title "[^"]*"\)', '(title "A14 short board | unpowered mechanical fit")',
                  text, count=1)
    text = re.sub(r'\(rev "[^"]*"\)', '(rev "Outline trial")', text, count=1)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text.rstrip()[:-1] + "\n" + "\n".join(edges) + "\n)\n")
    saved = pcbnew.LoadBoard(str(dest))
    profile = pcbnew.SHAPE_POLY_SET()
    if not saved.GetBoardPolygonOutlines(profile) or profile.OutlineCount() != 1:
        raise ValueError("Exported board outline is open or split")
    def xy(p):
        return (30 + pcbnew.ToMM(p.x), 202 - pcbnew.ToMM(p.y))
    contour = np.array([xy(p) for p in profile.Outline(0).CPoints()])
    actual = with_mount_holes(saved, mf.CrossSection([contour], mf.FillRule.EvenOdd), xy)
    expected = board_solid.project()
    if (actual-expected).area() + (expected-actual).area() > .02:
        raise ValueError("Reopened PCB and mechanical projection differ")


def check(work, output, placement=None):
    def solid(source):
        probe = work / "probe.scad"
        probe.write_text(f"use <{ENTRY}>\nuse <{LEAD}>\nuse <{RETAIL}>\n$fn=36;\n{source}\n")
        return render(work, probe)

    def part(name, pack="lemur"):
        return solid(f'service_part("{pack}","{name}");')

    board = solid("power_bay_board();")
    original = solid('retail_part(true,"board");')
    added = board - original
    payload = solid("power_bay_components();")
    if len(board.decompose()) != 1 or (original - board).volume() > TOL_MM3:
        raise ValueError("Trial profile must retain all original mounting holes and board area")
    nose = added + payload
    for label in ("upper", "lower", "keys", "backer", "speakers", "speaker_screws",
                  "speaker_wires", "board_screws", "interface", "cover"):
        clear(nose, part(label), label)
    clear(nose, part("electronics") - original, "existing electronics")
    # After removing the lower cover and fasteners, the added material must
    # clear the other modules over a continuous downward stroke.
    down = mf.Manifold.cube((.001, .001, 12)).translate((-.0005, -.0005, -12))
    swept = nose.minkowski_sum(down)
    for label in ("upper", "speakers", "speaker_wires", "interface"):
        clear(swept, part(label), "extraction/" + label)
    clear(swept, solid('retail_part(true,"harness");'), "legacy cable reservation")
    clear(swept, solid('hull() for(t=[0,5]) lemur_lead(battery_origin("lemur").y+battery_size("lemur").y,t);'),
          "Lemur harness withdrawal")
    keys = part("keys")
    overlap = payload.project() ^ keys.project()
    if overlap.area() < 400:
        raise ValueError("Keyboard test lost its overlap with the component zone")
    key_gap = keys.bounding_box()[2] - payload.bounding_box()[5]
    if key_gap - .10 - .08 < .50:
        raise ValueError("Insufficient keyboard clearance")
    gauge = solid("power_bay_gauge();")
    if len(gauge.decompose()) != 1:
        raise ValueError("Printed gauge must be a single solid")
    for y in (142, 197):
        # Check the full diameter of both existing registration holes.
        drill = mf.Manifold.cylinder(5, 1.09, 1.09, 48).translate((273, y, 1))
        clear(gauge, drill, "gauge registration hole")
    area = added.volume() / .8
    output.parent.mkdir(parents=True, exist_ok=True)
    rows = []
    for model in ("lemur", "thinkbook", "asus"):
        gauge = part("gauge", model)
        x, y, z, xx, yy, zz = gauge.bounding_box()
        tolerance = mf.Manifold.cube((xx-x+.2, yy-y+.2, zz-z)).translate((x-.1, y-.1, z))
        clear(swept, tolerance, model + " screened battery")
        clear(swept, part("finger", model), model + " lifting access")
        gap = added.bounding_box()[1] - (yy+.1)
        if gap < 1:
            raise ValueError(model + " insufficient battery clearance")
        rows.append([model, f"{area:.2f}", f"{gap:.3f}", f"{key_gap:.3f}",
                     f"{(swept ^ tolerance).volume():.4f}"])
    with output.open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["pack", "added_outline_mm2", "battery_to_nose_y_mm",
                         "keyboard_to_payload_z_mm", "battery_vs_12mm_extraction_mm3"])
        writer.writerows(rows)
    if placement is not None:
        export_placement(board, placement)
    print(*rows, sep="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--placement", type=Path, help="optional generated KiCad outline trial")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        check(Path(tmp), args.output, args.placement)
