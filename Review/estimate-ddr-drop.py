"""Board distribution sensitivity at 1 A total load per net, swept separately.
Run under KiCad 9's Python with numpy/scipy/Pillow. The probe via is a hypothetical
ideal feed. Loss in the BGA necks, barrels, regulator, package and ground is excluded.
"""
from pathlib import Path
from collections import Counter,defaultdict
import math,csv,os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import pcbnew as k
import numpy as np
from shapely import contains_xy
from shapely.geometry import Polygon
from shapely.ops import unary_union
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
root=Path(__file__).resolve().parent
b=k.LoadBoard(str(next((root.parent/'A14').glob('*.kicad_pcb'))))
def read(name):return list(csv.DictReader((root/name).open()))
def native(row):return tuple(round(float(row[v])*1e6) for v in ['x_mm','y_mm'])
def point(v):return v.x,v.y
feeds=read('DDR-feed-vias.csv')+read('DDR-passive-feeds.csv')
balls=read('DDR-ball-feeds.csv')
rails=['/DDR_VDD1','/DDR_VDD2L','/DDR_VDDQ','/DDR_VDD2H']
rho=1.724e-8*(1+.00393*65)
def solve(net,h):
 locations={r['feed']:native(r) for r in feeds if r['net']==net}
 source=next(p for key,p in locations.items() if key.startswith('TP'))
 loads=Counter(locations[r['feed']] for r in balls if r['net']==net and r['part'].startswith('U'))
 zone=next((z for z in b.Zones() if z.GetNetname()==net and not z.GetIsRuleArea()),None)
 aa=[];cc=[];gg=[];num=0
 def edges(a,c,g):aa.append(np.atleast_1d(a));cc.append(np.atleast_1d(c));gg.append(np.broadcast_to(g,np.atleast_1d(a).shape))
 contacts=dict.fromkeys(locations.values())
 if zone:
  layer=zone.GetLayer();poly=zone.GetFilledPolysList(layer);bb=poly.BBox()
  x0,y0=bb.GetX()-1e6,bb.GetY()-1e6;step=h*1e6
  size=(math.ceil((bb.GetWidth()+2e6)/step),math.ceil((bb.GetHeight()+2e6)/step))
  def grid(p):return (round((p[0]-x0)/step),round((p[1]-y0)/step))
  def ring(v):return [point(v.CPoint(i)) for i in range(v.PointCount())]
  shapes=[Polygon(ring(poly.COutline(i)),[ring(poly.CHole(i,j)) for j in range(poly.HoleCount(i))]).buffer(0) for i in range(poly.OutlineCount())]
  metal=unary_union(shapes)
  xs=x0+np.arange(size[0])*step;ys=y0+np.arange(size[1])*step
  mask=contains_xy(metal,xs[None,:],ys[:,None]);ids=np.full(mask.shape,-1);num=int(mask.sum());ids[mask]=np.arange(num)
  sheet=(25e-6 if layer==k.F_Cu else 12e-6)/rho
  for a,c in [(ids[:,:-1],ids[:,1:]),(ids[:-1,:],ids[1:,:])]:
   ok=(a>=0)&(c>=0);edges(a[ok],c[ok],sheet)
  for p in contacts:
   if not poly.Contains(k.VECTOR2I(*p),-1,0,True):continue
   x,y=grid(p);sites=[]
   for i in range(y-3,y+4):
    for j in range(x-3,x+4):
     if 0<=i<size[1] and 0<=j<size[0] and ids[i,j]>=0 and math.hypot(x0+j*step-p[0],y0+i*step-p[1])<=.20e6:sites.append(ids[i,j])
   assert sites,(p,h);contacts[p]=num;edges(np.array(sites),np.full(len(sites),num),1.e5);num+=1
 # Split trace resistors at every physical tee and through-via centre.
 for route_layer in [k.In2_Cu,k.In5_Cu,k.In7_Cu]:
  tracks=[t for t in b.GetTracks() if not isinstance(t,k.PCB_VIA) and t.GetNetname()==net and t.GetLayer()==route_layer]
  points=set(contacts)|{point(v) for t in tracks for v in (t.GetStart(),t.GetEnd())}
  traceids={}
  for t in tracks:
   start,end=point(t.GetStart()),point(t.GetEnd());seg=k.SEG(t.GetStart(),t.GetEnd())
   on=sorted((p for p in points if seg.Distance(k.VECTOR2I(*p))<=8),key=lambda p:math.dist(p,start))
   for p in on:
    if p not in traceids:
     if contacts.get(p) is None:traceids[p]=num;num+=1
     else:traceids[p]=contacts[p]
     if p in contacts:contacts[p]=traceids[p]
   for a,c in zip(on,on[1:]):
    length=math.dist(a,c)
    if length:edges(traceids[a],traceids[c],12e-6/rho*t.GetWidth()/length)
 assert contacts[source] is not None and all(contacts[p] is not None for p in loads)
 a,c,g=map(np.concatenate,(aa,cc,gg))
 L=coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,c,a,c],np.r_[a,c,c,a])),shape=(num,num)).tocsr()
 _,comp=connected_components(L,directed=False);src=contacts[source];connected=comp==comp[src];assert all(connected[contacts[p]] for p in loads)
 free=connected.copy();free[src]=False
 rhs=np.zeros(num)
 for p,count in loads.items():rhs[contacts[p]]+=count/sum(loads.values())
 u=np.zeros(num);u[free]=spsolve(L[free][:,free],rhs[free]);assert abs((L@u)[src]+1)<1.e-6
 worst=max(loads,key=lambda p:u[contacts[p]])
 refs=' '.join(sorted(r['feed'] for r in balls if r['part'].startswith('U') and r['net']==net and locations[r['feed']]==worst)[:1])
 return [net,h,round(1000*u[contacts[worst]],3),round(1000*u@rhs,3),refs,round(worst[0]/1e6,3),round(worst[1]/1e6,3),int(connected.sum())]
if __name__=='__main__':
 with (root/'DDR-distribution-85C.csv').open('w') as f:
  w=csv.writer(f);w.writerow(['rail','grid_mm','worst_mV_at_1A','ball_weighted_mean_mV_at_1A','worst_feed','x_mm','y_mm','connected_nodes'])
  for n in rails:
   for h in ([.10,.08,.065,.05] if n=='/DDR_VDD2L' else [.12,.10]):
    row=solve(n,h);w.writerow(row);f.flush();print(row,flush=True)
