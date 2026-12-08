"""Use native copper areas on L4 to estimate the in-plane DC path M13 to K14."""
from pathlib import Path
import math,sys,csv
import pcbnew as k
import numpy as np
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
from shapely import contains_xy
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve
from scipy.ndimage import distance_transform_edt
root=Path(__file__).resolve().parent;data=[];rho=1.724e-5*(1+.00393*65)
board=Path(sys.argv[1]) if len(sys.argv)>1 else next((root.parent/'A14').glob('*.kicad_pcb'))
b=k.LoadBoard(str(board));n='/DDR_VDDQ';l=k.In3_Cu;u=b.FindFootprintByReference('U1');xy=lambda v:tuple(x/1e6 for x in v);a,e=[xy(u.FindPadByNumber(q).GetPosition()) for q in ['M13','K14']]
def loop(g):return [xy(g.CPoint(i)) for i in range(g.PointCount())]
z=next(z for z in b.Zones() if z.GetNetname()==n and not z.GetIsRuleArea());assert z.GetLayer()==l
pg=z.GetFilledPolysList(l);polys=[Polygon(loop(pg.COutline(i)),[loop(pg.CHole(i,j)) for j in range(pg.HoleCount(i))]).buffer(0) for i in range(pg.OutlineCount())]
holes=[];conductors=polys[:]
for t in b.GetTracks():
 if not t.IsOnLayer(l):continue
 if isinstance(t,k.PCB_VIA):
  rr=Point(xy(t.GetPosition()))
  if t.GetNetname()==n:conductors.append(rr.buffer(t.GetFrontWidth()/2e6))
  holes.append(rr.buffer(t.GetDrillValue()/2e6))
 elif t.GetNetname()==n:conductors.append(LineString([xy(t.GetStart()),xy(t.GetEnd())]).buffer(t.GetWidth()/2e6))
copper=unary_union(conductors).difference(unary_union(holes))
def case(h,border):
 mx,my=(np.array(a)+np.array(e))/2;x=np.arange(mx-border/2,mx+border/2,h);y=np.arange(my-border/2,my+border/2,h)
 X,Y=x[None,:],y[:,None];mask=contains_xy(copper,X,Y);N=int(mask.sum());ids=np.full(mask.shape,-1,dtype=np.int32);ids[mask]=np.arange(N);sinks=[]
 for cx,cy in [a,e]:
  cs=mask & ((X-cx)**2+(Y-cy)**2<=.197**2);assert cs.sum()>=6
  sinks.append(ids[cs])
 # Collapse each contact annulus into a single equipotential barrel terminal.
 for C in sinks:ids[np.isin(ids,C)]=C[0]
 start,end=[C[0] for C in sinks];aa=[];cc=[]
 for q,t in [(ids[:,:-1],ids[:,1:]),(ids[:-1,:],ids[1:,:])]:
  good=(q>=0)&(t>=0)&(q!=t);aa.append(q[good]);cc.append(t[good])
 aa=np.concatenate(aa);cc=np.concatenate(cc);gg=np.full(len(aa),.012/rho)
 mat=coo_matrix((np.r_[gg,gg,-gg,-gg],(np.r_[aa,cc,aa,cc],np.r_[aa,cc,cc,aa])),shape=(N,N)).tocsr()
 _,comp=connected_components(mat,directed=False);take=comp==comp[start];assert take[end]
 take[start]=False;rhs=np.zeros(N);rhs[end]=1;v=np.zeros(N);v[take]=spsolve(mat[take,:][:,take],rhs[take]);assert abs((mat@v)[start]+1)<1e-6
 return [border,h,round(v[end]*1000,5),int(take.sum())]
for border,h in [(10,.060),(10,.040),(10,.025),(16,.040),(16,.025)]:
 row=case(h,border);data.append(row);print(row,flush=True)
if len(sys.argv)==1:
 with (root/'M13-K14-copper-DC.csv').open('w') as f:w=csv.writer(f);w.writerow(['square_window_mm','cell_mm','L4_between_equipotential_lands_mOhm_at_85C','solved_nodes']);w.writerows(data)
