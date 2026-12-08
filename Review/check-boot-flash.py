"""Run in the current release with the KiCad 9 Python interpreter."""
from pathlib import Path
from collections import defaultdict
from xml.etree import ElementTree as ET
import csv,heapq,math,runpy
import pcbnew as k
rv=Path(__file__).resolve().parent;root=rv.parent
# Reuse the release's independent copper/filled-zone graph for supply membership.
ddr=runpy.run_path(str(rv/'verify-ddr.py'));physical=ddr['physical'];b=ddr['b'];nets=ddr['nodes'];fs=ddr['fs'];xml=ddr['xc']
def pad(ref,p):return fs[ref].FindPadByNumber(str(p))
def pos(v):return (round(v.x/10)*10,round(v.y/10)*10)
def graph(net):
 tracks=[t for t in b.GetTracks() if t.GetNetname()==net and not isinstance(t,k.PCB_VIA)]
 vias=[v for v in b.GetTracks() if v.GetNetname()==net and isinstance(v,k.PCB_VIA)]
 pts={pos(v) for t in tracks for v in [t.GetStart(),t.GetEnd()]}|{pos(t.GetPosition()) for t in vias}
 contacts={(r,i):(*pos(pad(r,i).GetPosition()),k.B_Cu) for r,i in nets[net]}
 pts|={key[:2] for key in contacts.values()};g=defaultdict(dict)
 def join(a,c,edge):
  assert a!=c
  assert c not in g[a] or g[a][c]==edge,(net,a,c)
  g[a][c]=g[c][a]=edge
 for t in tracks:
  lay=t.GetLayer();seg=k.SEG(t.GetStart(),t.GetEnd());s0=pos(t.GetStart())
  keys=sorted((v for v in pts if seg.Distance(k.VECTOR2I(*v))<12),key=lambda v:math.dist(v,s0))
  for a,c in zip(keys,keys[1:]):join((*a,lay),(*c,lay),(math.dist(a,c)/1e6,b.GetLayerName(lay)))
 for v in vias:
  q=pos(v.GetPosition());lay={a[2] for a in g if a[:2]==q and isinstance(a[2],int) and v.IsOnLayer(a[2])}|{a[2] for a in contacts.values() if a[:2]==q and v.IsOnLayer(a[2])}
  barrel=(*q,v.m_Uuid.AsString())
  for l in lay:join((*q,l),barrel,(0,'via'))
 return g,contacts
def route(g,src,dst):
 seq=0;queue=[(0,seq,src,[])];seen=set()
 while queue:
  length,_,n,path=heapq.heappop(queue)
  if n==dst:return path
  if n in seen:continue
  seen.add(n)
  for q,edge in g[n].items():
   if q not in seen:
    seq+=1;heapq.heappush(queue,(length+edge[0],seq,q,path+[edge]))
 raise AssertionError(('no path',src,dst))
rows=[]
for n,i,j,r in [('CLK','AH30','6',None),('CS_N','AH26','1','R3'),('IO0','AA29','5',None),('IO1','AA30','2',None),('IO2','AD27','3','R1'),('IO3','AE27','7','R2')]:
 net='/BOOT_'+n;expected={('U1',i),('U4',j)}|({(r,'1')} if r else set());assert nets[net]==physical(pad('U1',i))==expected
 g,cs=graph(net);assert sum(map(len,g.values()))//2==len(g)-1 and {v for v in g if len(g[v])==1}<=set(cs.values()),(n,'cycle or dangling edge')
 path=route(g,cs['U1',i],cs['U4',j]);used=[v for v in path if v[1]!='via'];assert len(path)-len(used)==4
 length=sum(v[0] for v in used);layers='/'.join(dict.fromkeys(v[1] for v in used));rows.append([net,'U1.'+i,'U4.'+j,round(length,4),layers,2,r or ''])
for n,i,near,far in [('/HOST_3V3_S0','W26','C5','C3'),('/HOST_1V8_S0','W25','C6','C4')]:
 assert physical(pad('U1',i))==nets[n],(n,nets[n]-physical(pad('U1',i)))
 g,cs=graph(n)
 for target in [near,far]:
  path=route(g,cs['U1',i],cs[target,'1']);wires=[x for x in path if x[1]!='via'];length=sum(v[0] for v in wires);rows.append([n,'U1.'+i,target+'.1',round(length,4),'/'.join(dict.fromkeys(v[1] for v in wires)),(len(path)-len(wires))//2,''])
  if target==near:assert length<11
main='/HOST_3V3_S0';assert {('U4','8'),('R1','2'),('R2','2'),('R3','2'),('C1','1'),('C2','1'),('C3','1'),('C5','1'),('U1','W26')}<=nets[main]
assert all(n!='/FLASH_3V3_S3' for n in nets)
ground=physical(pad('J1','1'));assert {('U4','4'),*{('C'+str(i),'2') for i in range(1,7)}}<=ground
for ref in ['U4','R1','R2','R3','C1','C2','C3','C4','C5','C6']:
 part=xml.find(f'components/comp[@ref="{ref}"]');assert fs[ref].GetFieldByName('MPN').GetText()==part.findtext("fields/field[@name='MPN']")
with (rv/'boot-copper.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['net','from','to','actual_centreline_mm','layers_from_source','via_transitions','pullup']);w.writerows(rows)
for row in rows:print(row)
