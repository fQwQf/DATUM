"""Audit four LPDDR5 I/O supply branches on the editable board. Optional argv[1]: KiCad Gerber+drill export folder."""
from pathlib import Path
import csv,math,re,sys,runpy
base=runpy.run_path(str(Path(__file__).with_name('verify-ddr.py')))
b,k,r,pad,physical,nodes,fs,xc=[base[v] for v in ('b','k','out','pad','physical','nodes','fs','xc')]
tr=list(b.GetTracks())
def pt(vec):return (vec.x,vec.y)
def pos(obj):return pt(obj.GetPosition())
def terminals(t):return [pt(t.GetStart()),pt(t.GetEnd())]
def seek_track(n,layer,start):
 hits=[t for t in tr if t.GetNetname()==n and not isinstance(t,k.PCB_VIA) and t.GetLayer()==layer and start in terminals(t)]
 assert len(hits)==1,(n,layer,start,len(hits))
 t=hits[0];return t,next(q for q in terminals(t) if q!=start)
def findvia(n,q,layer_a,layer_b):
 hits=[t for t in tr if isinstance(t,k.PCB_VIA) and t.GetNetname()==n and pos(t)==q and {t.TopLayer(),t.BottomLayer()}=={layer_a,layer_b}]
 assert len(hits)==1,(n,q,layer_a,layer_b)
 return hits[0]
top,bot,L2,L9=k.F_Cu,k.B_Cu,k.In1_Cu,k.In8_Cu
sg=[('C110','L10','/DDR_VDDQ','TP15'),('C111','M13','/DDR_VDDQ','TP15'),('C112','N8','/DDR_VDD2H','TP17'),('C113','H13','/DDR_VDD2H','TP17')]
f=next((r.parent/'A14').glob('*.kicad_pcb'));stack=f.read_text().split('(stackup')[1].split('(copper_finish')[0];centre={};cu={};height=0
for label,thick in re.findall(r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)',stack):
 th=float(thick)
 if '.Cu' in label:centre[b.GetLayerID(label)]=height+th/2;cu[b.GetLayerID(label)]=th
 height+=th
rho=1.724e-5*(1+.00393*(85-20))
def drill_r(v):
 rad=v.GetDrillValue()/2e6;A=math.pi*((rad+.020)**2-rad**2)
 return rho*abs(centre[v.TopLayer()]-centre[v.BottomLayer()])/A
def trace_r(t):return rho*(t.GetLength()/1e6)/((t.GetWidth()/1e6)*cu[t.GetLayer()])
data=[];qa=[];hcheck=[];known_ground=physical(pad('J1',1))
for ref,ball,n,tp in sg:
 fp=fs[ref];a=pos(pad('U1',ball));c=pos(pad(ref,1));g=pos(pad(ref,2));assert ('U1',ball) in nodes[n] and (ref,'1') in physical(pad(tp,1)) and (ref,'2') in known_ground and physical(pad(tp,1))==nodes[n]
 assert fp.GetFieldByName('MPN').GetText()==xc.find("components/comp[@ref='"+ref+"']").findtext("fields/field[@name='MPN']")=='CL03A105MQ3CSNH'
 vias=[];tracks=[]
 if ball=='M13':
  import json
  design=json.loads((r/'PLL-branches.json').read_text())
  feed=pos(pad('U1','K14'))
  vias=[findvia(n,a,top,bot),findvia(n,feed,top,bot)]
  runs=[(b.GetLayerID(l),ps) for nn,l,ps,w in design['more'] if nn==n]+[(top,design['relocate'][ref]['path'])]
  assert len(runs)==2
  nm=lambda q:tuple(round(v*1e6) for v in q)
  assert nm(runs[0][1][0])==a and nm(runs[0][1][-1])==feed and nm(runs[1][1][0])==feed and math.dist(nm(runs[1][1][-1]),c)<3
  for layer,pts in runs:
   for x1,x2 in zip(pts,pts[1:]):
    ts=[t for t in tr if t.GetNetname()==n and not isinstance(t,k.PCB_VIA) and t.GetLayer()==layer and set(terminals(t))=={nm(x1),nm(x2)}]
    assert len(ts)==1;tracks.append(ts[0])
 else:
  q=a
  if ball!='N8':
   t,q=seek_track(n,bot,a);tracks.append(t)
  v1=findvia(n,q,L9,bot);t,e=seek_track(n,L9,q);tracks.append(t)
  v2=findvia(n,e,L2,L9);t,end=seek_track(n,L2,e);tracks.append(t);assert end==c
  vias=[v1,v2,findvia(n,c,top,L2)]
 gv=findvia('/GND',g,top,L2);rl=sum(map(trace_r,tracks));rv=sum(map(drill_r,vias))
 if ball=='M13':
  # Conducting portions are B to L4 at M13 and L4 to F at K14.
  rv=drill_r(vias[0])
 data.append([ref,ball,n,tp,len(nodes[n]),len(vias),round(sum(t.GetLength() for t in tracks)/1e6,6),round(rl*1000,4),round(rv*1000,4),round(1000*(rl+rv),4),round(1000*drill_r(gv),4)])
 for v in vias+[gv]:
  micro=v.GetViaType()==k.VIATYPE_MICROVIA;assert v.GetDrillValue()==k.FromMM(.10 if micro else .20) and v.GetFrontWidth()==k.FromMM(.30 if micro else .40);hcheck.append((ref,v))
 for t in tracks:qa.append((ref,t))
