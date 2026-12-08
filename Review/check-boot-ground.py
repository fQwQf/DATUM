import re
from pathlib import Path
import math,csv,pcbnew as k
from shapely.geometry import LineString
p=Path(__file__).resolve().parents[1];b=k.LoadBoard(str(next((p/'A14').glob('*.kicad_pcb'))));t0=[x for x in b.GetTracks() if not isinstance(x,k.PCB_VIA)]
zones={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND' and not z.GetIsRuleArea()}
ref={k.F_Cu:k.In1_Cu,k.B_Cu:k.In8_Cu,k.In3_Cu:k.In4_Cu,k.In2_Cu:k.In1_Cu}
xy=lambda v:(v.x/1e6,v.y/1e6)
ln=lambda t:LineString([xy(t.GetStart()),xy(t.GetEnd())])
rows=[]
for n in sorted({t.GetNetname() for t in t0 if t.GetNetname().startswith('/BOOT_')}):
 vias=[x.GetPosition() for x in b.GetTracks() if isinstance(x,k.PCB_VIA) and x.GetNetname()==n]
 for l in {t.GetLayer() for t in t0 if t.GetNetname()==n}:
  ts=[t for t in t0 if t.GetNetname()==n and t.GetLayer()==l];ground=zones[ref[l]];tot=miss=far=0
  for t in ts:
   p1,p2=t.GetStart(),t.GetEnd();L=k.ToMM(t.GetLength());num=max(1,math.ceil(L/.025));tot+=L
   for j in range(num):
    v=(j+.5)/num;pt=k.VECTOR2I(round(p1.x+(p2.x-p1.x)*v),round(p1.y+(p2.y-p1.y)*v))
    if not ground.Contains(pt,-1,0,True):
     miss+=L/num
     if all(math.dist(xy(pt),xy(q))>.85 for q in vias):far+=L/num
  others=[t for t in t0 if t.GetLayer()==l and re.fullmatch(r'/(?:HOST_)?SSD_PE[TR][pn][0-3]|/CLK_(?:SOC[01]|SSD)_[PN]',t.GetNetname())]
  gap=min((ln(t).distance(ln(o))-(t.GetWidth()+o.GetWidth())/2e6 for t in ts for o in others),default=None)
  rows.append([n,b.GetLayerName(l),b.GetLayerName(ref[l]),round(tot,4),round(miss,4),round(far,4),round(gap,4) if gap is not None else ''])
with (p/'Review/boot-reference-ground.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['net','layer','reference_ground','all_trace_mm','missing_under_centreline_mm','missing_over_0p85mm_from_own_vias_mm','minimum_coplanar_PCIe_data_clock_copper_edge_mm']);w.writerows(rows)
for r in rows:print(r)
