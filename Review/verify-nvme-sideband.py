"""Check pad-to-copper connectivity and component assignment. KiCad 9 Python."""
from pathlib import Path
import csv,runpy,itertools,math
r=Path(__file__).resolve().parent;ctx=runpy.run_path(str(r/'verify-ddr.py'));b=ctx['b'];nodes=ctx['nodes'];phys=ctx['physical'];fs=ctx['fs'];xml=ctx['xc']
def pd(ref,p):return fs[ref].FindPadByNumber(str(p))
def pin_id(w):return tuple(w.split('.'))
def write(name,columns,rows):
 with (r/name).open('w') as f:
  writer=csv.writer(f);writer.writerow(columns);writer.writerows(rows)
expected={'HOST_CLKREQ_N':'U1.AL26 U12.2 R10.1','SSD_CLKREQ_N':'U12.3 J1.52 R12.1','HOST_WAKE_N':'U1.AJ26 U12.5 R11.1','SSD_WAKE_N':'U12.6 J1.54 R13.1',
 'SSD_PERST_N':'U12.1 U12.4 J1.50 U9.1 U11.4 R34.1 TP2.1','HOST_3V3_S0':'U1.AC26 U1.W26 U12.14 C7.1 C8.1 R10.2 R11.2','HOST_1V8_S0':'U1.AC25 U1.W25 C9.1','SSD_3V3':'R12.2 R13.2 U8.7 J1.74','GND':'U12.7 U12.8 U12.9 U12.10 U12.11 U12.12 U12.13 C7.2 C8.2 C9.2'}
rows=[]
for name,labels in expected.items():
 n='/'+name;ids={pin_id(t) for t in labels.split()};assert ids<=nodes[n],(n,ids-nodes[n])
 if name in ['HOST_CLKREQ_N','SSD_CLKREQ_N','HOST_WAKE_N','SSD_WAKE_N','SSD_PERST_N']:assert nodes[n]==ids
 got=phys(pd(*sorted(ids)[0]));assert ids<=got and got<=nodes[n],(n,ids-got,got-nodes[n]);assert all(pd(*t).GetNetname()==n for t in ids)
 rows.append([n,len(nodes[n]),len(got),' '.join(sorted('.'.join(v) for v in ids))])
write('NVMe-sideband-continuity.csv',['net','all_schematic_pins','native_component_size','required_pads_verified'],rows)
for ref,mpn in [('U12','TMUX1511PWR'),*[(f'R{i}','CRCW040210K0FKED') for i in range(10,14)],*[(f'C{i}','C0402C104K4RACTU') for i in [7,8,9]]]:
 comp=xml.find("components/comp[@ref='"+ref+"']");assert fs[ref].GetFieldByName('MPN').GetText()==comp.findtext("fields/field[@name='MPN']")==mpn
 if ref[0]=='R':assert fs[ref].GetValue()==comp.findtext('value')=='10k 1%'
# The model uses the monitored reset output as an input. It makes no timing assertion while a rail is ramping.
states=[]
for host,slot,reset,host_sink,card_sink in itertools.product([False,True],repeat=5):
 if (not slot or not host) and reset:continue
 if not host and host_sink or not slot and card_sink:continue
 closed=host and slot and reset
 hostline=('L' if host_sink or closed and card_sink else 'H') if host else 'unpowered'
 cardline=('L' if card_sink or closed and host_sink else 'H') if slot else 'unpowered'
 if closed:assert hostline==cardline
 if host and not closed and not host_sink:assert hostline=='H'
 if slot and not closed and not card_sink:assert cardline=='H'
 states.append([int(host),int(slot),int(reset),int(host_sink),int(card_sink),int(closed),hostline,cardline])
write('NVMe-sideband-states.csv',['valid_host','valid_slot','PERST_released','host_drives_low','card_drives_low','switch_conducts','host_pin','slot_pin'],states)
rise=[]
for cap in [25,50,100,150]:
 for which,rmax in [('both_enabled',5050),('host_isolated',10100),('slot_isolated',10100)]:
  tau=cap*1e-12*rmax;rise.append([cap,which,rmax,round(-math.log(.30)*tau*1e6,4),round(math.log(9)*tau*1e6,4)])
write('NVMe-sideband-rise.csv',['assumed_total_pF_including_switch','state','worst_R_ohm','zero_to_70pct_us','10_to_90pct_us'],rise)
print(len(rows),'physical networks,',len(states),'steady-state combinations; powered-off leakage and transient waveforms require bench verification.')