with (r/'DDR-IO-physical.csv').open('w') as fd:
 w=csv.writer(fd);w.writerow(['ref','ball','net','testpoint','reachable_pads','supply_vias','ball_to_cap_planar_mm','series_trace_mOhm_85C','series_barrel_mOhm_85C','ball_to_cap_series_mOhm_85C','cap_ground_to_L2_barrel_mOhm_85C']);w.writerows(data)
if len(sys.argv)>1:
 d=Path(sys.argv[1]);ext={top:'gtl',L2:'g1',L9:'g8',bot:'gbl',k.In3_Cu:'g3'}
 def artwork(suffix):
  lines=next(d.glob('*.'+suffix)).read_text().splitlines();seen={};flashes=set();net=None;last=None;ap=None;defs={}
  for ln in lines:
   if ln.startswith('%TO.N,'):net=ln[6:-2]
   elif ln=='%TD*%':net=None
   elif m:=re.fullmatch(r'%ADD(\d+)([^*]+)\*%',ln):defs[m[1]]=m[2]
   elif m:=re.fullmatch(r'D(\d+)\*',ln):ap=m[1]
   elif m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',ln):
    p=(int(m[1]),-int(m[2]))
    if m[3]=='1' and last is not None:seen[net,tuple(sorted([last,p]))]=defs[ap]
    if m[3]=='3':flashes.add(p)
    last=p
  return seen,flashes
 def holes(path):
  txt=path.read_text();defs=dict(re.findall(r'^T(\d+)C([\d.]+)',txt,re.M));rr={}
  for line in txt.splitlines():
   if m:=re.fullmatch(r'T(\d+)',line):tool=m[1]
   elif m:=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)',line):rr[round(float(m[1])*1000),round(-float(m[2])*1000)]=float(defs[tool])
  return rr
 layers={l:artwork(ex)[0] for l,ex in ext.items()};mask=artwork('gts')[1];paste=artwork('gtp')[1];checks=[]
 for ref,t in qa:
  xy=tuple(sorted(terminals(t)));ap=layers[t.GetLayer()][t.GetNetname(),xy];width=float(ap.split(',')[1]);assert abs(width-t.GetWidth()/1e6)<1e-6
  checks.append([ref,'trace',b.GetLayerName(t.GetLayer()),t.GetNetname(),width,*[round(x/1e6,6) for p in xy for x in p]])
 for ref,v in hcheck:
  suffix={(top,L2):'front-in1',(L2,L9):'in1-in8',(L9,bot):'in8-back',(top,bot):'3588'}[v.TopLayer(),v.BottomLayer()];q=pos(v);actual=holes(next(d.glob('*'+suffix+'.drl')))[tuple(round(t/1000) for t in q)];assert abs(actual-v.GetDrillValue()/1e6)<1e-6
  checks.append([ref,'drill',suffix,v.GetNetname(),actual,*[round(x/1e6,6) for x in q],'',''])
 for ref,_,_,_ in sg:
  for pd in fs[ref].Pads():
   q=pos(pd)
   if pd.GetNumber():assert q in mask
   else:assert q in paste
   checks.append([ref,'mask' if pd.GetNumber() else 'paste','F',pd.GetNetname(),'',*[round(x/1e6,6) for x in q],'',''])
 with (r/'DDR-core-added-strap.csv').open() as src:
  straps=list(csv.DictReader(src))
 for row in straps:
  ends=tuple(sorted(tuple(round(float(row[name])*1e6) for name in group) for group in [('x_start_mm','y_start_mm'),('x_end_mm','y_end_mm')]))
  assert abs(float(layers[top]['/VDD_DDR_S0',ends].split(',')[1])-float(row['width_mm']))<1e-6
 with (r/'DDR-IO-CAM.csv').open('w') as fd:
  w=csv.writer(fd);w.writerow(['ref','operation','layer_or_span','net','width_or_drill_mm','x1_mm','y1_mm','x2_mm','y2_mm']);w.writerows(checks)
print(data)
