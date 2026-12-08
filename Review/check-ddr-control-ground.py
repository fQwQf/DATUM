import re
from pathlib import Path
import math,csv,itertools,pcbnew as k
from shapely.geometry import LineString
b=k.LoadBoard(str(next((Path(__file__).resolve().parents[1]/'A14').glob('*.kicad_pcb'))));tracks=[t for t in b.GetTracks() if not isinstance(t,k.PCB_VIA)];ground={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND' and not z.GetIsRuleArea()}
xy=lambda v:(v.x/1e6,v.y/1e6)
def line(t):return LineString([xy(t.GetStart()),xy(t.GetEnd())])
g={k.F_Cu:[k.In1_Cu],k.In5_Cu:[k.In4_Cu,k.In6_Cu],k.B_Cu:[k.In8_Cu]}
out=[]
for n in ['/U2_ZQ','/U3_ZQ','/HOST_ZQ_A','/HOST_ZQ_B','/HOST_ZQ_C','/HOST_ZQ_D','/DDR_RESET_N']:
 ts=[t for t in tracks if t.GetNetname()==n];lay=ts[0].GetLayer();other=[t for t in tracks if t.GetLayer()==lay and re.fullmatch(r'/(?:HOST_)?SSD_PE[TR][pn][0-3]|/CLK_(?:SOC[01]|SSD)_[PN]',t.GetNetname())]
 gap=min((line(t).distance(line(q))-(t.GetWidth()+q.GetWidth())/2e6 for t in ts for q in other),default=math.inf)
 for l in g[lay]:
  missing=0.;total=0
  for t in ts:
   p,q=t.GetStart(),t.GetEnd();L=k.ToMM(t.GetLength());cnt=max(1,math.ceil(L/.025));total+=L
   for j in range(cnt):
    s=(j+.5)/cnt;pt=k.VECTOR2I(round(p.x+(q.x-p.x)*s),round(p.y+(q.y-p.y)*s))
    if not ground[l].Contains(pt,-1,0,True):missing+=L/cnt
  out.append([n,b.GetLayerName(lay),b.GetLayerName(l),round(total,5),round(missing,5),round(gap,4)])
with (Path(__file__).resolve().parent/'DDR-control-reference.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['net','routing_layer','ground_layer','sum_track_mm','no_projected_ground_mm','closest_coplanar_PCIe_clock_or_data_edge_mm']);w.writerows(out)
print(out)
