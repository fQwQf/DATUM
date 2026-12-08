"""Check native CA routes against KiCad X2 Gerbers and Excellon drills. Pass the CAM folder."""
import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

import pcbnew as k

review = Path(__file__).resolve().parent
art = Path(sys.argv[1])
board = k.LoadBoard(str(next((review.parent / 'A14').glob('*.kicad_pcb'))))

def rows(name):
    with (review / name).open() as f:
        return list(csv.DictReader(f))

def gerber(suffix):
    apertures = {}
    lines = {}
    pads = defaultdict(list)
    net = tool = prev = None
    for line in next(art.glob('*.' + suffix)).read_text().splitlines():
        if line.startswith('%TO.N,'):
            net = line[6:-2]
        elif line == '%TD*%':
            net = None
        elif m := re.fullmatch(r'%ADD(\d+)([^*]+)\*%', line):
            apertures[m[1]] = m[2]
        elif m := re.fullmatch(r'D(\d+)\*', line):
            tool = m[1]
        elif m := re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*', line):
            p = (int(m[1]), -int(m[2]))
            if m[3] == '1':
                lines[net, tuple(sorted([prev, p]))] = apertures[tool]
            elif m[3] == '3':
                pads[p].append((net, apertures[tool]))
            prev = p
    return lines, pads

def holes(file):
    text = file.read_text()
    defs = dict(re.findall(r'^T(\d+)C([\d.]+)', text, re.M))
    hits = {}
    for line in text.splitlines():
        if m := re.fullmatch(r'T(\d+)', line):
            tool = m[1]
        elif m := re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)', line):
            hits[round(float(m[1])*1000), round(-float(m[2])*1000)] = float(defs[tool])
    return hits

copper = {name: gerber(sfx)[0] for name,sfx in [('F.Cu','gtl'),('In1.Cu','g1'),('In2.Cu','g2'),('In3.Cu','g3'),('In4.Cu','g4'),('In5.Cu','g5'),('In6.Cu','g6'),('In7.Cu','g7'),('In8.Cu','g8'),('B.Cu','gbl')]}
mask, paste = [gerber(s)[1] for s in ['gbs','gbp']]
spans = {('F.Cu','In1.Cu'):'front-in1', ('In1.Cu','In8.Cu'):'in1-in8', ('In8.Cu','B.Cu'):'in8-back',('F.Cu','B.Cu'):'3588',('In7.Cu','In8.Cu'):'in7-in8'}
drills = {s: holes(next(art.glob('*'+s+'.drl'))) for s in spans.values() if list(art.glob('*'+s+'.drl'))}
checked = []
signals = {r['net'] for r in rows('DDR-CA-checked.csv')}
def endpoints(r):
    return tuple(sorted(tuple(round(float(r[a+i])*1e6) for a in ['x','y']) for i in ['1','2']))
native = set()
for r in rows('DDR-CA-segments.csv'):
    key = r['net'], endpoints(r)
    w = float(r['width_mm'])
    assert copper[r['layer']][key] == f'C,{w:.6f}', (r,key)
    native.add((r['layer'],key))
    checked.append([r['net'],'trace',r['layer'],w,*[r[x] for x in ('x1','y1','x2','y2')]])
assert native == {(layer,key) for layer,paths in copper.items() for key in paths if key[0] in signals}
for r in rows('DDR-CA-vias.csv'):
    span = spans[r['start'],r['end']]
    q = tuple(float(r[x])*1000 for x in ('x_mm','y_mm'))
    # Excellon uses 1 um coordinates. At a half-step either rounding direction is valid.
    matches = [diam for pos,diam in drills[span].items() if max(abs(a-b) for a,b in zip(pos,q)) <= .500001]
    assert matches == [float(r['hole_mm'])], (span,q,matches)
    checked.append([r['net'],'drill',span,r['hole_mm'],r['x_mm'],r['y_mm'],'',''])
for r in rows('DDR-CA-checked.csv'):
    for ref,ball in [('U1',r['CPU_ball']),(r['DRAM'],r['DRAM_ball'])]:
        pad = board.FindFootprintByReference(ref).FindPadByNumber(ball)
        p = tuple(pad.GetPosition())
        size = pad.GetSize().x/1e6
        for label,flashes in [('mask',mask),('paste',paste)]:
            assert [a for _,a in flashes[p]] == [f'C,{size:.6f}']
            checked.append([r['net'],label,'B',size,*[v/1e6 for v in p],'',''])
for r in rows('DDR-CA-core-feed.csv'):
    assert copper['F.Cu']['/VDD_DDR_S0', endpoints(r)] == f"C,{float(r['width_mm']):.6f}"
for r in rows('DDR-CA-ground-stitches.csv') + rows('DDR-CA-22-added-ground.csv'):
    assert drills['3588'][tuple(round(1000*float(r[x])) for x in ('pcb_x_mm','pcb_y_mm'))] == .20
with (review/'DDR-CA-CAM.csv').open('w') as f:
    w = csv.writer(f)
    w.writerow(['net','operation','layer_or_span','width_or_hole_mm','x1_mm','y1_mm','x2_mm','y2_mm'])
    w.writerows(checked)
print(len(checked),'signal CAM checks passed')
