from pathlib import Path
from collections import defaultdict,Counter
from xml.etree import ElementTree as ET
import tempfile,subprocess,shutil,csv,re,math,json,sys
import pcbnew as k
from scipy.spatial import ConvexHull
import numpy as np
r=Path(__file__).resolve().parent
project=r.parent/'P15/CD8180-Display-26';p=next(project.glob('*.kicad_pcb'));b=k.LoadBoard(str(p));f={v.GetReference():v for v in b.GetFootprints()};assert 'U1' not in f
mm=lambda v:(v.x/1e6,v.y/1e6)
spec=[(3,'TX3_N','B16'),(4,'TX3_P','A16'),(6,'TX2_N','B17'),(7,'TX2_P','A17'),(9,'TX1_N','B19'),(10,'TX1_P','A19'),(12,'TX0_N','B20'),(13,'TX0_P','A20'),(15,'AUX_P','J18'),(16,'AUX_N','K18')]
def cli(*opts):subprocess.run(['kicad-cli',*map(str,opts)],capture_output=True,check=True)
with tempfile.TemporaryDirectory() as td:
 tmp=Path(td);cli('sch','export','netlist','--format','kicadxml','-o',tmp/'net.xml',p.with_suffix('.kicad_sch'))
 net={row.get('name'):{(nd.get('ref'),nd.get('pin')) for nd in row.findall('node')} for row in ET.parse(tmp/'net.xml').findall('./nets/net')}
 cli('pcb','export','gerbers','-l','B.Cu,In8.Cu','--no-protel-ext','-o',tmp,p)
 copper=next(tmp.glob('*B_Cu.gbr')).read_text();ground=next(tmp.glob('*In8_Cu.gbr')).read_text()
 region=re.findall(r'G36\*(.*?)G37\*',ground,re.S);assert len(region)==1
 coords=lambda s:[(int(x)/1e6,-int(y)/1e6) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)D0[12]\*',s)]
 poly=np.array(coords(region[0]));hull=ConvexHull(poly)
 # The reference polygon here is a single convex plane with no voids.
 area=abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(poly,np.roll(poly,-1,axis=0))))/2;assert abs(hull.volume-area)<1e-7
 def edge_gap(pt):return min(-(np.dot(row[:2],pt)+row[2]) for row in hull.equations)
 ap={int(a):float(w) for a,w in re.findall(r'%ADD(\d+)C,([\d.]+)\*%',copper)}
 lines=defaultdict(list);active='';last=None;tool=None
 for line in copper.splitlines():
  if line.startswith('%TO.N,'):active=line[6:-2]
  if line=='%TD*%':active=''
  m=re.fullmatch(r'D(\d+)\*',line)
  if m:tool=int(m[1])
  v=coords(line)
  if v:
   if line.endswith('D01*') and active:lines[active].append((last,v[0],ap.get(tool)))
   last=v[0]
 rows=[];capcent=[]
 for i,(pin,signal,ball) in enumerate(spec):
  ref='C'+str(201+i);n='/EDP_'+signal;host='/DP2_'+signal
  assert net[n]=={('J1',str(pin)),(ref,'2')} and net[host]=={('U1',ball),(ref,'1')},(signal,net[n])
  src=mm(f['J1'].FindPadByNumber(str(pin)).GetPosition());dst=mm(f[ref].FindPadByNumber('2').GetPosition());segments=lines[n];adj=defaultdict(list)
  refgap=1e9;length=0
  for a,c,w in segments:
   assert abs(w-.115)<1e-8;adj[a].append(c);adj[c].append(a);g=min(edge_gap(a),edge_gap(c))-w/2;assert g>0;refgap=min(refgap,g);length+=math.dist(a,c)
  assert len(adj[src])==len(adj[dst])==1 and all(len(v)==2 for k0,v in adj.items() if k0 not in (src,dst))
  here=src;seen=set()
  while here!=dst:
   seen.add(here);other=[q for q in adj[here] if q not in seen];assert len(other)==1;here=other[0]
  assert len(seen)==len(segments)
  rows.append([pin,signal,ball,ref,len(segments),round(length,6),round(refgap,5)])
  fp=mm(f[ref].GetPosition());world=(40+fp[0],214-fp[1]);assert math.dist(world,(209.5+(i//2)*1.5+((i//2)-2)*.95+(-.53 if i%2==0 else .53),156.40))<1e-6;capcent.append(world)
 for q,v in zip(rows[::2],rows[1::2]):assert abs(q[5]-v[5])<.000002
 for n,pins in [('GND',[2,5,8,11,14,17,23,24,25,26,28,29,30,31,'SH']),('LCD_VDD_SW_3V3',range(18,22)),('LCD_VBL_FUSED',range(36,40)),('LCD_HPD_PANEL',[27]),('LCD_BL_EN_PANEL',[32]),('LCD_BL_PWM_PANEL',[33])]:
  assert {p0 for ref,p0 in net['/'+n] if ref=='J1'}==set(map(str,pins))
 for i in (1,22,34,35,40):assert all(('J1',str(i)) not in v for n,v in net.items() if not n.startswith('unconnected'))
 tracks=[t for t in b.GetTracks() if t.GetNetname()=='/EDP_TX3_N'];victim=max(tracks,key=lambda t:t.GetLength());b.Remove(victim)
 fault=tmp/'fault';shutil.copytree(project,fault);fp=fault/p.name;k.SaveBoard(str(fp),b);cli('pcb','drc','--schematic-parity','--format','json','-o',tmp/'fault.json',fp)
 faults=json.loads((tmp/'fault.json').read_text());assert any('EDP_TX3_N' in str(item) for item in faults['unconnected_items'])
 with (r/'P15-26-CAM-paths.csv').open('w') as out:w=csv.writer(out);w.writerow(['pin','lane','CD8180_ball','coupler','gerber_segments','etched_length_mm','L9_margin_beyond_trace_edge_mm']);w.writerows(rows)
 (r/'P15-26-CAM-check.txt').write_text('Parsed actual B.Cu and In8.Cu Gerbers and XML exported by KiCad.\nAll ten paths have continuous non-branching copper between pad centres.\nAll ten capacitor centres match the chassis clearance models.\nNegative control: removed longest /EDP_TX3_N segment; resulting unconnected items = '+str(len(faults['unconnected_items']))+'\n')
print('Verified 10 copper paths, 40-pin map and negative control')
