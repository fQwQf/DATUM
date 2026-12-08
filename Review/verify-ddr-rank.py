"""Measure routed LPDDR5 rank selects in the native editable board; cross-check both package balls and actual copper."""
from pathlib import Path
from collections import defaultdict,Counter
from xml.etree import ElementTree as ET
import csv,math,re,itertools
import pcbnew as k
r=Path(__file__).resolve().parent;src=r.parent/'A14';fp=next(src.glob('*.kicad_pcb'));b=k.LoadBoard(str(fp))
def read(p):return list(csv.DictReader(p.open()))
def save(n,cols,rows):
 with (r/n).open('w') as f:w=csv.writer(f);w.writerow(cols);w.writerows(rows)
def pt(v):return v.x,v.y
def mm(p):return tuple(x/1e6 for x in p)
def seg(t):return pt(t.GetStart()),pt(t.GetEnd())
def intrack(t,q):return k.SEG(t.GetStart(),t.GetEnd()).Distance(k.VECTOR2I(*q))<=4
netlist=ET.parse(r/'A14-netlist.xml');nodes={n.get('name'):{(o.get('ref'),o.get('pin')) for o in n.findall('node')} for n in netlist.findall('nets/net')};data=read(src/'DDR-signal-paths.csv');clock={row['signal'][0]:float(row['board_flight_ps']) for row in read(r/'DDR-command-flight.csv') if row['signal'].endswith('CLKP')}
tracks=list(b.GetTracks());by=defaultdict(list)
for t in tracks:by[t.GetNetname()].append(t)
ground={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='/GND'}
st=fp.read_text().split('(stackup')[1].split('(copper_finish')[0];pos={};h=0
for layer,thick in re.findall(r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)',st):
 v=float(thick)
 if '.Cu' in layer:pos[b.GetLayerID(layer)]=h+v/2
 h+=v
planes={k.B_Cu:[k.In8_Cu],k.F_Cu:[k.In1_Cu],k.In5_Cu:[k.In4_Cu,k.In6_Cu],k.In7_Cu:[k.In6_Cu,k.In8_Cu]}
delay={b.GetLayerID(row['layer']):float(row['delay_ps_per_mm']) for row in read(r/'DDR-B1-impedance.csv') if row['scenario']=='nominal' and row['mode']=='single'}
vias_g=[v for v in tracks if isinstance(v,k.PCB_VIA) and v.GetNetname()=='/GND']
rows=[];rr=[];trans=[];pathdata=[];allvias=[];gaps=[];rne=[];elig=[]
for item in data:
 bank=item['bank'];pin=item['DRAM_pin'].split('_')[0]
 if not re.fullmatch('CS[01]',pin):continue
 n='/DDR_'+bank+'_'+pin;assert n in nodes;ports=[('U1',item['RK3588_ball']),(item['DRAM_ref'],item['DRAM_ball'])];assert set(ports)==nodes[n];elig.append(n)
 if not by[n]:continue
 pads=[b.FindFootprintByReference(f).FindPadByNumber(num) for f,num in ports];assert all(p.GetNetname()==n and p.IsOnLayer(k.B_Cu) for p in pads)
 ends=[(pt(p.GetPosition()),k.B_Cu) for p in pads];ms=[v for v in by[n] if isinstance(v,k.PCB_VIA)];ts=[v for v in by[n] if not isinstance(v,k.PCB_VIA)]
 keys=set(ends)
 for t in ts:
  keys.update((p,t.GetLayer()) for p in seg(t))
 for v in ms:
  p=pt(v.GetPosition())
  for t in ts:
   l=t.GetLayer()
   if v.IsOnLayer(l) and intrack(t,p):keys.add((p,l))
 links=defaultdict(list)
 def edge(a,c,label):
  if a==c:return
  links[a].append((c,label));links[c].append((a,label))
 planar=vertical=flight=0.;lens=Counter()
 for t in ts:
  l=t.GetLayer();a,e=seg(t);vls=sorted([x for x in keys if x[1]==l and intrack(t,x[0])],key=lambda x:math.dist(x[0],a))
  for x,y in zip(vls,vls[1:]):edge(x,y,'trace')
  ds=t.GetLength()/1e6;planar+=ds;lens[l]+=ds;flight+=ds*delay.get(l,5.95317 if l==k.B_Cu else 6.50236)
  pathdata.append([n,b.GetLayerName(l),round(t.GetWidth()/1e6,6),*mm(a),*mm(e)])
 for v in ms:
  p=pt(v.GetPosition());levels=sorted([l for xy,l in keys if xy==p and v.IsOnLayer(l)],key=pos.__getitem__);assert len(levels)==2,(n,p,levels)
  lo,hi=levels;depth=abs(pos[hi]-pos[lo]);vertical+=depth;flight+=depth*6.50236;edge((p,lo),(p,hi),'via')
  total=abs(pos[v.BottomLayer()]-pos[v.TopLayer()]);allvias.append([n,*mm(p),b.GetLayerName(v.TopLayer()),b.GetLayerName(v.BottomLayer()),v.GetFrontWidth()/1e6,v.GetDrillValue()/1e6])
  near=[(math.dist(p,pt(g.GetPosition()))/1e6,g) for g in vias_g if g.IsOnLayer(lo) and g.IsOnLayer(hi)];dist=min([x[0] for x in near],default=1000)
  trans.append([n,*mm(p),b.GetLayerName(lo),b.GetLayerName(hi),round(depth,5),round(total-depth,5),round(dist,5)])
 assert all(len(es)==(1 if q in ends else 2) for q,es in links.items()),(n,'branches',[(q,len(es)) for q,es in links.items() if len(es)>2])
 active=ends[0];last=None;seen=set()
 while active not in seen:
  seen.add(active);nexts=[q for q,tag in links[active] if q!=last]
  if not nexts:break
  last,active=active,nexts[0]
 assert active==ends[1] and len(seen)==len(links)
 for l,refs in planes.items():
  local=[t for t in ts if t.GetLayer()==l]
  for gl in refs if local else []:
   zone=ground[gl];missing=far=0
   for t in local:
    a,e=seg(t);length=t.GetLength()/1e6;N=max(1,math.ceil(length/.025))
    for i in range(N):
     f=(i+.5)/N;p=(round(a[0]+f*(e[0]-a[0])),round(a[1]+f*(e[1]-a[1])))
     if not zone.Contains(k.VECTOR2I(*p),-1,0,True):
      missing+=length/N
      if all(math.dist(p,pt(v.GetPosition()))>.85e6 for v in ms if v.IsOnLayer(l)):far+=length/N
   rr.append([n,b.GetLayerName(l),b.GetLayerName(gl),round(lens[l],5),round(missing,5),round(far,5)])
  if local and l!=k.B_Cu:assert all(abs(t.GetWidth()/1e6-{k.F_Cu:.137,k.In5_Cu:.120,k.In7_Cu:.124}[l])<1e-7 for t in local)
 rows.append([n,ports[0][1],ports[1][0],ports[1][1],len(ts),len(ms),round(planar,6),round(vertical,5),round(flight,4),clock[bank],round(flight-clock[bank],4),round(lens[k.In1_Cu]+lens[k.In8_Cu],5),'+'.join(b.GetLayerName(l) for l in planes if lens[l]>0)])
