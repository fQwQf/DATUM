"""Read plotted copper, paste, drill and IPC-D-356 independently of the KiCad board."""
import re,sys
from pathlib import Path
from collections import defaultdict,Counter
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent
cam=base/'CAM'
def gerber(ext):
 p=next(cam.glob('*.'+ext));ap={};sel=None;last=None;net=None;fl=[];lines=[]
 for s in p.read_text().splitlines():
  a=re.fullmatch(r'%ADD(\d+)([A-Za-z]+),([-0-9.X]+)\*%',s)
  if a:ap[a[1]]=(a[2],tuple(float(x) for x in a[3].split('X')))
  a=re.fullmatch(r'D(\d+)\*',s)
  if a:sel=a[1]
  if s.startswith('%TO.N,'):net=s[6:-2]
  a=re.fullmatch(r'X(-?\d+)Y(-?\d+)D0([123])\*',s)
  if not a:continue
  pt=(int(a[1])/1e6,-int(a[2])/1e6)
  if a[3]=='3':fl.append((pt,ap[sel],net))
  if a[3]=='1':lines.append((last,pt,ap[sel],net))
  last=pt
 return fl,lines
paste,_=gerber('gtp');cu,tr=gerber('gtl');mask,_=gerber('gts');bottom,bt=gerber('gbl')
assert Counter(a for _,a,_ in paste)=={('R',(.25,.9)):40,('R',(.55,.9)):2,('R',(1.4,1.9)):2}
assert {p for p,_,_ in paste} <= {p for p,_,_ in cu} & {p for p,_,_ in mask}
ipc=next(cam.glob('*.d356')).read_text().splitlines()
for i in range(1,41):
 net=f'C{i:02}';xp=25+(i-20.5)*.5;xt=round(25+(i-20.5)*1.10,3)
 points=[(xp,22.),(xp,20.),(xt,5.),(xt,3.2)]
 hits=[(p,o) for p,o,n in cu if n==net]
 assert set(p for p,o in hits)==set([points[0],points[-1]])
 assert {frozenset((a,c)) for a,c,w,n in tr if n==net}=={frozenset((a,c)) for a,c in zip(points,points[1:])}
 assert len([s for s in ipc if re.match(r'327'+net+r'\s',s)])==2
g=[p for p,o,n in cu if n=='SHIELD'];assert len(g)==6
assert len([1 for _,_,_,n in bt if n=='SHIELD'])==1
dr=next(cam.glob('*.drl')).read_text();assert 'C0.800' in dr and len(re.findall(r'^X[-\d.]+Y[-\d.]+',dr,re.M))==2
print('PASS: paste 40 terminals + 4 shell feet, matching front copper and mask. 40 separate plated copper paths with 2 IPC-D-356 records each. 6 SHIELD lands, 1 backside bridge, 2 plated 0.80 mm holes.')
