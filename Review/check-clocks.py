from pathlib import Path
from collections import Counter,defaultdict,deque
from xml.etree import ElementTree as ET
import pcbnew as k,csv,re,math,hashlib,json,itertools
base=Path(__file__).resolve().parents[1];dest=base/'Review';cp=base/'TDR-Coupon';pb=base/'A14/DATUM-A14-RK3588.kicad_pcb'
b=k.LoadBoard(str(pb));u=b.FindFootprintByReference('U5')
def point(p):return round(p.x/100),round(p.y/100) # compare on a 0.1 micrometre grid, finer than CAD export
def layers(b,t):return tuple(l for l in [k.F_Cu,*[getattr(k,f'In{i}_Cu') for i in range(1,9)],k.B_Cu] if t.IsOnLayer(l))
def hop(g,a,e):g[a].add(e);g[e].add(a)
def path_connected(g,s,d):
 todo=[s];seen=set()
 while todo:
  cur=todo.pop()
  if cur==d:return True
  if cur in seen:continue
  seen.add(cur);todo+=list(g[cur]-seen)
 return False
rows=[]
for tag,r,targets in [('SOC0','U1',[('13','E33'),('14','E34')]),('SOC1','U1',[('18','A28'),('19','B28')]),('SSD','J1',[('22','55'),('23','53')])]:
 out=[]
 for i,j in targets:
  p=u.FindPadByNumber(i);e=b.FindFootprintByReference(r).FindPadByNumber(j);name=p.GetNetname()
  assert e.GetNetname()==name
  graph=defaultdict(set);ell=0;via_count=0;bylayer=defaultdict(float)
  for t in b.GetTracks():
   if t.GetNetname()!=name:continue
   if isinstance(t,k.PCB_VIA):
    ls=layers(b,t);xy=point(t.GetPosition());via_count+=1
    for l in ls[1:]:hop(graph,(xy,ls[0]),(xy,l))
   else:
    l=t.GetLayer();hop(graph,(point(t.GetStart()),l),(point(t.GetEnd()),l))
    el=k.ToMM(t.GetLength());ell+=el;bylayer[b.GetLayerName(l)]+=el
  assert path_connected(graph,(point(p.GetPosition()),k.B_Cu),(point(e.GetPosition()),k.B_Cu)),name
  out.append(ell);rows.append([name,'U5.'+i,r+'.'+j,round(ell,5),via_count,'; '.join(f'{l}={v:.4f}' for l,v in sorted(bylayer.items()))])
 assert abs(out[0]-out[1])<.0005,(tag,out)
with (dest/'clock-paths.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['net','source','target','copper_centreline_mm','via_count','length_by_layer_mm']);w.writerows(rows)
