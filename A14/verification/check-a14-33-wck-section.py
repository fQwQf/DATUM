"""Measure native paired geometry and adjacent copper. Compare bounded electrostatic stack sections."""
from pathlib import Path
import csv,math,runpy,sys
import numpy as np
import pcbnew as k
from shapely.geometry import Polygon,LineString,Point
from shapely.ops import unary_union
from shapely import contains_xy
R=Path(__file__).resolve().parent;board=k.LoadBoard(str(next((R.parent/'pcb').glob('*.kicad_pcb'))));field=runpy.run_path(str(R/'model-ddr-byte-impedance.py'))
def xy(v):return(v.x/1e6,v.y/1e6)
def copper(layer,net):
 parts=[]
 for z in board.Zones():
  if z.GetIsRuleArea() or z.GetLayer()!=layer or z.GetNetname()!=net:continue
  pg=z.GetFilledPolysList(layer)
  def ring(g):return [xy(g.CPoint(i)) for i in range(g.PointCount())]
  for i in range(pg.OutlineCount()):parts.append(Polygon(ring(pg.COutline(i)),[ring(pg.CHole(i,j)) for j in range(pg.HoleCount(i))]).buffer(0))
 return unary_union(parts)
def save(name,cols,rows):
 with (R/name).open('w') as f:
  w=csv.writer(f);w.writerow(cols);w.writerows(rows)
names=['/DDR_C_WCK1P','/DDR_C_WCK1N'];tr=[]
for name in names:
 tr.append([LineString([xy(t.GetStart()),xy(t.GetEnd())]) for t in board.GetTracks() if not isinstance(t,k.PCB_VIA) and t.GetNetname()==name and t.GetLayer()==k.In2_Cu])
planes=[copper(k.In1_Cu,'/GND'),copper(k.In3_Cu,'/DDR_VDDQ'),copper(k.In2_Cu,'/DDR_VDD2H')];rows=[]
for ix,name in enumerate(names):
 total=parallel=0;covered=[0.,0.];gaps=[]
 for line in tr[ix]:
  df=np.diff(np.array(line.coords),axis=0)[0];u=df/line.length;num=math.ceil(line.length/.02);step=line.length/num
  for j in range(num):
   p=line.interpolate((j+.5)*step);other=min(tr[1-ix],key=p.distance);v=np.diff(np.array(other.coords),axis=0)[0]/other.length;gap=p.distance(other)-.120
   # Only count parallel samples whose nearest point lies between the opposite segment endpoints.
   along=other.project(p)
   if .0001<along<other.length-.0001 and abs(np.dot(u,v))>=math.cos(math.radians(5)) and abs(gap-.215)<=.010:parallel+=step
   total+=step
   for g,plane in enumerate(planes[:2]):
    if plane.covers(p):covered[g]+=step
   gaps.append(p.distance(planes[2])-.060)
 rows.append([name,*[round(v,5) for v in [total,parallel,*covered,min(gaps),np.median(gaps)]]])
save('A14-33-pair-geometry.csv',['net','L3_trunk_mm','parallel_within_5deg_and_gap_0p215_plusminus_0p010_mm','L2_GND_under_mm','L4_VDDQ_under_mm','L3_coplanar_VDD2H_min_gap_mm','L3_coplanar_VDD2H_median_gap_mm'],rows)
res=[]
for case,dw,dh,er,h in [('nominal',0,0,3.8,.00125),('low_Z',.005,-.003,3.95,.002),('high_Z',-.005,.003,3.65,.002)]:
 for local,hi in [('L4 VDDQ assumed AC reference',.093),('L4 absent; return at L5 GND',.093+.012+.080)]:
  w=.120+dw;lo=.087+dh;hi+=dh;pitch=.335
  for side in [None,.2005]:
   cap=field['cap'](w,pitch,.012,lo,hi,er,h=h,coplanar_gap=side)
   z=math.sqrt(er)/(field['C0']*cap)
   res.append([local,'absent' if side is None else 'AC reference at 0.2005 mm',case,w,pitch,round(lo,5),round(hi,5),er,h,round(z,3)])
save('A14-33-pair-impedance.csv',['reference_assumption','lateral_copper','case','width_mm','pitch_mm','primary_dielectric_mm','secondary_dielectric_mm','Dk','grid_mm','differential_ohm'],res)
