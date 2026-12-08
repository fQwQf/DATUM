import numpy as np,math,time
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
EPS=8.8541878128e-12;C0=299792458
def cap(w,s,t,low,high,er,outer=False,h=.003,mask=.014):
 # Half plane: x=0 is odd-mode symmetry (0 V). Positive conductor is at +0.5 V.
 # Dimensions in mm; both transverse dimensions divide out of the capacitance per metre.
 x=np.arange(0,.85+h/2,h);y=np.arange(-low-t/2,high+t/2+h/2,h);X,Y=np.meshgrid(x,y)
 V=np.zeros_like(X);cond=(abs(X-s/2)<=w/2+1e-10)&(abs(Y)<=t/2+1e-10)
 if not cond.any():raise ValueError('mesh')
 fixed=cond.copy();fixed[0,:]=fixed[-1,:]=True;fixed[:,0]=fixed[:,-1]=True;V[cond]=.5
 free=~fixed;idx=np.full(X.shape,-1);idx[free]=np.arange(free.sum());e=np.full_like(V,er)
 if outer:e[Y>t/2+mask]=1;e[(Y>-t/2)&(Y<=t/2+mask)]=3.4 if er!=1 else 1.
 aidx=[];bidx=[];vals=[];diag=np.zeros(free.sum());rhs=np.zeros(free.sum())
 for axis,shift in [(0,1),(0,-1),(1,1),(1,-1)]:
  ef=np.roll(e,shift,axis);c=2*e*ef/(e+ef)
  other=np.roll(idx,shift,axis);vv=np.roll(V,shift,axis);diag+=c[free];ii=free&(other>=0)
  aidx.extend([idx[ii]]);bidx.extend([other[ii]]);vals.extend([-c[ii]])
  rhs+=np.where(other[free]<0,c[free]*vv[free],0)
 i=np.arange(len(diag));m=coo_matrix((np.concatenate([*vals,diag]),(np.concatenate([*aidx,i]),np.concatenate([*bidx,i]))),shape=(len(i),len(i))).tocsr()
 V[free]=spsolve(m,rhs);q=0
 for axis,shift in [(0,1),(0,-1),(1,1),(1,-1)]:
  eno=np.roll(e,shift,axis);flux=2*e*eno/(e+eno)*(.5-np.roll(V,shift,axis));q+=flux[cond&~np.roll(cond,shift,axis)].sum()
 return EPS*q
def calc(w,s,t,lo,hi,outer=False,h=.003,er=3.8):
 c=cap(w,s,t,lo,hi,er,outer,h);air=cap(w,s,t,lo,hi,1,outer,h) if outer else c/er
 return 1/(C0*math.sqrt(c*air))


from pathlib import Path
import csv,itertools
out=Path(__file__).resolve().parent
layers=[('L6',.076,.32,.012,.096,.080,False),('L8',.078,.32,.012,.093,.087,False),('B',.081,.50,.025,.055,.40,True)]
rows=[]
for label,w,s,t,lo,hi,outer in layers:
 for case,h,wd,sep,er in [('coarse',.0025,0,0,3.8),('nominal',.00125,0,0,3.8),('near-low',.002, .005,-.003,3.95),('near-high',.002,-.005,.003,3.65)]:
  z=calc(w+wd,s,t,lo+sep,hi+(0 if outer else sep),outer,h,er)
  rows.append([label,case,w+wd,s,t,lo+sep,hi+(0 if outer else sep),er,h,round(z,2)]);print(rows[-1],flush=True)
with (out/'clock-impedance.csv').open('w',newline='') as f:
 c=csv.writer(f);c.writerow(['layer','scenario','trace_width_mm','centre_spacing_mm','copper_mm','lower_dielectric_mm','upper_dielectric_or_airbox_mm','dielectric_Er','mesh_mm','Zdiff_ohm']);c.writerows(rows)
