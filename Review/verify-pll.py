"""Audit the load connection from each populated PLL capacitor to its assigned processor ball."""
from pathlib import Path
import csv, math, runpy, sys, json, re
r=Path(__file__).resolve().parent
v=runpy.run_path(str(r/'verify-ddr.py'))
b,k,pad,nodes,physical,fs,xc=[v[n] for n in ('b','k','pad','nodes','physical','fs','xc')]
def write(name,header,rows):
 with (r/name).open('w') as f:w=csv.writer(f);w.writerow(header);w.writerows(rows)
def xy(v):return (v.x,v.y)
def nm(q):return tuple(round(a*1e6) for a in q)
def seg(t):return tuple(sorted([xy(t.GetStart()),xy(t.GetEnd())]))
spec=json.loads((r/'PLL-branches.json').read_text());branches=spec['parts']
nets={'/PHY_PLL_DVDD':'/VDDA_DDR_PLL_S0','/PHY_PLL_1V8':'/VCCA_1V8_S0'}
refs={'N12':'C115','M12':'C114','K16':'C116','L15':'C117'}
ground=physical(pad('J1',1));phy={'N12':'M11','M12':'M11','K16':'L16','L15':'L16'}
layers=list(b.GetEnabledLayers().CuStack());spans={'thru':(0,9),'outer':(8,9),'bur':(1,8),'top':(0,1),'inner':(7,8)}
wk={};bars={};bylen={};counts=[];cam=[];geom=[]
stack=next((r.parent/'A14').glob('*.kicad_pcb')).read_text().split('(stackup')[1].split('(copper_finish')[0];h=0;z={};foil={}
for name,th in re.findall(r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)',stack):
 th=float(th)
 if '.Cu' in name:z[b.GetLayerID(name)]=h+th/2;foil[b.GetLayerID(name)]=th
 h+=th
for t in b.GetTracks():
 n=t.GetNetname()
 if isinstance(t,k.PCB_VIA):bars[n,xy(t.GetPosition()),t.TopLayer(),t.BottomLayer()]=t
 else:wk[n,t.GetLayer(),seg(t)]=t
def via(n,pair,q):
 top,bot=[layers[i] for i in spans[pair]]
 t=bars[n,nm(q),top,bot];rad=t.GetDrillValue()/2e6
 cam.append(('drill',n,b.GetLayerName(top)+' / '+b.GetLayerName(bot),t.GetDrillValue()/1e6,nm(q),None))
 return rho*abs(z[top]-z[bot])/(math.pi*((rad+.020)**2-rad**2))
def wire(n,lay,path):
 l=b.GetLayerID(lay);total=0;length=0
 for a,e in zip(path,path[1:]):
  if nm(a)==nm(e):continue
  key=tuple(sorted([nm(a),nm(e)]));t=wk[n,l,key];w=t.GetWidth()/1e6;mm=t.GetLength()/1e6;total+=rho*mm/(w*foil[l]);length+=mm;cam.append(('trace',n,lay,w,*key))
 return total,length
rho=1.724e-5*(1+.00393*(85-20))
for c in branches:
 ball=c['ball'];ref=refs[ball];n=nets[c['n']];p=pad(ref,1);g=pad(ref,2)
 assert (ref,'1') in physical(pad('U1',ball)) and ('U1',ball) in nodes[n]
 assert (ref,'2') in ground and ('U1',phy[ball]) in ground
 assert fs[ref].GetFieldByName('MPN').GetText()==xc.find("components/comp[@ref='"+ref+"']").findtext("fields/field[@name='MPN']")=='CL03A105MQ3CSNH'
 sums=[wire(n,lay,pts) for lay,pts in c['traces']];lr=sum(a for a,v in sums);rv=sum(via(n,ty,q) for ty,q in c['holes']);rg=via('/GND','top',c['cap']['g'])
 q=pad('U1',phy[ball]).GetPosition();assert ('/GND',xy(q),layers[8],layers[9]) in bars
 counts.append([ball,ref,n,len(physical(p)),sum(v for a,v in sums),len(c['holes']),lr*1e3,rv*1e3,(lr+rv)*1e3,rg*1e3,phy[ball],math.dist(xy(q),xy(g.GetPosition()))/1e6])
 for pd in fs[ref].Pads():cam.append(('mask' if pd.GetNumber() else 'paste',pd.GetNetname(),'F',0,xy(pd.GetPosition()),None))
