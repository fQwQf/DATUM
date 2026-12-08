"""Check the RK3588 DDR PHY core branch against native KiCad copper and netlist."""
from pathlib import Path
import csv
import math
import runpy
context = runpy.run_path(str(Path(__file__).with_name('verify-ddr.py')))
b, k, out, pad, physical, nodes, fs, xc = [context[n] for n in ('b','k','out','pad','physical','nodes','fs','xc')]
name='/VDD_DDR_S0'
channels=[('N13','P12','P13','R12','T12','U11'),('L11','L12','L13','L14','L17','L18')]
expected={('U1',p) for group in channels for p in group}|{('C'+str(i),'1') for i in range(100,110)}|{('TP19','1')}
expected.update({('L200','2'),('R200','1'),('R201','1'),('C201','1'),('C202','1'),('C203','1'),('C204','1')})
assert physical(pad('TP19',1)) == nodes[name] == expected
ground=physical(pad('J1',1))
assert ('TP20','1') in ground and all(('C'+str(i),'2') in ground for i in range(100,110))
def dist(a,b):return math.hypot(a.x-b.x,a.y-b.y)/1e6
def vias(net):return [t for t in b.GetTracks() if isinstance(t,k.PCB_VIA) and t.GetNetname()==net]
supply=vias(name);gnd=vias('/GND')
with (out/'DDR-core-local-loops.csv').open('w') as f,(out.parent/'A14/DDR-core-BOM.csv').open('w') as bom:
 w=csv.writer(f);w.writerow(['ref','channel','side','closest_supply_via_to_pad1_mm','closest_ground_via_to_pad2_mm','pad1_to_nearest_same_channel_ball_mm','nearest_ball','ground_connected'])
 h=csv.writer(bom);h.writerow(['ref','value','MPN','footprint','side','pcb_x_mm','pcb_y_mm','KiCad_rotation_deg','channel'])
 for i in range(100,110):
  ref='C'+str(i);ch=int(i>=105);fp=fs[ref];a=pad(ref,1).GetPosition();q=pad(ref,2).GetPosition();l=fp.GetLayer()
  v=min((t for t in supply if t.IsOnLayer(l)),key=lambda t:dist(a,t.GetPosition()));g=min((t for t in gnd if t.IsOnLayer(l)),key=lambda t:dist(q,t.GetPosition()))
  gap=dist(a,v.GetPosition());ret=dist(q,g.GetPosition());closest=min(channels[ch],key=lambda ball:dist(a,pad('U1',ball).GetPosition()))
  if l==k.F_Cu:
   if ref in {'C103','C108'}:
    import json
    branch=json.loads((out/'PLL-branches.json').read_text())['relocate'][ref];path=branch['path']
    start=k.VECTOR2I(*(round(x*1e6) for x in path[0]));end=k.VECTOR2I(*(round(x*1e6) for x in path[-1]))
    assert (end-a).EuclideanNorm()<3 and any(t.GetPosition()==start and t.IsOnLayer(l) for t in supply)
    tracks={tuple(sorted([tuple(t.GetStart()),tuple(t.GetEnd())])) for t in b.GetTracks() if not isinstance(t,k.PCB_VIA) and t.GetLayer()==l and t.GetNetname()==name and t.GetWidth()==180000}
    for aa,bb in zip(path,path[1:]):
     assert tuple(sorted([tuple(round(i*1e6) for i in q0) for q0 in [aa,bb]])) in tracks
   else:assert gap<.00001
   assert ret<.00001 and g.TopLayer()==k.F_Cu and g.BottomLayer()==k.In1_Cu
  mpn=fp.GetFieldByName('MPN').GetText()
  assert mpn==xc.find("components/comp[@ref='"+ref+"']").findtext("fields/field[@name='MPN']")
  w.writerow([ref,ch,b.GetLayerName(l),round(gap,5),round(ret,5),round(dist(a,pad('U1',closest).GetPosition()),5),closest,'yes'])
  h.writerow([ref,fp.GetValue(),mpn,str(fp.GetFPIDAsString()),b.GetLayerName(l),round(fp.GetPosition().x/1e6,6),round(fp.GetPosition().y/1e6,6),fp.GetOrientationDegrees(),ch])
 for ref in ['TP19','TP20']:
  fp=fs[ref];p=fp.GetPosition();h.writerow([ref,fp.GetValue(),'bare copper',str(fp.GetFPIDAsString()),b.GetLayerName(fp.GetLayer()),round(p.x/1e6,6),round(p.y/1e6,6),fp.GetOrientationDegrees(),''])
print('12 RK3588 balls, ten two-terminal decouplers and two probes verified.')
