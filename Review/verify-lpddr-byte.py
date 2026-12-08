"""Trace each B1 conductor from U1 ball to U2 ball on the native KiCad board."""
from pathlib import Path
import csv,re,math,collections
from xml.etree import ElementTree as ET
import pcbnew as k
root=Path(__file__).resolve().parent;p=next((root.parent/'A14').glob('*.kicad_pcb'));b=k.LoadBoard(str(p))
nets={n.get('name'):{(v.get('ref'),v.get('pin')) for v in n.findall('node')} for n in ET.parse(root/'A14-netlist.xml').findall('nets/net')}
def xy(v):return v.x,v.y
def write(fname,header,rows):
 with (root/fname).open('w') as f:
  w=csv.writer(f);w.writerow(header);w.writerows(rows)
layer_refs={'F.Cu':['In1.Cu'],'In5.Cu':['In4.Cu','In6.Cu'],'In7.Cu':['In6.Cu','In8.Cu']}
planes={b.GetLayerName(z.GetLayer()):z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if not z.GetIsRuleArea() and z.GetNetname()=='/GND'}
through=[xy(v.GetPosition()) for v in b.GetTracks() if isinstance(v,k.PCB_VIA) and v.GetNetname()=='/GND' and v.GetViaType()==k.VIATYPE_THROUGH]
delay={(r['layer'],r['mode']):float(r['delay_ps_per_mm']) for r in csv.DictReader((root/'DDR-B1-impedance.csv').open()) if r['scenario']=='nominal'}
stack=p.read_text().split('(stackup')[1].split('(copper_finish')[0];centres={};h=0
for l,th in re.findall(r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)',stack):
 thick=float(th);centres[l]=h+thick/2;h+=thick
allrows=[];refs=[];pairs=[];segments={}
for name in [f'DQ{i}' for i in range(8,16)]+['DM1','DQS1P','DQS1N','WCK1P','WCK1N']:
 n='/DDR_B_'+name;assert sorted(ref for ref,_ in nets[n])==['U1','U2']
 (r1,i1),(r2,i2)=sorted(nets[n]);balls=[xy(b.FindFootprintByReference(r).FindPadByNumber(i).GetPosition()) for r,i in [(r1,i1),(r2,i2)]]
 ts=[t for t in b.GetTracks() if t.GetNetname()==n];vs=[t for t in ts if isinstance(t,k.PCB_VIA)];ts=[t for t in ts if not isinstance(t,k.PCB_VIA)]; layers={b.GetLayerName(t.GetLayer()) for t in ts}
 assert len(layers)==1 and len(vs)==2 and {xy(t.GetPosition()) for t in vs}==set(balls)
 assert all(v.GetViaType()==k.VIATYPE_THROUGH and v.GetFrontWidth()==400000 and v.GetDrillValue()==200000 for v in vs)
 L=layers.pop();assert L in layer_refs;G=collections.defaultdict(list)
 for t in ts:
  a,c=xy(t.GetStart()),xy(t.GetEnd());G[a].append(c);G[c].append(a)
 assert {a for a,ls in G.items() if len(ls)==1}==set(balls) and max(map(len,G.values()))==2
 a=balls[0];route=[a]
 while a!=balls[1]:
  opts=[c for c in G[a] if c not in route];assert len(opts)==1
  a=opts[0];route.append(a)
 assert len(route)==len(G)==len(ts)+1
 segments[name]=list(zip(route,route[1:]));planar=sum(math.dist(a,c) for a,c in segments[name])/1e6
 mode='pair' if name[-1] in 'PN' else 'single';widths={t.GetWidth()/1e6 for t in ts};assert len(widths)==1
 depth=centres['B.Cu']-centres[L];stub=centres[L]-centres['F.Cu'];flight=planar*delay[L,mode]+2*depth*delay['In5.Cu','single']
 nearest=[min(math.dist(a,v) for v in through)/1e6 for a in balls]
 allrows.append([name,i1,i2,L,widths.pop(),len(vs),round(planar,6),round(2*depth,5),round(stub,5),round(flight,4),*[round(v,4) for v in nearest]])
 for rl in layer_refs[L]:
  missing=far=longest=run=0.
  for a,c in segments[name]:
   length=math.dist(a,c)/1e6;ns=max(1,math.ceil(length/.025))
   for i in range(ns):
    s=(i+.5)/ns;v=[round(v0+(v1-v0)*s) for v0,v1 in zip(a,c)]
    if not planes[rl].Contains(k.VECTOR2I(*v),-1,0,True):
     missing+=length/ns;run+=length/ns;longest=max(longest,run)
     if min(math.dist(v,ball) for ball in balls)>850000:far+=length/ns
    else:run=0
  refs.append([name,L,rl,round(planar,5),round(missing,5),round(far,5),round(longest,5)])
for n in ['DQS1','WCK1']:
 p0,n0=[next(r for r in allrows if r[0]==n+pol) for pol in 'PN'];assert p0[3:6]==n0[3:6]
 # Extract actual parallel run from endpoints using projection, including direction.
 hit=[]
 for a,c in segments[n+'P']:
  D=math.dist(a,c);ux=(c[0]-a[0])/D;uy=(c[1]-a[1])/D
  for x,y in segments[n+'N']:
   V=math.dist(x,y);cross=abs((y[0]-x[0])*uy-(y[1]-x[1])*ux)/V
   if cross>1e-4:continue
   u=(x[0]-a[0])*ux+(x[1]-a[1])*uy;v=(y[0]-a[0])*ux+(y[1]-a[1])*uy;overlap=min(D,max(u,v))-max(0,min(u,v));gap=abs((x[0]-a[0])*uy-(x[1]-a[1])*ux)/1e6-p0[4]
   if overlap>1e6 and abs(gap-.215)<.002:hit.append((overlap/1e6,gap))
 assert hit and abs(p0[6]-n0[6])<.025
 best=max(hit);pairs.append([n,p0[3],round(best[0],5),round(best[1],5),round(abs(p0[6]-n0[6]),6),round(abs(p0[9]-n0[9]),5)])
write('DDR-B1-flight.csv',['signal','U1_ball','U2_ball','copper_layer','width_mm','signal_vias','planar_mm','used_vertical_mm_both_vias','unused_barrel_per_end_mm','board_flight_ps','U1_nearest_GND_PTH_mm','U2_nearest_GND_PTH_mm'],allrows)
write('DDR-B1-reference.csv',['signal','layer','reference_GND','planar_mm','missing_projected_GND_mm','missing_beyond_0p85mm_mm','max_contiguous_void_mm'],refs)
write('DDR-B1-pairs.csv',['pair','layer','continuous_parallel_run_mm','edge_gap_mm','planar_skew_mm','model_skew_ps'],pairs)
print('13 paths; 26 native via-in-pad launches; 2 measured coupled trunks',pairs)
