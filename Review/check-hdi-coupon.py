"""Inspect Kelvin probe connectivity and native-to-CAM equivalence of the DDR HDI coupon."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import re
import pcbnew as k

root=Path(__file__).resolve().parents[1]
q=root/'Prototype/DDR-HDI-22'
art=q/'Fab'
b=k.LoadBoard(str(next(q.glob('*.kicad_pcb'))))
assert 'Found 0 DRC violations' in (q/'DRC.txt').read_text() and b.GetConnectivity().GetUnconnectedCount(False)==0
edge_pts={tuple(v) for t in b.GetDrawings() if t.GetLayer()==k.Edge_Cuts for v in (t.GetStart(),t.GetEnd())}
assert b.GetCopperLayerCount()==10 and edge_pts=={(0,0),(41000000,0),(41000000,23000000),(0,23000000)}
helpers=(root/'Review/check-ddr-ca-cam.py').read_text()
utilities={'re':re,'art':art,'defaultdict':defaultdict}
exec(helpers[helpers.index('def gerber('):helpers.index('copper =')],utilities)
gerber=utilities['gerber']
holes=utilities['holes']
span={(k.In8_Cu,k.B_Cu):('in8-back',.100),(k.In7_Cu,k.In8_Cu):('in7-in8',.125),(k.In1_Cu,k.In8_Cu):('in1-in8',.200),(k.F_Cu,k.B_Cu):('HDI',.200)}
native_drills=defaultdict(dict)
for t in b.GetTracks():
 if isinstance(t,k.PCB_VIA):
  suffix,diam=span[t.TopLayer(),t.BottomLayer()]
  assert abs(t.GetDrillValue()/1e6-diam)<1e-8
  native_drills[suffix][tuple(round(v/1000) for v in t.GetPosition())]=diam
for suffix,wanted in native_drills.items():
 assert holes(next(art.glob('*'+suffix+'.drl')))==wanted
assert {key:len(v) for key,v in native_drills.items()}=={'HDI':5,'in8-back':48,'in7-in8':16,'in1-in8':16}

def group(edges,start):
 g=defaultdict(set)
 for a,c in edges:g[a].add(c);g[c].add(a)
 seen=set();stack=[start]
 while stack:
  q=stack.pop()
  if q not in seen:seen.add(q);stack.extend(g[q]-seen)
 return seen

layers={k.B_Cu:'gbl',k.In8_Cu:'g8',k.In7_Cu:'g7'}
metal={lay:gerber(suffix)[0] for lay,suffix in layers.items()}
mask=gerber('gbs')[1]
records=[]
for name in ['REF','OUT','CORE','HDI']:
 items=[t for t in b.GetTracks() if t.GetNetname()==name]
 traces=[t for t in items if not isinstance(t,k.PCB_VIA)]
 pads={fp.GetReference():fp.FindPadByNumber('1') for fp in b.GetFootprints() if fp.GetReference().startswith(name)}
 assert set(pads)=={name+s for s in ['F1','F2','S1','S2']}
 points={(tuple(pd.GetPosition()),k.B_Cu) for pd in pads.values()}
 lines=[];candidate=None;length=0
 for t in traces:
  lay=t.GetLayer();a=tuple(t.GetStart());c=tuple(t.GetEnd());edge=((a,lay),(c,lay));lines.append(edge);points.update(edge)
  assert metal[lay][name,tuple(sorted((a,c)))]==f'C,{t.GetWidth()/1e6:.6f}'
  if t.GetWidth()/1e6!=.28:length+=t.GetLength()/1e6
  if candidate is None and lay=={'REF':k.B_Cu,'OUT':k.In8_Cu,'CORE':k.In7_Cu,'HDI':k.In7_Cu}[name] and min(a[0],c[0])>15e6 and max(a[0],c[0])<22e6:candidate=edge
 assert abs(length-33)<.0001 and candidate
 for t in items:
  if not isinstance(t,k.PCB_VIA):continue
  pos=tuple(t.GetPosition());nodes=[p for p in points if p[0]==pos and t.IsOnLayer(p[1])]
  assert len(nodes)==2;lines.append(tuple(nodes))
 ends={ref:(tuple(pd.GetPosition()),k.B_Cu) for ref,pd in pads.items()}
 for pos,lay in ends.values():assert [s for _,s in mask[pos]]==['C,1.280000']
 assert set(ends.values())<=group(lines,ends[name+'F1'])
 cut=[line for line in lines if line!=candidate];left=group(cut,ends[name+'F1']);right=group(cut,ends[name+'F2'])
 assert not left&right and {r for r,pos in ends.items() if pos in left}=={name+'F1',name+'S1'} and {r for r,pos in ends.items() if pos in right}=={name+'F2',name+'S2'}
 records.append([name,round(length,5),len(traces),len(items)-len(traces),len(ends),len(left),len(right)])
with (q/'CAM-and-continuity.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['chain','sense_junction_length_mm','Gerber_segments','verified_drills','verified_mask_contacts','cut_left_graph_nodes','cut_right_graph_nodes']);w.writerows(records)
print(records)
