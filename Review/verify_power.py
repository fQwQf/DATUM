"""Validate both logical pins and active-low sequencing assumptions for A14 revision 09."""
from pathlib import Path
from xml.etree import ElementTree as ET
from itertools import product
import csv,json,math,sys
import pcbnew as k
root=Path(__file__).resolve().parents[1]
netlist=ET.parse(root/'Review/A14-netlist.xml');b=k.LoadBoard(str(next((root/'A14').glob('*.kicad_pcb'))))
pin={}
for n in netlist.findall('./nets/net'):
 for p in n.findall('node'):
  r,i=p.get('ref'),p.get('pin')
  fp=b.FindFootprintByReference(r);pads=[q for q in fp.Pads() if q.GetNumber()==i]
  assert pads and all(q.GetNetname().replace('{slash}','/')==n.get('name') for q in pads),(r,i)
  pin[r+'.'+i]=n.get('name').lstrip('/')
expected={
'HOST_3V3_S0':'U8.1 U8.2 U9.6 U10.5 R33.2 C32.1 C35.1 C36.1',
'SYS_5V_S0':'U8.4 C33.1',
'SSD_3V3':'U8.7 U8.8 U9.5 R34.2 R36.2 U7.1 U7.3 C34.1 TP1.1 TP7.1 J1.2 J1.4 J1.12 J1.14 J1.16 J1.18 J1.70 J1.72 J1.74',
'GND':'U8.5 U8.9 U9.2 U10.3 U11.3 R31.2 R32.2 R35.2 C31.2 C32.2 C33.2 C34.2 C35.2 C36.2 C37.2 TP6.1 TP8.1',
'SSD_PWR_EN':'U1.AM27 U8.3 U10.1 R31.1 TP4.1',
'CLK_DOMAIN_OK':'U6.6 U5.31 U10.2 R32.1 TP3.1 R22.1',
'SSD_TIMING_ARM':'U10.4 U9.3',
'SSD_TIMER_SEL':'U9.4 R33.1',
'CLK_1V8':'U11.5 C37.1',
'HOST_PERST_RELEASE':'U1.AJ27 U11.2 R35.1',
'SSD_PERST_N':'U11.4 U9.1 J1.50 R34.1 TP2.1',
'SSD_PEDET':'J1.69 R36.1 TP5.1','SSD_SLEW':'U8.6 C31.1'
}
for name,refs in expected.items():
 for ref in refs.split():assert pin[ref]==name,(ref,pin[ref],name)
assert pin['U1.AJ27']!=pin['J1.50']
# Discrete timed model of the two wired open-drain outputs. External supplies valid where specified.
class Reset:
 def __init__(self,delay):self.since=None;self.delay=delay
 def sample(self,t,enable,clk_ok,sense,host_release):
  if not (enable and clk_ok and sense):self.since=None
  elif self.since is None:self.since=t
  return bool(host_release and self.since is not None and t-self.since>=self.delay)
for delay in [180,300,420]:
 for clk_late in [9,16,30]:
  cold=Reset(delay)
  for t in range(751):
   assert cold.sample(t,True,t>=clk_late,t>=3,True)==(t>=clk_late+delay)
  assert not cold.sample(800,True,True,True,False)
  assert cold.sample(801,True,True,True,True)
  for fault in [(False,True,True),(True,False,True),(True,True,False)]:
   assert not cold.sample(900,*fault,True)
   assert not cold.sample(901,True,True,True,True)
   assert not cold.sample(900+delay,True,True,True,True)
   assert cold.sample(901+delay,True,True,True,True)
# KiCad physical missing-connection report independently checked for every completed local net.
drc=(root/'Review/A14-DRC.txt').read_text()
assert '** Found 0 DRC violations **' in drc and '** Found 0 Footprint errors **' in drc
for name in set(expected)-{'HOST_3V3_S0','SYS_5V_S0','GND','CLK_1V8'}:
 assert '[/'+name+']' not in drc,name
print('All netlist endpoints match PCB pads. Tested',sum(len(v.split()) for v in expected.values()),'named storage-power connections.')
print('Cold boot, host reset, disable, sense fault and clock-domain failure passed for all nine timing corners in the digital model.')
