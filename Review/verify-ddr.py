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
 for t in b.GetTracks():
  if isinstance(t,k.PCB_VIA) or t.GetNetname()!=n:continue
  seg=k.SEG(t.GetStart(),t.GetEnd());a=pt(t.GetStart(),t.GetLayer())
  for v,point in list(pts.items()):
   if v[2]==t.GetLayer() and seg.Distance(point)<=8:join(a,v)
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

rails=sorted(n for n in nodes if n.startswith('/DDR_VDD'))
assert len(rails)==4
with (out/'DDR-physical-check.csv').open('w') as fd:
 w=csv.writer(fd);w.writerow(['net','U1_balls','U2_balls','U3_balls','calibration_resistor_terminals','capacitors','probe','connected_total'])
 for n in rails:
  expected=nodes[n];r,i=next(iter(expected));got=physical(pad(r,i));assert got==expected,(n,expected-got,got-expected)
  ref=[a for a,_ in got]
  w.writerow([n,*[ref.count(a) for a in ['U1','U2','U3']],sum(a.startswith('R') for a in ref),sum(a.startswith('C') for a in ref),next(a for a in ref if a.startswith('TP')),len(got)])
caps={r for n in rails for r,_ in nodes[n] if r.startswith('C')};assert len(caps)==34
known_ground=physical(pad('J1',1))
for r in caps:
 p=pad(r,2);assert key(p) in known_ground
 assert fs[r].GetFieldByName('MPN').GetText()==xc.find("components/comp[@ref='"+r+"']").findtext("fields/field[@name='MPN']")
for n in rails:
 i=int(next(r[2:] for r,_ in nodes[n] if r.startswith('TP')));assert ('TP'+str(i+1),'1') in known_ground
print('All four rails and all 34 capacitor grounds and four probe grounds are continuous.')
