"""Estimate uniform-sheet voltage drop on the switched supply plane in the A14 PCB."""
from pathlib import Path
import argparse, math, json, os
os.environ.setdefault('OPENBLAS_NUM_THREADS','1')
import pcbnew as k
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
from PIL import Image,ImageDraw
def solve(path,h,heatmap=None):
 b=k.LoadBoard(str(path));zone=next(z for z in b.Zones() if z.GetNetname()=='/SSD_3V3')
 poly=zone.GetFilledPolysList(k.In2_Cu);bb=poly.BBox();x0,y0=k.ToMM(bb.GetX())-.8,k.ToMM(bb.GetY())-.8
 def gp(v):return (round((k.ToMM(v.x)-x0)/h),round((k.ToMM(v.y)-y0)/h))
 im=Image.new('1',(math.ceil((k.ToMM(bb.GetWidth())+1.6)/h),math.ceil((k.ToMM(bb.GetHeight())+1.6)/h)),0);draw=ImageDraw.Draw(im)
 def shape(outline,fill):
  draw.polygon([gp(outline.CPoint(i)) for i in range(outline.PointCount())],fill)
 for i in range(poly.OutlineCount()):
  shape(poly.COutline(i),1)
  for j in range(poly.HoleCount(i)):shape(poly.CHole(i,j),0)
 current=np.array(im);yc,xc=np.indices(current.shape)
 def pos(v):return k.ToMM(v.x)+76,190-k.ToMM(v.y)
 def contacts(check):
  loc=[]
  for t in b.GetTracks():
   if isinstance(t,k.PCB_VIA) and t.GetNetname()=='/SSD_3V3' and check(*pos(t.GetPosition())):loc.append(t)
  result=np.zeros_like(current)
  for t in loc:
   x,y=gp(t.GetPosition());result|=(xc-x)**2+(yc-y)**2<=(.20/h)**2
  return result&current,len(loc)
 src,ns=contacts(lambda x,y:114.3<x<116 and 139<y<140.5)
 sock,nd=contacts(lambda x,y:152<x<162 and 102<y<128)
 assert ns==6 and nd==9,(ns,nd)
 idx=np.full(current.shape,-1);idx[current]=np.arange(current.sum())
 pairs=[]
 for a,c in [(idx[:,:-1],idx[:,1:]),(idx[:-1,:],idx[1:,:])]:
  mask=(a>=0)&(c>=0);pairs.append((a[mask],c[mask]))
 a,c=(np.concatenate(v) for v in zip(*pairs));n=current.sum();L=coo_matrix((np.concatenate([np.ones(len(a)*2),-np.ones(len(a)*2)]),(np.r_[a,c,a,c],np.r_[a,c,c,a])),shape=(n,n)).tocsr()
 fixed=(src|sock)[current];u=src[current].astype(float);u[~fixed]=spsolve(L[~fixed][:,~fixed],-(L[~fixed][:,fixed]@u[fixed]))
 assert np.isfinite(u).all()
 amp=(L@u)[src[current]].sum()
 if heatmap:
  voltage=np.full(current.shape,np.nan);voltage[current]=u
  np.savez_compressed(heatmap,V=voltage,x0=x0,y0=y0,h=h)
 return {'grid_mm':h,'source_vias':ns,'sink_vias':nd,'cells':int(n),'squares':1/amp,'mOhm_20C':1.724e-8/(12e-6)*1000/amp,'mOhm_85C':1.724e-8*(1+.00393*65)/(12e-6)*1000/amp}
if __name__=='__main__':
 parser=argparse.ArgumentParser();parser.add_argument('pcb',type=Path);parser.add_argument('--map');a=parser.parse_args()
 print(json.dumps([solve(a.pcb,h,a.map if h==.10 else None) for h in [.2,.125,.10]],indent=2))
