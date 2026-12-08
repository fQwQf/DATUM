"""Compare the same two core-rail vias on physical L8 copper. Input board files and result filename."""
from pathlib import Path
import csv,math,sys
import pcbnew as k
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from shapely.geometry import Polygon,Point,LineString
from shapely.ops import unary_union
from shapely import contains_xy
rho=1.724e-5*(1+.00393*(85-20));l=k.In7_Cu;net='/VDD_DDR_S0'
def result(filename,h):
 b=k.LoadBoard(str(filename));parts=[];xy=lambda v:(v.x/1e6,v.y/1e6)
 def ring(r):return [xy(r.CPoint(i)) for i in range(r.PointCount())]
 for z in b.Zones():
  if z.GetLayer()!=l or z.GetIsRuleArea() or z.GetNetname()!=net:continue
  g=z.GetFilledPolysList(l)
  parts.extend(Polygon(ring(g.COutline(i)),[ring(g.CHole(i,j)) for j in range(g.HoleCount(i))]).buffer(0) for i in range(g.OutlineCount()))
 for t in b.GetTracks():
  if t.GetNetname()!=net or not t.IsOnLayer(l):continue
  if isinstance(t,k.PCB_VIA):parts.append(Point(xy(t.GetPosition())).buffer(t.GetFrontWidth()/2e6))
  else:parts.append(LineString([xy(t.GetStart()),xy(t.GetEnd())]).buffer(t.GetWidth()/2e6))
 metal=unary_union(parts);q=((107.25,30.18),(114.38,31.5));region=next(p for p in metal.geoms if p.covers(Point(q[0])))
 if not region.covers(Point(q[1])):return 'open'
 x0,y0,x1,y1=region.bounds;xx=np.arange(x0-h,x1+h,h);yy=np.arange(y0-h,y1+h,h);X,Y=np.meshgrid(xx,yy);mask=contains_xy(region,X,Y)
 ids=np.full(mask.shape,-1);ids[mask]=np.arange(mask.sum());nodes=mask.sum()
 a=[];c=[]
 for lhs,rhs in [(ids[:-1,:],ids[1:,:]),(ids[:,:-1],ids[:,1:])]:
  good=(lhs>=0)&(rhs>=0);a.extend(lhs[good]);c.extend(rhs[good])
 a=np.array(a);c=np.array(c);G=coo_matrix((np.r_[np.ones(len(a)*2),-np.ones(len(a)*2)]*.012/rho,(np.r_[a,c,a,c],np.r_[a,c,c,a])),shape=(nodes,nodes)).tocsr()
 ports=[ids[mask&((X-p[0])**2+(Y-p[1])**2<.15**2)] for p in q];v=np.zeros(nodes);v[ports[0]]=1;free=np.ones(nodes,dtype=bool);free[np.r_[ports[0],ports[1]]]=False
 _,cc=connected_components(G,directed=False);free&=(cc==cc[ports[0][0]])
 if cc[ports[0][0]]!=cc[ports[1][0]]:return 'open'
 v[free]=spsolve(G[free,:][:,free],-(G@v)[free]);amps=(G@v)[ports[0]].sum();return round(1000/amps,4)
if __name__=='__main__':
 with Path(sys.argv[-1]).open('w') as stream:
  w=csv.writer(stream);w.writerow(['design','grid_mm','R_L8_between_local_vias_mohm_85C'])
  for name,path in zip(sys.argv[1:-1:2],sys.argv[2:-1:2]):
   for h in [.035,.025,.0175]:w.writerow([name,h,result(path,h)])
