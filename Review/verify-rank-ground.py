"""Check the four A14 rank return stitches in native GND polygons and exported drill files."""
from pathlib import Path
import csv, math, re, sys
import pcbnew as k
r=Path(__file__).resolve().parent
b=k.LoadBoard(str(next((r.parent/'A14').glob('*.kicad_pcb'))))
cam=Path(sys.argv[1]) if len(sys.argv)>1 else r/'A14-24-CAM-review'
def write(name,header,rows):
    with (r/name).open('w') as f:
        w=csv.writer(f);w.writerow(header);w.writerows(rows)
def drill_map(path):
    s=path.read_text();tools=dict(re.findall(r'^T(\d+)C([.\d]+)',s,re.M));diam=None;out={}
    for line in s.splitlines():
        if m:=re.fullmatch(r'T(\d+)',line):diam=float(tools[m[1]])
        elif m:=re.fullmatch(r'X(-?[.\d]+)Y(-?[.\d]+)',line):out[round(float(m[1])*1000),round(-float(m[2])*1000)]=diam
    return out
new={tuple(round(float(row[k])*1e6) for k in ['x_mm','y_mm']):row['span'] for row in csv.DictReader((r/'DDR-rank-added-ground.csv').open())}
planes={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='/GND'}
assert set(planes)=={k.In1_Cu,k.In4_Cu,k.In6_Cu,k.In8_Cu}
drills={s:drill_map(f) for s,f in [('L1-L10',next(cam.glob('*3588.drl'))),('L2-L9',next(cam.glob('*in1-in8.drl')))]}
vias=[v for v in b.GetTracks() if isinstance(v,k.PCB_VIA)]
good={};found=set()
for v in vias:
    if v.GetNetname()!='/GND':continue
    q=v.GetPosition();xy=tuple(q);all_planes=all(v.IsOnLayer(l) and pg.Contains(q,-1,0,True) for l,pg in planes.items())
    if xy in new:
        assert all_planes and v.GetDrillValue()==200000 and v.GetFrontWidth()==400000
        span='L1-L10' if v.TopLayer()==k.F_Cu and v.BottomLayer()==k.B_Cu else 'L2-L9'
        assert span==new[xy] and drills[span][tuple(round(i/1000) for i in xy)]==.2;found.add(xy)
    if all_planes:good[xy]=v
assert found==set(new)
rows=[]
for v in vias:
    if v.GetNetname() not in {'/DDR_D_CS0','/DDR_D_CS1'}:continue
    q=tuple(v.GetPosition());old=min((p for p in good if p not in new),key=lambda p:math.dist(q,p));near=min(good,key=lambda p:math.dist(q,p))
    rows.append([v.GetNetname(),*[x/1e6 for x in q],round(math.dist(q,old)/1e6,5),round(math.dist(q,near)/1e6,5),*[x/1e6 for x in near],int(near in new)])
write('DDR-rank-ground-returns.csv',['net','via_x_mm','via_y_mm','distance_to_original_four_plane_GND_mm','distance_to_final_four_plane_GND_mm','new_nearest_x_mm','new_nearest_y_mm','uses_added_stitch'],sorted(rows))
print(len(found),'ground drills;',len(rows),'signal transitions; worst before/after',max(x[3] for x in rows),max(x[4] for x in rows))
