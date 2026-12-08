from pathlib import Path
from collections import Counter,defaultdict,deque
from xml.etree import ElementTree as ET
import pcbnew as k,csv,re,math,hashlib,json,itertools
base=Path(__file__).resolve().parent.parent;dest=base/'Review';cp=base/'TDR-Coupon';pb=base/'A14/DATUM-A14-RK3588.kicad_pcb'
b=k.LoadBoard(str(pb));c=k.LoadBoard(str(cp/'DATUM-08-TDR.kicad_pcb'));u=b.FindFootprintByReference('U5')
def point(p):return round(p.x/100),round(p.y/100) # compare on a 0.1 micrometre grid, finer than CAD export
def layers(b,t):return tuple(l for l in [k.F_Cu,*[getattr(k,f'In{i}_Cu') for i in range(1,9)],k.B_Cu] if t.IsOnLayer(l))
def hop(g,a,e):g[a].add(e);g[e].add(a)
def path_connected(g,s,d):
 todo=[s];seen=set()
 while todo:
  cur=todo.pop()
  if cur==d:return True
  if cur in seen:continue
  seen.add(cur);todo+=list(g[cur]-seen)
 return False
rows=[]
for tag,r,targets in [('SOC0','U1',[('13','E33'),('14','E34')]),('SOC1','U1',[('18','A28'),('19','B28')]),('SSD','J1',[('22','55'),('23','53')])]:
 out=[]
 for i,j in targets:
  p=u.FindPadByNumber(i);e=b.FindFootprintByReference(r).FindPadByNumber(j);name=p.GetNetname()
  assert e.GetNetname()==name
  graph=defaultdict(set);ell=0;via_count=0;bylayer=defaultdict(float)
  for t in b.GetTracks():
   if t.GetNetname()!=name:continue
   if isinstance(t,k.PCB_VIA):
    ls=layers(b,t);xy=point(t.GetPosition());via_count+=1
    for l in ls[1:]:hop(graph,(xy,ls[0]),(xy,l))
   else:
    l=t.GetLayer();hop(graph,(point(t.GetStart()),l),(point(t.GetEnd()),l))
    el=k.ToMM(t.GetLength());ell+=el;bylayer[b.GetLayerName(l)]+=el
  assert path_connected(graph,(point(p.GetPosition()),k.B_Cu),(point(e.GetPosition()),k.B_Cu)),name
  out.append(ell);rows.append([name,'U5.'+i,r+'.'+j,round(ell,5),via_count,'; '.join(f'{l}={v:.4f}' for l,v in sorted(bylayer.items()))])
 assert abs(out[0]-out[1])<.0005,(tag,out)
with (dest/'clock-paths.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['net','source','target','copper_centreline_mm','via_count','length_by_layer_mm']);w.writerows(rows)
x=ET.parse(dest/'A14-netlist.xml')
named={}
for n in x.findall('./nets/net'):
 nn=n.get('name')
 if not nn.startswith('unconnected-'):named[nn]=n.findall('node')
 for node in n.findall('node'):
  ref=node.get('ref');pin=node.get('pin');fp=b.FindFootprintByReference(ref);pads=[p for p in fp.Pads() if p.GetNumber()==pin]
  assert pads and all(p.GetNetname()==nn for p in pads),(nn,ref,pin)
rep=(dest/'A14-DRC.txt').read_text();assert '** Found 0 DRC violations **' in rep and '** Found 0 Footprint errors **' in rep
for nn in ['/CLK_1V8','/REF_25M','/CLK_FB','/CLK_DOMAIN_OK','/CLK_TDELAY','/CLK_SCL','/CLK_SDA','/CLK_SOC0_P','/CLK_SOC0_N','/CLK_SOC1_P','/CLK_SOC1_N','/CLK_SSD_P','/CLK_SSD_N','/SSD_3V3','/GND']:assert '['+nn+']' not in rep,nn
fa=cp/'Fab';drill={}
for p in sorted(fa.glob('*.drl')):
 txt=p.read_text();drill[p.name]=len(re.findall(r'^X[-\d.]+Y[-\d.]+',txt,re.M));assert 'M30' in txt
assert sorted(drill.values())==[8,8,40],drill
job=json.loads(next(fa.glob('*.gbrjob')).read_text());assert all((fa/v['Path']).exists() for v in job['FilesAttributes'])
copper=[v for v in job['FilesAttributes'] if 'Copper' in v['FileFunction']];assert len(copper)==10
btext=pb.read_text();ctext=(cp/'DATUM-08-TDR.kicad_pcb').read_text()
def stack(text):
 sub=text[text.index('(stackup'):];dep=0
 for i,l in enumerate(sub):
  dep+=(l=='(')-(l==')')
  if dep==0 and i>0:break
 return list(map(float,re.findall(r'\(thickness\s+([\d.]+)\)',sub[:i+1])))
bst=stack(btext);cs=stack(ctext);assert bst==cs and len(bst)==21 and abs(sum(bst)-.9)<1e-8
cc=Counter(t.GetViaType() for t in b.GetTracks() if isinstance(t,k.PCB_VIA))
print('Named nets / logical endpoints:',len(named),sum(map(len,named.values())))
print('Reference clock continuity / widths:');print(*rows,sep='\n')
print('Mainboard unconnected interconnects:',b.GetConnectivity().GetUnconnectedCount(False));print('Total tracks / vias:',sum(not isinstance(t,k.PCB_VIA) for t in b.GetTracks()),sum(cc.values()))
print('Mainboard laser / core buried / through vias:',cc[k.VIATYPE_MICROVIA],cc[k.VIATYPE_BLIND_BURIED],cc[k.VIATYPE_THROUGH])
print('Coupon unconnected:',c.GetConnectivity().GetUnconnectedCount(False),'copper layers:',len(copper),'drills:',drill)
print('Both native design stacks agree, copper + dielectric + mask:',round(sum(bst),3),'mm')
