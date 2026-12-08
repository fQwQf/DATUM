from pathlib import Path
import numpy as np,sys,math,csv
from mathutils.bvhtree import BVHTree
# blender -b -P check-a14-hinge-24.py -- /path/to/check-output
import tempfile,subprocess
from concurrent.futures import ThreadPoolExecutor
out=Path(sys.argv[sys.argv.index('--')+1]).resolve();out.mkdir(parents=True,exist_ok=True)
tmp=tempfile.TemporaryDirectory();root=Path(tmp.name)
source=Path(__file__).resolve().parents[1]/'Mechanical/DATUM_A14_24.scad'
both='for(s=[0,1])side_transform(s)'
expressions={'leaf':both+'bracket_frame()base_leaf()','pins':both+'bracket_frame()spindle()','endbolt':both+'bracket_frame()shaft_retainer()','rail':both+'screen_frame()lid_rail()','ls':both+'screen_frame()lid_screws()','nut':both+'screen_frame()nutstrip()','active_screen':'active_screen()','antenna_windows':'antenna_windows()','screen_shell':'screen_shell()','m0':'lane_tube(0,true)','m1':'lane_tube(1,true)','lidclip':'for(i=[0:1])strain_cuff(i,true)','trim':'inner_trim()','boots':'for(i=[0:1])moving_boot(i)','cam':'camera_window()'}
def export(job):
    name,expr=job;file=root/(name+'.scad')
    file.write_text('use <'+str(source)+'>\n'+expr+';\n')
    p=subprocess.run(['openscad','--export-format','binstl','-o',str(root/(name+'.stl')),str(file)],capture_output=True,text=True)
    if p.returncode or 'ERROR' in p.stderr or 'WARNING' in p.stderr:raise RuntimeError((name,p.stderr))
with ThreadPoolExecutor(3) as ex:list(ex.map(export,expressions.items()))
stationary=['leaf','pins','endbolt'];moving='rail ls nut active_screen antenna_windows screen_shell m0 m1 lidclip trim boots cam'.split()
def load(n):
 a=np.fromfile(root/(n+'.stl'),dtype=np.dtype([('n','<f4',3),('v','<f4',(3,3)),('c','<u2')]),offset=84)['v'].reshape(-1,3)
 v,f=np.unique(a,axis=0,return_inverse=True);return v.astype('float64'),f.reshape(-1,3).tolist()
m={n:load(n) for n in stationary+moving};defn=lambda v,f:BVHTree.FromPolygons(v.tolist(),f,all_triangles=True);st={n:defn(*m[n]) for n in stationary};rows=[]
for deg in range(181):
 a=math.radians(-deg);cs,ss=math.cos(a),math.sin(a);rot=np.array([[1,0,0],[0,cs,ss],[0,-ss,cs]])
 found=[]
 for n in moving:
  v,f=m[n];t=defn((v-[0,214.35,0])@rot+[0,214.35,9.8],f)
  found.extend(kk+' / '+n for kk,x in st.items() if t.overlap(x))
 rows.append([deg,len(st)*len(moving),len(found),' | '.join(found)])
with (out/'A14-24-hinge-sweep.csv').open('w') as f:w=csv.writer(f);w.writerow(['angle_deg','pairs','surface_overlap_count','pairs_with_overlap']);w.writerows(rows)
assert not any(v[2] for v in rows),[v for v in rows if v[2]][:2]
print(sum(r[1] for r in rows),'surface-pair checks')
