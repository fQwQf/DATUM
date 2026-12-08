"""Check the review records accompanying the A14 revision 28 reference board."""
from pathlib import Path
import csv
import json
import re

review = Path(__file__).resolve().parent
root = review.parent

def read(filename):
    with (review / filename).open() as handle:
        return list(csv.DictReader(handle))

drc = json.loads((review / 'A14-28-DRC.json').read_text())
assert not drc['violations'] and not drc['schematic_parity']
assert len(drc['unconnected_items']) == 95
assert sum(int(x['KiCad_missing_connections']) for x in read('remaining-connections.csv')) == 95
assert 'Errors 13  Warnings 1' in (review / 'A14-ERC.txt').read_text()
data = read('A14-28-data-checked.csv')
assert len(data) == 9 and sum(int(x['segments']) for x in data) == 67
assert sum(int(x['vias']) for x in data) == 21
assert len(read('A14-28-data-CAM.csv')) == 124
faults = read('A14-28-faults.csv')
assert {x['net'] for x in faults} == {x['net'] for x in data}
assert all(x['baseline_opens'] == '95' and x['fault_opens'] == '96' and x['extra_target_markers'] == '1' for x in faults)
assert all(float(row['missing_beyond_own_vias_0p85mm']) == 0 for row in read('A14-28-data-ground.csv'))
assert not read('A14-28-prior-reference-loss.csv')
assert '144 valid solids' in (review / 'A14-28-PCBA-readback.txt').read_text()
assert len(read('A14-28-PMIC-land-check.csv')) == 69
assert (review / 'A14-28-DDR-layout.png').stat().st_size > 50000
for path in re.findall(r'\]\(([^)]+)\)', (root / '重大设计决定.md').read_text()):
    assert (root / path).is_file(), path
print('Revision 28 data, power, mechanical and document checks passed.')
