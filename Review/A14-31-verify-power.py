"""Check the populated regulator and PMIC nets against the linked schematic and native copper."""
from pathlib import Path
import csv
from xml.etree import ElementTree as ET
import runpy
r=Path(__file__).resolve().parent
ctx=runpy.run_path(str(r/'verify-ddr.py'))
b=ctx['b']
schematic=ET.parse(r/'A14-netlist.xml')
nets={n.get('name'):{(node.get('ref'),node.get('pin')) for node in n} for n in schematic.findall('nets/net')}
out=[]
for ref,pin in [('U20','21'),('U20','20'),('C214','2'),('C215','2'),('U20','44'),('U20','45'),('L200','2'),('U20','46'),('U20','12'),('U20','13'),('U20','11'),('U20','14'),('U20','69'),('U21','3'),('U21','8')]:
 pad=b.FindFootprintByReference(ref).FindPadByNumber(pin)
 nt=pad.GetNetname()
 found=ctx['physical'](pad)
 assert found==nets[nt],(nt,found^nets[nt])
 out.append([ref+'.'+pin,nt,len(found),' '.join(a+'.'+f for a,f in sorted(found))])
with (r/'A14-31-connected.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['start','net','connected_numbered_pads','reachable_nodes']);w.writerows(out)
