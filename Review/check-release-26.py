"""Validate the archived P15 design evidence. Run check-p15-display-cam.py to regenerate CAM."""
from pathlib import Path
import csv,json,re
review=Path(__file__).resolve().parent
def records(name):
    with (review/f'P15-26-{name}.csv').open() as source:
        return list(csv.DictReader(source))
sweep=records('hinge-sweep')
assert [int(row['angle_deg']) for row in sweep]==list(range(181))
assert sum(int(row['cross_body_pairs']) for row in sweep)==126338
assert not any(int(row['intersecting_pairs']) for row in sweep)
for name,count,col in [('service',567,'total_overlap_mm3'),('interface-service',5090,'intersection_mm3')]:
    rows=records(name)
    assert len(rows)==count and all(float(row[col])<1e-5 for row in rows),name
retention=records('retention')
assert len(retention)==14 and min(float(row['mechanical_stop_overlap_mm3']) for row in retention)>1.
fit=records('fan-slack')
assert len(fit)==19 and min(float(row['min_centre_R_mm']) for row in fit)>6.12
for shot in ['overall.png','service.png','retention-comparison.jpg','route-comparison.png','display-copper.png']:
    assert (review/('P15-26-'+shot)).stat().st_size>25000
parts=records('assembly-STEP')
assert len(parts)==64 and sum(int(item['solid_count']) for item in parts)==299
assert 'Invalid 0' in (review/'P15-26-STEP-readback.txt').read_text()
drc=json.loads((review/'P15-26-DRC.json').read_text())
assert not drc['violations'] and not drc['unconnected_items']
assert [item['type'] for item in drc['schematic_parity']]==['missing_footprint']
assert 'U1' in drc['schematic_parity'][0]['description']
assert all(not sh['violations'] for sh in json.loads((review/'P15-26-ERC.json').read_text())['sheets'])
assert sum(int(item['gerber_segments']) for item in records('CAM-paths'))==70
root=review.parent
for path in re.findall(r'\]\(([^)]+)\)',(root/'重大设计决定.md').read_text()):
    assert (root/path).is_file(), path
print('P15 hinge, service, retention, driver and board artifacts reviewed. 64 STEP groups, 299 valid solids. One U1 parity warning remains open.')
