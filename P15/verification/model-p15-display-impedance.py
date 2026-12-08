from pathlib import Path
import sys,csv,math
import importlib.util
p=Path(__file__).resolve().parents[2] / 'A14' / 'verification' / 'model-ddr-byte-impedance.py'
sp=importlib.util.spec_from_file_location('x',p);x=importlib.util.module_from_spec(sp);sp.loader.exec_module(x)
def z(w,s,dh,er,h):
 c=x.cap(w,s,.035,.095+dh,.45,er,True,h,.015);v=x.cap(w,s,.035,.095+dh,.45,1,True,h,.015);return 1/(x.C0*math.sqrt(c*v)),math.sqrt(c/v)/x.C0*1e9
r=Path(__file__).resolve().parent;rows=[]
for name,w,s,d,er,g in [('nominal 2.5um',.115,.300,0,3.8,.0025),('nominal 1.25um',.115,.300,0,3.8,.00125),('inclined lines',.115,.300/math.sqrt(1+.19**2),0,3.8,.00125),('thin dielectric, wide trace',.120,.300,-.005,3.95,.0025),('thick dielectric, narrow trace',.110,.300,.005,3.65,.0025)]:
 z0,tt=z(w,s,d,er,g);rows.append((name,w,s,.095+d,er,g,z0,tt));print(rows[-1],flush=True)
with (r/'P15-26-diff-impedance.csv').open('w') as f:
 wr=csv.writer(f);wr.writerow(['condition','width_mm','centre_spacing_mm','B_Cu_to_L9_mm','dielectric_Er','grid_mm','Z_diff_ohms','delay_ps_per_mm']);wr.writerows(rows)