for n,lay,path,w in spec['more']:wire(n,lay,path)
for ref,c in spec['relocate'].items():
 n=pad(ref,1).GetNetname();wire(n,'F.Cu',c['path']);via('/GND','top',c['cap']['g'])
 for pd in fs[ref].Pads():cam.append(('mask' if pd.GetNumber() else 'paste',pd.GetNetname(),'F',0,xy(pd.GetPosition()),None))
pr=spec['probe'];wire('/VDDA_DDR_PLL_S0',pr.get('layer','In3.Cu'),pr['path']);via('/VDDA_DDR_PLL_S0','thru',pr['q']);via('/GND','outer',pr['g'])
assert physical(pad('TP21',1))==nodes['/VDDA_DDR_PLL_S0']=={('U1','N12'),('U1','L15'),('TP21','1'),('C115','1'),('C117','1'),('C206','1'),('U20','12')}
assert ('TP22','1') in ground and math.isclose(math.dist(pr['g'],pr['q']),2.54)
for ref in ['TP21','TP22']:cam.append(('mask',pad(ref,1).GetNetname(),'B',0,xy(pad(ref,1).GetPosition()),None))
write('PLL-physical.csv',['ball','cap','net','physically_reachable_pads','planar_ball_to_cap_mm','power_vias','trace_mOhm_85C','barrel_mOhm_85C','series_mOhm_85C','ground_microvia_mOhm_85C','channel_ground_ball','ground_to_cap_planar_displacement_mm'],[[round(x,6) if isinstance(x,float) else x for x in row] for row in counts])
if len(sys.argv)>1:
 art=Path(sys.argv[1]);ext={'F.Cu':'gtl','B.Cu':'gbl','FMask':'gts','FPaste':'gtp','BMask':'gbs',**{'In'+str(i)+'.Cu':'g'+str(i) for i in range(1,9)}}
 from functools import lru_cache
 @lru_cache(None)
 def gerber(lay):
  f=next(art.glob('*.'+ext[lay]));defs={};tracks={};flashes=set();last=None;n=None
  for s in f.read_text().splitlines():
   if s.startswith('%TO.N,'):n=s[6:-2]
   elif s=='%TD*%':n=None
   elif m:=re.fullmatch(r'%ADD(\d+)([^*]+)\*%',s):defs[m[1]]=m[2]
   elif m:=re.fullmatch(r'D(\d+)\*',s):ap=m[1]
   elif m:=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',s):
    q=int(m[1]),-int(m[2])
    if m[3]=='1' and last:tracks[n,tuple(sorted([q,last]))]=defs[ap]
    if m[3]=='3':flashes.add(q)
    last=q
  return tracks,flashes
 dfiles={'F.Cu / B.Cu':'3588','F.Cu / In1.Cu':'front-in1','In1.Cu / In8.Cu':'in1-in8','In7.Cu / In8.Cu':'in7-in8','In8.Cu / B.Cu':'in8-back'}
 @lru_cache(None)
 def drills(lay):
  s=next(art.glob('*'+dfiles[lay]+'.drl')).read_text();defs=dict(re.findall(r'^T(\d+)C([\d.]+)',s,re.M));size={}
  for line in s.splitlines():
   if m:=re.fullmatch(r'T(\d+)',line):active=m[1]
   elif m:=re.fullmatch(r'X(-?[\d.]+)Y(-?[\d.]+)',line):size[round(float(m[1])*1000),round(-float(m[2])*1000)]=float(defs[active])
  return size
 for typ,n,l,w,a,e in cam:
  if typ=='trace':assert gerber(l)[0][n,tuple(sorted([a,e]))]==f'C,{w:.6f}'
  elif typ=='drill':assert abs(drills(l)[tuple(round(x/1000) for x in a)]-w)<.000001
  else:assert a in gerber(l+typ.title())[1]
  geom.append([typ,n,l,w,*[x/1e6 for x in a],*([x/1e6 for x in e] if e else [])])
 write('PLL-CAM.csv',['operation','net','layer_or_drill_span','width_or_drill_mm','x1_mm','y1_mm','x2_mm','y2_mm'],geom)
print(counts)
