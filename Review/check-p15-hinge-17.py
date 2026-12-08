# Run from a terminal: blender -b -P check-p15-hinge-17.py -- /path/to/empty-output
# Requires OpenSCAD on PATH. Rebuilds all mesh bodies from the supplied native model.
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import subprocess,sys,tempfile
out=Path(sys.argv[sys.argv.index('--')+1]).resolve()
out.mkdir(parents=True,exist_ok=True)
temp=tempfile.TemporaryDirectory(prefix='datum-p15-hinge-')
root=Path(temp.name)
src=Path(__file__).resolve().parents[1]/'Mechanical'
s=(src/'DATUM_P15_17.scad').read_text().split('if(PART=="fixed_collar_edp")')[0]
for f in ['DATUM_family.scad','DATUM_storage.scad']:
 s=s.replace('include <'+f+'>',(src/f).read_text())
both='for(s=[0,1])side_transform(s)'
each='for(l=lanes)'
parts={'base':'shell_base();','lid':'shell_lid();','upper':'service_caps();','lower':each+'guard(l);','cs':each+'upper_guard_screws(l);','rail':both+'lid_rail();','ls':both+'lid_screws();','nut':both+'nutstrip();','boots':'for(i=[0:1])moving_boot(i);','lidclip':each+'tail_collar(l);','fixclip':each+'fixed_collar(l);','keepers':each+'lid_keepers(l);','m0':'lane_tube(0,true);','m1':'lane_tube(1,true);','c0':'lane_tube(0);','c1':'lane_tube(1);','pins':both+'spindle();','endbolt':both+'shaft_retainer();','leaf':both+'base_leaf();','bs':both+'base_screws();','trim':'inner_trim();','lamp':'light_pipe();','cam':'camera_window();','glass':'glass();','lowerseat':'for(l=lanes)intersection(){guard(l);translate([l[1]-10,PIVOT_Y-7.3,9.1])cube([8.5,11,7.15]);}','upperseat':'for(l=lanes)intersection(){guard(l,true);translate([l[1]-10,PIVOT_Y-7.3,9.1])cube([8.5,11,7.15]);}','lidseat':'for(l=lanes)intersection(){shell_lid();translate([l[2]-21,212,0])cube([16,10,5.6]);}'}
for n in 'keycaps key_tray touch_surface privacy_cap privacy_track signal_inlay cover cover_screws cover_bosses retainers feet fan_pair field_parts sinks battery_pack main_pcb io_pcbs io_metals board_supports battery_stops pcb_screws fan_ducts speakers service_packages storage_sockets module_screws module_inserts touch_carrier'.split():parts[n]=n+'();'
def export(name):
 path=root/(name+'.scad');path.write_text(s+'\n'+parts[name]);log=root/(name+'.log')
 with log.open('w') as out:r=subprocess.run(['openscad','--export-format','binstl','-o',str(root/(name+'.stl')),str(path)],stdout=out,stderr=out)
 if r.returncode or 'ERROR' in log.read_text(): raise RuntimeError(name+' '+log.read_text())
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(export,parts))
import math,itertools,csv,os
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree


static='base upper cs leaf pins endbolt bs c0 c1 fixclip keycaps key_tray touch_surface privacy_cap privacy_track signal_inlay cover cover_screws cover_bosses retainers feet fan_pair field_parts sinks battery_pack main_pcb io_pcbs io_metals lamp board_supports battery_stops pcb_screws fan_ducts speakers service_packages storage_sockets module_screws module_inserts touch_carrier'.split()
moving='lid rail ls nut m0 m1 boots lidclip keepers trim glass cam'.split()
def load(n):
 dt=np.dtype([('normal','<f4',3),('v','<f4',(3,3)),('extra','<u2')])
 tris=np.fromfile(root/(n+'.stl'),dtype=dt,offset=84)['v'].reshape(-1,3)
 v,f=np.unique(tris,axis=0,return_inverse=True)
 return (v.astype('float64'),f.reshape(-1,3).tolist())
raw={n:load(n) for n in static+moving}
def obj(n,angle=None,offset=None):
 v,f=raw[n]
 if angle is not None:
  a=math.radians(-angle);c=math.cos(a);s=math.sin(a)
  v=(v-[0,234.35,0])@np.array([[1,0,0],[0,c,s],[0,-s,c]])+[0,234.35,12.65]
 if offset is not None:v=v+offset
 return BVHTree.FromPolygons(v.tolist(),f,all_triangles=True)
S={n:obj(n) for n in static}
M={n:obj(n) for n in moving}
rows=[]; allhits={}
for a in range(181):
 hits=[];num=0
 for i in moving:
  t=obj(i,a)
  for j in static:
   if (i,j) in [('m0','c0'),('m1','c1')]:continue
   num+=1
   if t.overlap(S[j]):hits.append(i+'_'+j)
 rows.append([a,num,len(hits),'|'.join(hits)])
 for h in hits:allhits.setdefault(h,[]).append(a)
with (out/'P15-17-hinge-sweep.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['lid_angle_deg','cross_body_pairs_tested','surface_overlap_pair_count','pairs']);w.writerows(rows)
with (out/'P15-17-retention.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['test','moving_part','stationary_part','axis','shift_mm','overlapping_triangles'])
 for i,group,parts in [('lidclip',M,['lid','glass','m0','m1','keepers','trim','boots']),('keepers',M,['glass','lidclip','m0','m1','trim']),('rail',M,['glass','trim','lid']),('fixclip',S,['c0','c1','base','upper','cs'])]:
  for j in parts:w.writerow(['nominal',i,j,'',0,len(group[i].overlap(group[j]))])
 for i,j,axis,distances,which in [('fixclip','base',0,[-1,1],S),('fixclip','upper',0,[-1,1],S),('lidclip','lid',1,[-1,1],M),('lidclip','keepers',2,[-.5],M),('lidclip','lid',2,[-k*.1 for k in range(1,81)],M),('fixclip','base',2,[k*.1 for k in range(1,81)],S)]:
  for d in distances:
   shift=np.zeros(3);shift[axis]=d
   w.writerow(['service' if len(distances)>10 else 'displacement',i,j,'XYZ'[axis],round(d,3),len(obj(i,offset=shift).overlap(which[j]))])
print([(k,(min(v),max(v)),len(v)) for k,v in allhits.items()],flush=True)

assert not allhits,allhits
