"""Uniform cross-section TEM delay estimate by actual centreline length on each layer."""
from pathlib import Path
import csv,math
from field import cap,C0
d=Path(__file__).resolve().parent
w,s,t,lo,hi=.109,.34,.025,.055,.4
mesh=.00125
c=cap(w,s,t,lo,hi,3.8,True,mesh)
air=cap(w,s,t,lo,hi,1,True,mesh)
outer=math.sqrt(c/air)*1e9/C0
inner=math.sqrt(3.8)*1e9/C0
rows={}
for v in csv.DictReader((d/'data-paths.csv').open()):
 rows[v['signal']]=outer*sum(float(v[k]) for k in ['B_mm','F_mm'])+inner*sum(float(v[k]) for k in ['L6_mm','L8_mm'])
with (d/'estimated-delay.csv').open('w') as f:
 out=csv.writer(f);out.writerow(['pair','P_ps','N_ps','abs_skew_ps','surface_ps_per_mm','inner_ps_per_mm'])
 for tag in ['PER','PET']:
  for i in range(4):
   p,n=rows[tag+'p'+str(i)],rows[tag+'n'+str(i)];out.writerow([tag+str(i),round(p,3),round(n,3),round(abs(p-n),3),round(outer,4),round(inner,4)])
