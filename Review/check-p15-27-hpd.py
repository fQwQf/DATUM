"""Regenerate KiCad netlist, copper, rule checks and an open-trace negative control."""
from pathlib import Path
import tempfile,subprocess,shutil,csv,math,json,re
from collections import defaultdict
from xml.etree import ElementTree as ET
import pcbnew as k
root=Path(__file__).resolve().parent.parent
r=root/'Review';q=root/'P15/CD8180-Display-27';p=next(q.glob('*.kicad_pcb'));b=k.LoadBoard(str(p))
def cli(*args):subprocess.run(['kicad-cli',*map(str,args)],check=True,capture_output=True)
def xy(v):return (round(v.x/1e6,6),round(v.y/1e6,6))
fp={x.GetReference():x for x in b.GetFootprints()}
expect={'LCD_HPD_PANEL':'J1.27 TP3.1 R211.1','HPD_FILTER_IN':'R211.2 R212.1 U2.2','HPD_BUF_Y':'U2.4 R213.1','DP2_HPD':'R213.2 TP8.1 U1.J17','V3P3_RUN_DISPLAY':'TP7.1 C211.1 U2.5'}
ground='U2.3 R212.2 C211.2'.split()
def makegerber(folder):
 lines={};fs=[]
 for gn in ('F','B'):
  fn=next(folder.glob('*-'+gn+'_Cu.gbr'));current=None;last=None;coords=lambda xx,yy:(round(int(xx)/1e6,6),round(-int(yy)/1e6,6));out=defaultdict(list)
  for l in fn.read_text().splitlines():
   if l.startswith('%TO.N,'):current=l[6:-2]
   if l=='%TD*%': current=None
   m=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([12])\*',l)
   if m:
    q=coords(m[1],m[2])
    if current and m[3]=='1':out[current].append((last,q))
    last=q
  lines[gn]=out
 return lines
with tempfile.TemporaryDirectory() as folder:
 tmp=Path(folder);cli('sch','export','netlist','-o',tmp/'nets.xml','--format','kicadxml',p.with_suffix('.kicad_sch'))
 doc=ET.parse(tmp/'nets.xml');nets={n.get('name').lstrip('/'):{i.get('ref')+'.'+i.get('pin') for i in n.findall('node') if not i.get('ref').startswith('#')} for n in doc.findall('./nets/net')}
 for n,members in expect.items():assert nets[n]==set(members.split()),(n,nets[n],members)
 assert set(ground)<=nets['GND']
 cli('pcb','export','gerbers','-l','F.Cu,B.Cu','--no-protel-ext','-o',tmp,p)
 ger=makegerber(tmp);csvrows=[];vias=[x for x in b.GetTracks() if x.GetClass()=='PCB_VIA']
 for n,members in expect.items():
  members=[s for s in members.split() if not s.startswith('U1.')]
  graph=defaultdict(set);lsum=0
  def edge(a,c):graph[a].add(c);graph[c].add(a)
  for layer,art in ger.items():
   segs=art['/'+n];pts=set(sum(([a,c] for a,c in segs),[]))
   for refpin in members:
    ref,pin=refpin.split('.');ft=fp[ref]
    if (layer=='F')==(ft.GetLayer()==k.F_Cu):pts.add(xy(ft.FindPadByNumber(pin).GetPosition()))
   for tr in vias:
    if tr.GetNetname()=='/'+n:pts.add(xy(tr.GetPosition()))
   for a,c in segs:
    d=math.dist(a,c);lsum+=d
    on=sorted((pt for pt in pts if abs(math.dist(a,pt)+math.dist(pt,c)-d)<1e-7),key=lambda pt:math.dist(pt,a))
    for u,v in zip(on,on[1:]):edge((layer,u),(layer,v))
  for tr in vias:
   if tr.GetNetname()=='/'+n:at=xy(tr.GetPosition());edge(('F',at),('B',at))
  endpoints=[]
  for refpin in members:
   ref,pin=refpin.split('.');ft=fp[ref];endpoints.append(('F' if ft.GetLayer()==k.F_Cu else 'B',xy(ft.FindPadByNumber(pin).GetPosition())))
  seen=set();todo=[endpoints[0]]
  while todo:
   at=todo.pop()
   if at in seen:continue
   seen.add(at);todo.extend(graph[at]-seen)
  assert set(endpoints)<=seen,(n,endpoints,seen)
  csvrows.append([n,' '.join(members),round(lsum,5),len(ger['F']['/'+n]),len(ger['B']['/'+n])])
 bad=[t for t in b.GetTracks() if t.GetNetname()=='/LCD_HPD_PANEL' and t.GetClass()=='PCB_VIA'];assert len(bad)==1
 fault=tmp/'fault';shutil.copytree(q,fault);b.Remove(bad[0]);k.SaveBoard(str(fault/p.name),b)
 cli('pcb','drc','--format','json','--schematic-parity','-o',tmp/'fault.json',fault/p.name)
 items=json.loads((tmp/'fault.json').read_text())['unconnected_items'];assert any('LCD_HPD_PANEL' in str(v) for v in items)
 with (r/'P15-27-HPD-copper.csv').open('w') as h:
  wr=csv.writer(h);wr.writerow(['net','connected_physical_lands','routed_gerber_length_mm','F_Cu_segments','B_Cu_segments']);wr.writerows(csvrows)
 print('Five verified networks. Single removed input via flagged',len(items),'open item(s).')
