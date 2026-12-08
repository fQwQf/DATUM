from pathlib import Path
import csv,pcbnew as k,tempfile,subprocess,xml.etree.ElementTree as E
r=Path(__file__).resolve().parent; q=r.parent/'A14-Power-RK806'
f=k.FootprintLoad(str(q/'DATUM28.pretty'),'RK806_QFN68_EP')
lands={pad.GetNumber():pad for pad in f.Pads() if pad.GetNumber()};assert len(lands)==69
pins=list(csv.DictReader((q/'RK806-pin-map.csv').open()));source=list(csv.DictReader((r/'A14-28-PMIC-land-check.csv').open()))
assert len(pins)==len(source)==69
for x,y in zip(pins,source):
 key=x['pin'];assert key==y['pin']
 p=lands[key]
 for native,sourcekey,expected in [(p.GetPosition().x,'DXF_rotated_x_mm','x_mm'),(p.GetPosition().y,'DXF_rotated_y_mm','y_mm'),(p.GetSize().x,'DXF_land_w_mm','land_w_mm'),(p.GetSize().y,'DXF_land_h_mm','land_h_mm')]:
  assert abs(native/1e6-float(x[expected]))<1e-5 and abs(native/1e6-float(y[sourcekey]))<.003
paste=[p for p in f.Pads() if not p.GetNumber()]
assert len(paste)==16 and all(p.IsOnLayer(k.F_Paste) and not p.IsOnLayer(k.F_Cu) for p in paste)
with tempfile.TemporaryDirectory() as temp:
 p=Path(temp)/'power.xml'
 subprocess.run(['kicad-cli','sch','export','netlist','--format','kicadxml','-o',p,q/'A14-RK806-DDR.kicad_sch'],check=True)
 doc=E.parse(p)
 actual={n.get('name'):{v.get('ref')+'.'+v.get('pin') for v in n.findall('node')} for n in doc.findall('nets/net')}
 expected={t['net']:set(t['verified_nodes'].split()) for t in csv.DictReader((q/'RK806-DDR-net-check.csv').open())};assert actual==expected
 lib=next(x for x in doc.findall('libparts/libpart') if x.get('part')=='Rockchip_RK806_1')
 syms={p.get('num'):p.get('name') for p in lib.findall('pins/pin')}
 assert syms=={v['pin']:v['datasheet_name'] for v in pins}
print('PMIC source pin table, 69 native symbol pins, 69 electrical lands, 16 stencil windows and the two converter branches match.')
