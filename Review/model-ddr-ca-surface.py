"""Bottom-layer CA tracks over adjacent ground. Use the same 2-D solver as the DDR byte study."""
from pathlib import Path
import csv, math, runpy
r=Path(__file__).resolve().parent
solver=runpy.run_path(str(r/'model-ddr-byte-impedance.py'))
cap=solver['cap'];c0=solver['C0']
with (r/'DDR-CA-segments.csv').open() as f:
 widths=sorted({float(v['width_mm']) for v in csv.DictReader(f) if v['layer']=='B.Cu'})
with (r/'DDR-CA-surface-model.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['nominal_width_mm','case','model_width_mm','relative_permittivity','grid_mm','single_ended_ohm','ps_per_mm'])
 for width in widths:
  for case,delta,dh,er,mesh in [('nominal',0,0,3.8,.00125),('low_Z',.005,-.003,3.95,.002),('high_Z',-.005,.003,3.65,.002)]:
   geom=(width+delta,.90,.025,.055+dh,.40)
   c=cap(*geom,er,True,mesh);air=cap(*geom,1,True,mesh)
   w.writerow([width,case,round(width+delta,6),er,mesh,round(1/(2*c0*math.sqrt(c*air)),3),round(math.sqrt(c/air)/c0*1e9,5)])
