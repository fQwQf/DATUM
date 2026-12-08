from pathlib import Path
import csv,json,re,struct,subprocess,sys
root=Path(__file__).resolve().parents[1];review=root/'Review'
def rows(n):
    with (review/('A14-25-'+n+'.csv')).open() as f:return list(csv.DictReader(f))
hinge=rows('hinge-sweep')
assert len(hinge)==181 and [int(z['angle_deg']) for z in hinge]==list(range(181))
assert sum(int(z['cross_body_pairs']) for z in hinge)==78373 and not any(int(z['intersecting_pairs']) for z in hinge)
for name,col in [('service-sweeps','overlap_mm3'),('release','overlap_mm3'),('display-service','intersection_mm3'),('rf-service','intersection_mm3'),('display-lever-space','intersection_mm3')]:
    data=rows(name);assert data and max(float(z[col]) for z in data)<1e-5,name
assert all(float(z['positive_stop_overlap_mm3'])>1e-5 for z in rows('retention'))
assert all(float(z['difference_percent_of_STEP'])<.4 for z in rows('saddle-STEP'))
assert len(rows('assembly-STEP'))==71 and sum(int(z['solid_count']) for z in rows('assembly-STEP'))==382
glb=(root/'Mechanical/A14-25-105deg.glb').read_bytes()
magic,version,length=struct.unpack('<4sII',glb[:12]);assert magic==b'glTF' and version==2 and length==len(glb)
n,kind=struct.unpack('<I4s',glb[12:20]);scene=json.loads(glb[20:20+n]);assert kind==b'JSON' and len(scene['meshes'])>=70
board=root/'Prototype/A14-Display-25'
assert 'Found 0 DRC violations' in (board/'drc.rpt').read_text() and 'Found 0 unconnected pads' in (board/'drc.rpt').read_text()
subprocess.run([sys.executable,str(board/'check_cam.py')],check=True)
drc=(review/'A14-DRC.txt').read_text();assert 'Found 0 DRC violations' in drc and 'Found 104 unconnected pads' in drc
assert 'Errors 13  Warnings 1' in (review/'A14-ERC.txt').read_text()
print('PASS: 181 hinge positions, service evaluations, positive controls, 71 STEP groups, valid GLB container and 40 independent coupon paths. Mainboard status retained.')
