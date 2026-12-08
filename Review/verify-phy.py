"""Run with KiCad's pcbnew Python module. Verify native PCB copper membership, not just the pin list."""
import csv,math,re
from pathlib import Path
from xml.etree import ElementTree as ET
import pcbnew as k
root=Path(__file__).resolve().parents[1];out=root/'Review';b=k.LoadBoard(str(next((root/'A14').glob('*.kicad_pcb'))));xc=ET.parse(out/'A14-netlist.xml')
fs={q.GetReference():q for q in b.GetFootprints()};conn=b.GetConnectivity();nodes={n.get('name'):{(v.get('ref'),v.get('pin')) for v in n.findall('node')} for n in xc.findall('nets/net')}
def pad(ref,n):return fs[ref].FindPadByNumber(str(n))
def at(o):p=o.GetPosition();return p.x/1e6,p.y/1e6
def key(p):return p.GetParentFootprint().GetReference(),p.GetNumber()
from collections import defaultdict
from functools import lru_cache
@lru_cache(None)
def copper(n):
 graph=defaultdict(set); pts={}; pads={}; layers=[k.F_Cu,*[getattr(k,'In'+str(i)+'_Cu') for i in range(1,9)],k.B_Cu]
 def join(a,b):graph[a].add(b);graph[b].add(a)
 def pt(v,l):
  node=(int(v.x),int(v.y),l);pts[node]=v;return node
 for t in b.GetTracks():
  if t.GetNetname()!=n:continue
  if isinstance(t,k.PCB_VIA):
   via=('via',t.m_Uuid.AsString())
   for l in layers:
    if t.IsOnLayer(l):join(via,pt(t.GetPosition(),l))
  else:join(pt(t.GetStart(),t.GetLayer()),pt(t.GetEnd(),t.GetLayer()))
 for f in fs.values():
  for p in f.Pads():
   if p.GetNetname()!=n:continue
   pn=('pad',p.m_Uuid.AsString());pads[pn]=key(p)
   for v,point in pts.items():
    if p.IsOnLayer(v[2]) and p.HitTest(point,0):join(v,pn)
 for z in b.Zones():
  if z.GetNetname()!=n or z.GetIsRuleArea():continue
  l=z.GetLayer();pl=z.GetFilledPolysList(l)
  for i in range(pl.OutlineCount()):
   island=('zone',z.m_Uuid.AsString(),i)
   for v,point in pts.items():
    if v[2]==l and pl.Contains(point,i,0,True):join(v,island)
 return graph,pads
def physical(p):
 graph,pads=copper(p.GetNetname());start=('pad',p.m_Uuid.AsString());seen=set();todo=[start]
 while todo:
  pt=todo.pop()
  if pt in seen:continue
  seen.add(pt);todo.extend(graph[pt]-seen)
 return {pads[i] for i in seen if i in pads}
def zone(n):return next(z for z in b.Zones() if z.GetNetname()==n)
caps=['C'+str(i) for i in range(40,51)]
for n,balls,refs in [('/VDD_0V75_S0',['G24','H24'],['C40','C42','C44','C46','C48','C50']),('/VCCA_1V8_S0',['G23','H23','M12','K16'],['C41','C43','C45','C47','C49','C114','C116'])]:
 expected={('U1',i) for i in balls}|{(r,'1') for r in refs};assert nodes[n]==expected
 for r,i in expected:assert physical(pad(r,i))==expected and pad(r,i).GetNetname()==n,(r,i)
 z=zone(n);pl=z.GetFilledPolysList(z.GetLayer());assert pl.OutlineCount()==1
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA) and t.GetNetname()==n:
   import json
   extra=[tuple(round(v*1e6) for v in p) for rec in json.loads((out/'PLL-branches.json').read_text())['parts'] if rec['ball'] in ['M12','K16'] for kind,p in rec['holes']]
   if n!='/VCCA_1V8_S0' or tuple(t.GetPosition()) not in extra:assert pl.Contains(t.GetPosition(),-1,0,True)
   else:assert t.GetViaType()==k.VIATYPE_THROUGH
for r in caps+['R40','R41']:
 assert ('J1','1') in physical(pad(r,2)) and pad(r,2).GetNetname()=='/GND'
 cp=xc.find("components/comp[@ref='"+r+"']");mpn=cp.findtext("fields/field[@name='MPN']");assert mpn and mpn==fs[r].GetFieldByName('MPN').GetText(),r
via_rows=[]
for ball,r,gn in [('G23','C41','F23'),('G24','C40','G25'),('H23','C43','H22'),('H24','C42','J24')]:
 src=pad('U1',ball);start=at(src);vv=[t for t in b.GetTracks() if isinstance(t,k.PCB_VIA) and math.dist(start,at(t))<.0001]
 assert len(vv)==1 and vv[0].GetViaType()==k.VIATYPE_THROUGH and vv[0].GetDrillValue()==200000 and vv[0].GetFrontWidth()==400000
 dest=at(pad(r,1));via_rows.append([ball,r,*start,round(math.dist(start,dest),5),'PTH 0.4/0.2 to front pad'])
for ball,r in [('B34','R40'),('A33','R41')]:
 p=pad('U1',ball);n=p.GetNetname();assert physical(p)=={('U1',ball),(r,'1')}==nodes[n]
 ts=[t for t in b.GetTracks() if t.GetNetname()==n];assert all(not isinstance(t,k.PCB_VIA) and t.GetLayer()==k.B_Cu for t in ts)
 via_rows.append([ball,r,*at(p),round(sum(k.ToMM(t.GetLength()) for t in ts),5),'bottom-layer connection only'])
with (out/'phy-ball-to-passive.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['ball','part','pcb_x_mm','pcb_y_mm','trace_center_length_mm','connection']);w.writerows(via_rows)
print('All six ball assignments and complete local rail, reference-resistor and ground paths verified; all thirteen MPNs match.')
