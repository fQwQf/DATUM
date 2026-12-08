"""Run with the Python interpreter containing the KiCad 9 pcbnew module."""
import csv
import math
from pathlib import Path
from xml.etree import ElementTree as ET

import pcbnew

review = Path(__file__).resolve().parent
project = review.parent / "A14"
board = pcbnew.LoadBoard(str(project / "DATUM-A14-RK3588.kicad_pcb"))
parts = {fp.GetReference(): fp for fp in board.GetFootprints()}
outline = pcbnew.SHAPE_POLY_SET()
assert board.GetBoardPolygonOutlines(outline) and outline.OutlineCount() == 1
assert board.GetCopperLayerCount() == 10
assert pcbnew.ToMM(board.GetDesignSettings().GetBoardThickness()) == 0.9

def mm_point(pad):
    point = pad.GetPosition()
    return 76 + pcbnew.ToMM(point.x), 190 - pcbnew.ToMM(point.y)

for ref, filename, x, y, count in [
    ("U1", "RK3588-balls.csv", "chassis_x_mm", "chassis_y_mm", 1088),
    ("U2", "LPDDR5-315-balls.csv", "U2_chassis_x", "U2_chassis_y", 315),
    ("U3", "LPDDR5-315-balls.csv", "U3_chassis_x", "U3_chassis_y", 315),
]:
    with (project / filename).open() as handle:
        rows = list(csv.DictReader(handle))
    fp = parts[ref]
    assert len(rows) == len(list(fp.Pads())) == count and fp.GetLayer() == pcbnew.B_Cu
    errors = [math.dist(mm_point(fp.FindPadByNumber(row["ball"])), (float(row[x]), float(row[y]))) for row in rows]
    assert max(errors) < .001
    print(f"{ref}: {count} ball positions, max coordinate error {max(errors):.6f} mm")

root = ET.parse(review / "A14-netlist.xml")
nets = {n.get("name"): {(v.get("ref"), v.get("pin")) for v in n.findall("node")} for n in root.findall("./nets/net")}
for name, endpoints in nets.items():
    for ref, pin in endpoints:
        pads = [p for p in parts[ref].Pads() if p.GetNumber() == pin]
        assert pads and all(p.GetNetname() == name for p in pads), (name, ref, pin)

by_pin = {(r, p): name for name, ends in nets.items() for r, p in ends}
with (project / "DDR-signal-paths.csv").open() as handle:
    rows = list(csv.DictReader(handle))
for row in rows:
    assert by_pin["U1", row["RK3588_ball"]] == by_pin[row["DRAM_ref"], row["DRAM_ball"]]
assert len(rows) == 148
print("148 point-to-point DDR signal paths match the exported schematic and PCB.")

lengths = {}
for track in board.GetTracks():
    n = track.GetNetname()
    if n.startswith("/SSD_PET"):
        lengths[n] = lengths.get(n, 0) + pcbnew.ToMM(track.GetLength())
for lane in range(4):
    n, p = (lengths["/SSD_PET" + sign + str(lane)] for sign in "np")
    assert n > 0 and abs(n - p) < .001
    print(f"J1 to coupling capacitor, lane {lane}: {n:.4f} / {p:.4f} mm")

named = {k: v for k, v in nets.items() if not k.startswith("unconnected-")}
print(f"{len(named)} named nets, {sum(map(len, named.values()))} logical endpoints.")
print(f"{len(parts)} footprints, {len(list(board.GetTracks()))} track segments.")
print(f"Whole-board unconnected count: {board.GetConnectivity().GetUnconnectedCount(False)}")
