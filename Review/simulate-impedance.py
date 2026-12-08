from field import calc
from pathlib import Path
import csv,itertools
out=Path(__file__).resolve().parent
layers=[('L6',.106,.34,.012,.096,.080,False),('L8',.109,.34,.012,.093,.087,False),('F/B',.109,.34,.025,.055,.40,True)]
rows=[]
for label,w,s,t,lo,hi,outer in layers:
 for case,h,wd,sep,er in [('coarse',.0025,0,0,3.8),('nominal',.00125,0,0,3.8),('near-low',.002, .005,-.003,3.95),('near-high',.002,-.005,.003,3.65)]:
  z=calc(w+wd,s,t,lo+sep,hi+(0 if outer else sep),outer,h,er)
  rows.append([label,case,w+wd,s,t,lo+sep,hi+(0 if outer else sep),er,h,round(z,2)]);print(rows[-1],flush=True)
with (out/'data-impedance.csv').open('w',newline='') as f:
 c=csv.writer(f);c.writerow(['layer','scenario','trace_width_mm','centre_spacing_mm','copper_mm','lower_dielectric_mm','upper_dielectric_or_airbox_mm','dielectric_Er','mesh_mm','Zdiff_ohm']);c.writerows(rows)