assert len(elig)==8 and rows
save('DDR-rank-checked.csv',['net','CPU_ball','DRAM','DRAM_ball','segments','vias','planar_mm','used_vertical_mm','estimated_board_ps','CK_ps','CS_minus_CK_ps','L2_L9_launch_trace_mm','trunk_layers'],rows)
save('DDR-rank-ground.csv',['net','trunk_layer','reference_layer','mm','missing_mm','missing_beyond_own_vias_0p85mm'],rr)
save('DDR-rank-transitions.csv',['net','x_mm','y_mm','used_top','used_bottom','vertical_mm','unused_barrel_mm_sum','nearest_GND_via_spanning_used_layers_mm'],trans)
save('DDR-rank-segments.csv',['net','layer','width_mm','x1','y1','x2','y2'],pathdata)
save('DDR-rank-vias.csv',['net','x_mm','y_mm','start','end','land_mm','hole_mm'],allvias)
print(len(rows),'of 8 rank-select nets; segments',len(pathdata),'vias',len(allvias),'max remote missing ground',max(row[-1] for row in rr))

# Preserve the common stackup comparison above and report the measured bottom linewidth adjustment separately.
surface={float(v['nominal_width_mm']):float(v['ps_per_mm']) for v in read(r/'DDR-CA-surface-model.csv') if v['case']=='nominal'}
corrections=Counter()
for n,layer,width,x1,y1,x2,y2 in pathdata:
 if layer=='B.Cu':
  corrections[n]+=math.dist((x1,y1),(x2,y2))*(surface[width]-5.95317)
save('DDR-rank-width-corrected-flight.csv',['net','common_model_CS_minus_CK_ps','in_plane_width_adjustment_ps','width_corrected_CS_minus_CK_ps'],
     [[row[0],row[10],round(corrections[row[0]],5),round(row[10]+corrections[row[0]],4)] for row in rows])
