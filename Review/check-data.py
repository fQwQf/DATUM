"""Rebuild signal connectivity from the saved board, including each side of every AC capacitor."""
from pathlib import Path
import csv, math, collections, json
import pcbnew as k
d=Path(__file__).resolve().parent;bp=next((d.parent/'A14').glob('*.kicad_pcb'));b=k.LoadBoard(str(bp))
table=list(csv.DictReader((d/'RK3588-M-key-pinmap.csv').open()));tx=[r for r in table if r['SoC_direction']=='OUT']
caps={r['M_key_signal']:'C'+str(10+i) for i,r in enumerate(tx)}
coords=lambda v:(round(v.x/20),round(v.y/20)) # match export points to 20 nm
items={f.GetReference():f for f in b.GetFootprints()};zones={z.GetLayer():z.GetFilledPolysList(z.GetLayer()) for z in b.Zones() if z.GetNetname()=='/GND'}
refs={k.F_Cu:[k.In1_Cu],k.B_Cu:[k.In8_Cu],k.In5_Cu:[k.In4_Cu,k.In6_Cu],k.In7_Cu:[k.In6_Cu,k.In8_Cu]}
v0=lambda p:k.VECTOR2I(int(p[0]),int(p[1]))
pt=lambda v:(v.x,v.y)
def traverse(name,source,end):
 parts=collections.defaultdict(list);by_layer=collections.defaultdict(float);via=[];edges=0;traces=[]
 def add(a,c):parts[a].append(c);parts[c].append(a)
 for t in b.GetTracks():
  if t.GetNetname()!=name:continue
  if isinstance(t,k.PCB_VIA):
   assert t.TopLayer()==k.F_Cu and t.BottomLayer()==k.B_Cu
   loc=coords(t.GetPosition());via.append(t);node=(loc,'barrel')
   # Only attach layers carrying same-net tracks at this via.
   used={tr.GetLayer() for tr in b.GetTracks() if not isinstance(tr,k.PCB_VIA) and tr.GetNetname()==name and loc in [coords(tr.GetStart()),coords(tr.GetEnd())]}
   for l in used:add(node,(loc,l));edges+=1
  else:
   a,c=coords(t.GetStart()),coords(t.GetEnd());l=t.GetLayer();add((a,l),(c,l));edges+=1;by_layer[b.GetLayerName(l)]+=k.ToMM(t.GetLength());traces.append(t)
 src=(coords(source.GetPosition()),k.B_Cu);dst=(coords(end.GetPosition()),k.B_Cu)
 assert source.GetNetname()==end.GetNetname()==name
 queue=[src];seen=set()
 while queue:
  n=queue.pop()
  if n in seen:continue
  seen.add(n);queue.extend(parts[n])
 assert dst in seen and seen==set(parts) and edges==len(seen)-1,name
 assert {x for x,v in parts.items() if len(v)==1}=={src,dst} and max(map(len,parts.values()))==2,name
 return by_layer,via,traces
summary=[];cover=[];raw={}
for r in table:
 sig=r['M_key_signal'];is_tx=sig in caps;cpu=items['U1'].FindPadByNumber(r['SoC_ball']);socket=items['J1'].FindPadByNumber(r['M_key_contact'])
 series=[('/SSD_'+sig,cpu,socket)]
 if is_tx:
  cap=items[caps[sig]];assert cap.GetValue()=='220nF';series=[('/HOST_SSD_'+sig,cpu,cap.FindPadByNumber('1')),('/SSD_'+sig,cap.FindPadByNumber('2'),socket)]
 lengths=collections.defaultdict(float);vias=[];tracks=[]
 for name,src,dst in series:
  l,v,t=traverse(name,src,dst);vias+=v;tracks+=t
  for ln,a in l.items():lengths[ln]+=a
 assert len(vias)==2
 raw[sig]=(lengths,vias);length=sum(lengths.values())
 summary.append([sig,r['SoC_ball'],caps.get(sig,''),r['M_key_contact'],round(length,5),len(vias),*['%.5f'%lengths.get(n,0) for n in ('B.Cu','F.Cu','In5.Cu','In7.Cu')]])
 # Integrate at <=0.10mm intervals on both sides. Distinguish the local signal via antipads.
 for layer,target in refs.items():
  these=[t for t in tracks if t.GetLayer()==layer]
  if not these:continue
  for plane in target:
   miss=total=far=0.;maxfar=0;defects=[];plane_poly=zones[plane]
   for t in these:
    a,c=pt(t.GetStart()),pt(t.GetEnd());ell=k.ToMM(t.GetLength());n=max(1,math.ceil(ell/.10))
    for i in range(n):
     f=(i+.5)/n;q=tuple(a[j]+(c[j]-a[j])*f for j in range(2));ds=ell/n;total+=ds
     if not plane_poly.Contains(v0(q),-1,0,True):
      miss+=ds
      if min(math.dist(q,pt(v.GetPosition())) for v in vias)>0.85e6:
       far+=ds;defects.append((round(q[0]/1e6,2),round(q[1]/1e6,2)))
   cover.append([sig,b.GetLayerName(layer),b.GetLayerName(plane),round(total,5),round(miss,5),round(far,5),str(defects[:8])])
for f,cols,rows in [('data-paths.csv',['signal','CPU_ball','AC_cap','M_key_pin','length_mm','vias','B_mm','F_mm','L6_mm','L8_mm'],summary),('reference-plane.csv',['signal','signal_layer','ground_layer','sampled_mm','absent_total_mm','absent_beyond_0p85mm_of_signal_vias_mm','example_coordinates_mm'],cover)]:
 with (d/f).open('w',newline='') as ff:w=csv.writer(ff);w.writerow(cols);w.writerows(rows)
for n in sorted({r['M_key_signal'][:3]+r['M_key_signal'][-1] for r in table}):
 p,nm=raw[n[:3]+'p'+n[-1]][0],raw[n[:3]+'n'+n[-1]][0]
 assert p.keys()==nm.keys() and abs(sum(p.values())-sum(nm.values()))<.05,n
 print(n,round(sum(p.values()),5),round(sum(nm.values()),5),'skew mm',round(sum(p.values())-sum(nm.values()),5))
print('All 16 conductors verified as single unbranched routes, including 8 series capacitors; two through transitions each.')
