"""85 C DC estimate from the RK806 output choke land to the RK3588 core/MIF balls."""
from pathlib import Path
import csv, math, re
import numpy as np
import pcbnew as k
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
from shapely.geometry import Polygon
from shapely.ops import unary_union
from shapely import contains_xy
r=Path(__file__).resolve().parent
p=next((r.parent/'A14').glob('*.kicad_pcb'));b=k.LoadBoard(str(p));n='/VDD_DDR_S0'
point=lambda v:(v.x,v.y)
z=next(z for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()==n)
l=z.GetLayer();pl=z.GetFilledPolysList(l)
def ring(r):return [point(r.CPoint(i)) for i in range(r.PointCount())]
metal=unary_union([Polygon(ring(pl.COutline(i)),[ring(pl.CHole(i,j)) for j in range(pl.HoleCount(i))]).buffer(0) for i in range(pl.OutlineCount())])
ts=[t for t in b.GetTracks() if t.GetNetname()==n];vias=[t for t in ts if isinstance(t,k.PCB_VIA)];tr=[t for t in ts if not isinstance(t,k.PCB_VIA)]
pads=[(fp.GetReference(),pd.GetNumber(),point(pd.GetPosition()),fp.GetLayer()) for fp in b.GetFootprints() for pd in fp.Pads() if pd.GetNetname()==n]
stack=p.read_text().split('(stackup')[1].split('(copper_finish')[0];ctr={};thick={};h0=0
for key,txt in re.findall(r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)',stack):
 th=float(txt)
 if '.Cu' in key:ctr[b.GetLayerID(key)]=h0+th/2;thick[b.GetLayerID(key)]=th
 h0+=th
rho=1.724e-5*(1+.00393*(85-20)) # ohm mm
def run(h,case_foil=0.020):
 x0,y0,x1,y1=metal.bounds;step=h*1e6;xx=np.arange(x0-step,x1+step,step);yy=np.arange(y0-step,y1+step,step)
 mask=contains_xy(metal,xx[None,:],yy[:,None]);grid=np.full(mask.shape,-1,dtype=int);count=mask.sum();grid[mask]=np.arange(count);ia=[];ib=[];gs=[];idx={}
 def edges(a,b,g):
  a=np.atleast_1d(a);b=np.atleast_1d(b);ia.append(a);ib.append(b);gs.append(np.full(len(a),g))
 def node(x):
  if x not in idx:idx[x]=int(count)+len(idx)
  return idx[x]
 for left,right in [(grid[:-1,:],grid[1:,:]),(grid[:,:-1],grid[:,1:])]:
  ok=(left>=0)&(right>=0);edges(left[ok],right[ok],thick[l]/rho)
 for v in vias:
  pos=point(v.GetPosition())
  layers={l}
  for t in tr:
   if k.SEG(t.GetStart(),t.GetEnd()).Distance(v.GetPosition())<=4:layers.add(t.GetLayer())
  layers.update(lay for _,_,q,lay in pads if q==pos);layers=sorted(layers,key=ctr.get)
  rad=v.GetDrillValue()/2e6;area=math.pi*((rad+case_foil)**2-rad**2)
  for a,c in zip(layers,layers[1:]):edges(node((pos,a)),node((pos,c)),area/(rho*abs(ctr[a]-ctr[c])))
  y,x=np.searchsorted(yy,pos[1]),np.searchsorted(xx,pos[0]);sites=[]
  for i in range(max(0,y-5),min(len(yy),y+5)):
   for j in range(max(0,x-5),min(len(xx),x+5)):
    if grid[i,j]>=0 and math.hypot(xx[j]-pos[0],yy[i]-pos[1])<=v.GetFrontWidth()/2:sites.append(grid[i,j])
  if sites:edges(sites,np.full(len(sites),node((pos,l))),1e5)
 for layer in set(t.GetLayer() for t in tr):
  tracks=[t for t in tr if t.GetLayer()==layer]
  points={point(v.GetPosition()) for v in vias}|{point(v) for t in tracks for v in (t.GetStart(),t.GetEnd())}|{q for _,_,q,lay in pads if lay==layer}
  for t in tracks:
   seg=k.SEG(t.GetStart(),t.GetEnd());a=point(t.GetStart());on=sorted([q for q in points if seg.Distance(k.VECTOR2I(*q))<=4],key=lambda q:math.dist(a,q))
   for a,c in zip(on,on[1:]):
    edges(node((a,layer)),node((c,layer)),thick[layer]*(t.GetWidth()/1e6)/(rho*math.dist(a,c)/1e6))
 # Treat the span of each SMD copper land as equipotential. This joins the
 # two capped vias on C202 and the probe land to their actual PCB traces.
 for ref,pin,q,layer in pads:
  pd=b.FindFootprintByReference(ref).FindPadByNumber(pin)
  center=node((q,layer))
  for pt,lay in list(idx):
   if lay==layer and pt!=q and pd.HitTest(k.VECTOR2I(*pt)):
    edges(center,idx[(pt,lay)],1e5)
 a=np.concatenate(ia);c=np.concatenate(ib);g=np.concatenate(gs);npts=int(count)+len(idx);G=coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,c,a,c],np.r_[a,c,c,a])),shape=(npts,npts)).tocsr()
 from scipy.sparse.csgraph import connected_components
 _,components=connected_components(G,directed=False);src=next(idx[q,lay] for ref,_,q,lay in pads if ref=='L200');used=components==components[src];used[src]=False
 loads={ball:idx[q,lay] for ref,ball,q,lay in pads if ref=='U1'};assert len(loads)==12 and all(used[j] for j in loads.values())
 solve=splu(G[used,:][:,used].tocsc());ret=[]
 for code,balls in [('both',sorted(loads)),('CH0',[a for a in loads if not a.startswith('L')]),('CH1',[a for a in loads if a.startswith('L')])]:
  vec=np.zeros(npts)
  for ball in balls:vec[loads[ball]]+=1/len(balls)
  vol=np.zeros(npts);vol[used]=solve.solve(vec[used]);sink=max(balls,key=lambda j:vol[loads[j]])
  assert abs((G@vol)[src]+1)<.00001
  ret.append([h,case_foil,code,len(balls),sink,round(1000*vol[loads[sink]],4),round(1000*vol@vec,4),int(used.sum())])
 return ret

with (r/'A14-29-DC.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['source','feed','grid_mm','assumed_barrel_plating_mm','1A_load_distribution','ball_count','worst_ball','worst_drop_mV','mean_drop_mV','solved_nodes'])
 for feed in ['dual','bottom-only']:
  if feed=='bottom-only':
   tr=[t for t in tr if not (t.GetLayer()==l and any(abs(q.x/1e6-x)<.00001 and abs(q.y/1e6-y)<.00001 for q in (t.GetStart(),t.GetEnd()) for x,y in [(103.29,55.825),(105.95,55.825),(108.7,53.075),(108.7,51.23),(107.23,49.20),(107.77,49.20),(107.77,49.76)]))]
   vias=[v for v in vias if not any(point(v.GetPosition())==tuple(round(g*1e6) for g in q) for q in [(103.29,55.825),(103.77,55.825),(107.23,49.2),(107.77,49.2)])]
  for h in [.060,.045]:
   for row in run(h):w.writerow(['L200.2',feed,*row])
