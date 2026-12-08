"""Check consistency of the archived revision 27 mechanical and electrical results."""
import csv
import json
import re
from pathlib import Path

review = Path(__file__).resolve().parent
root = review.parent

def rows(table):
    with (review / f"P15-27-{table}.csv").open() as source:
        return list(csv.DictReader(source))

angles = rows("hinge-sweep")
assert [int(row["angle_deg"]) for row in angles] == list(range(181))
assert sum(int(row["cross_body_pairs"]) for row in angles) == 175027
assert all(int(row["intersecting_pairs"]) == 0 for row in angles)

for name, count, field in (
    ("service", 592, "positive_overlap_mm3"),
    ("hinge-service", 567, "total_overlap_mm3"),
    ("slider-closure", 58, "overlap_mm3"),
):
    data = rows(name)
    assert len(data) == count and all(float(row[field]) < 1e-5 for row in data), name
assert min(float(row["gap_mm_capped_at_12"]) for row in rows("slider-closure")) == 0.26
stops = rows("mechanical-stops")
assert len(stops) == 15 and min(float(row["overlap_mm3"]) for row in stops) > 1
fit = rows("panel-clearance")
assert all(float(row["overlap_mm3"]) == 0 for row in fit if row["scenario"] == "27 seated")
assert any(float(row["overlap_mm3"]) > 5000 for row in fit if row["obstacle"] == "lid")
driver = rows("driver")
assert len(driver) == 148 and all(
    (float(row["driver_interference_mm3"]) == 0) == (float(row["opening_deg"]) >= 85)
    for row in driver
)
parts = rows("assembly-STEP")
assert len(parts) == 70 and sum(int(row["solid_count"]) for row in parts) == 349
assert "Invalid 0" in (review / "P15-27-STEP-readback.txt").read_text()
drc = json.loads((review / "P15-27-DRC.json").read_text())
assert not drc["violations"] and not drc["unconnected_items"]
assert [item["type"] for item in drc["schematic_parity"]] == ["missing_footprint"]
assert "U1" in drc["schematic_parity"][0]["description"]
erc = json.loads((review / "P15-27-ERC.json").read_text())
assert all(not sheet["violations"] for sheet in erc["sheets"])
assert sum(int(row["gerber_segments"]) for row in rows("CAM-paths")) == 70
assert len(rows("HPD-copper")) == 5
with (root / "P15/CD8180-Display-27/DP2-pin-map.csv").open() as source:
    pin = next(row for row in csv.DictReader(source) if row["J1_pin"] == "27")
    assert pin["CD8180_ball"] == "J17" and "schematic only" in pin["P27_signal_path"]
for path in re.findall(r'\]\(([^)]+)\)', (root / "重大设计决定.md").read_text()):
    assert (root / path).is_file(), path
print("175027 hinge comparisons; 592 + 567 service positions; 58 slider positions; "
      "349 valid solids; 5 HPD networks; 70 display copper segments; U1 footprint pending.")
