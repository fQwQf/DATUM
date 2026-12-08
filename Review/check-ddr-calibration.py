"""Verify native copper topology, route lengths and ball-to-resistor assignments (KiCad 9)."""
import math,csv,collections,statistics
from pathlib import Path
from xml.etree import ElementTree as ET
import pcbnew as k
root=Path(__file__).resolve().parent;board=k.LoadBoard(str(next((root.parent/'A14').glob('*.kicad_pcb'))))
netlist=ET.parse(root/'A14-netlist.xml')
nets={n.get('name'):{(v.get('ref'),v.get('pin')) for v in n.findall('node')} for n in netlist.findall('nets/net')}
fp={v.GetReference():v for v in board.GetFootprints()}
def pad(r,i):return fp[r].FindPadByNumber(i)
def xy(v):return v.x,v.y
def layers(n):
 return {k.B_Cu,k.In5_Cu,k.In7_Cu}&{t.GetLayer() for t in board.GetTracks() if not isinstance(t,k.PCB_VIA) and t.GetNetname()==n}
def graph(n):
 tracks=[t for t in board.GetTracks() if t.GetNetname()==n and not isinstance(t,k.PCB_VIA)]
 vias=[t for t in board.GetTracks() if t.GetNetname()==n and isinstance(t,k.PCB_VIA)]
 G=collections.defaultdict(dict); rr=1.724e-8*(1+.00393*65)
 def add(a,c,mm,ohm,kind):
  assert c not in G[a],(n,a,c);G[a][c]=G[c][a]=(mm,ohm,kind)
 points={xy(v) for t in tracks for v in [t.GetStart(),t.GetEnd()]}|{xy(v.GetPosition()) for v in vias}
 contacts={(r,i):(*xy(pad(r,i).GetPosition()),k.B_Cu) for r,i in nets[n]};points|={v[:2] for v in contacts.values()}
 for tr in tracks:
  layer=tr.GetLayer();seg=k.SEG(tr.GetStart(),tr.GetEnd());p0=xy(tr.GetStart())
  on=sorted((p for p in points if seg.Distance(k.VECTOR2I(*p))<=8),key=lambda p:math.dist(p0,p))
  for a,c in zip(on,on[1:]):
   mm=math.dist(a,c)/1e6;t=25e-6 if layer in [k.B_Cu,k.F_Cu] else 12e-6
   add((*a,layer),(*c,layer),mm,rr*mm/k.ToMM(tr.GetWidth())/t,board.GetLayerName(layer))
 vb=rr*.0009/(math.pi*(.00012**2-.0001**2))
 for v in vias:
  pos=xy(v.GetPosition());at={w[2] for w in G if w[:2]==pos}|{w[2] for w in contacts.values() if w[:2]==pos}
  assert len(at)==2 and v.GetViaType()==k.VIATYPE_THROUGH and v.GetDrillValue()==200000 and v.GetFrontWidth()==400000,(n,pos,at)
  a,c=at;add((*pos,a),(*pos,c),0,vb,'barrel')
 source=next(iter(contacts.values()));todo=[source];seen=set()
 while todo:
  a=todo.pop()
  if a in seen:continue
  seen.add(a);todo.extend(set(G[a])-seen)
 assert seen==set(G) and set(contacts.values())<=seen
 assert sum(len(v) for v in G.values())//2==len(G)-1,(n,'loop')
 leaves={v for v in G if len(G[v])==1}
 assert leaves<=set(contacts.values()),(n,'open stub',leaves-set(contacts.values()))
 return G,contacts
rows=[];ground={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in board.Zones() if z.GetNetname()=='/GND' and not z.GetIsRuleArea()}
for j,(r,i) in enumerate([('U2','H15'),('U3','H15'),('U1','W8'),('U1','H7'),('U1','G8'),('U1','F18'),('U1','T4')]):
 source=(r,i);expected_net=['/U2_ZQ','/U3_ZQ','/HOST_ZQ_A','/HOST_ZQ_B','/HOST_ZQ_C','/HOST_ZQ_D','/DDR_RESET_N'][j]
 n=pad(r,i).GetNetname();assert n==expected_net
 if j<6:
  resistor='R'+str(j+4);targets=[(resistor,'1')];rs=netlist.find("components/comp[@ref='"+resistor+"']")
  assert fp[resistor].GetValue()==rs.findtext('value')=='240R 1%'
  assert fp[resistor].GetFieldByName('MPN').GetText()==rs.findtext("fields/field[@name='MPN']")=='CRCW0402240RFKED'
  assert pad(resistor,'2').GetNetname()=='/DDR_VDDQ'
 else:targets=[('U2','H1'),('U3','H1')]
 assert nets[n]==set(targets+[source]);G,cc=graph(n)
 for target in targets:
  stack=[(cc[source],None,[])];paths=[]
  while stack:
   a,prev,entries=stack.pop()
   if a==cc[target]:paths.append(entries);continue
   for c,v in G[a].items():
    if c!=prev:stack.append((c,a,entries+[v]))
  assert len(paths)==1
  values=paths[0];length=sum(v[0] for v in values);res=sum(v[1] for v in values);barrels=sum(v[2]=='barrel' for v in values);ln='+'.join(sorted({v[2] for v in values if v[2]!='barrel'}))
  assert barrels==(0 if j<2 else 2)
  rows.append([n,'.'.join(source),'.'.join(target),round(length,5),ln,barrels,round(res*1000,3),round(100*res/240,5) if j<6 else ''])
with (root/'DDR-calibration-and-reset.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['net','source','end','planar_route_mm','copper_layers','through_transitions','copper_mOhm_85C_model','percent_of_240ohm']);w.writerows(rows)
for row in rows:print(row)
