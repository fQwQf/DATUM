"""Generate the first-article cover and verify the exported STEP in FreeCAD 1.0. Dimensions in mm."""
from pathlib import Path
import FreeCAD as App
import Part
import json
import math

V = App.Vector
out = Path(__file__).resolve().parent

def profile(x, y, z, width, depth, radius):
    w, h, r = width, depth, radius
    xy = [(r,0),(w-r,0),(w,r),(w,h-r),(w-r,h),(r,h),(0,h-r),(0,r)]
    points = [V(x+a,y+b,z) for a,b in xy]
    d = r*(1-1/math.sqrt(2))
    midpoints = [(w-d,d),(w-d,h-d),(d,h-d),(d,d)]
    edges = []
    for i,(mx,my) in enumerate(midpoints):
        j = 2*i
        edges.append(Part.makeLine(points[j], points[j+1]))
        edges.append(Part.Arc(points[j+1],V(x+mx,y+my,z),points[(j+2)%8]).toShape())
    return Part.Wire(edges)

def pocket(x,y,z,w,h,r,depth):
    return Part.Face(profile(x,y,z,w,h,r)).extrude(V(0,0,depth))

def cylinder(x,y,z,diameter,depth):
    return Part.makeCylinder(diameter/2,depth,V(x,y,z))

blank = Part.makeLoft([
    profile(1.10,1.10,0,345.8,235.8,2.9),
    profile(1.10,1.10,.13,345.8,235.8,2.9),
    profile(.10,.10,1.01,347.8,237.8,3.9),
    profile(.10,.10,1.20,347.8,237.8,3.9)], True, True)
# Constant vertical wall through the shallow storage recess. The outside pad
# stays above the feet. Two-sided machining can cut the slopes in a first article.
def storage_form(x,z):
    a=profile(x+2,104,z,24,83.5,2.0)
    b=profile(x,102,z+.65,28,87.5,4.0)
    return Part.makeLoft([a,b],True,True)
for x in (88,232):
    blank=blank.fuse(storage_form(x,-.65)).removeSplitter()
    tool=storage_form(x,.55).fuse(pocket(x,102,1.20,28,87.5,4.0,.35))
    blank=blank.cut(tool).removeSplitter()
case = [(10,12),(338,12),(10,104),(338,104),(11,224),(337,224)]
board = [(95,206),(174,208),(253,206),(48,110),(200,108),(300,110),(19,122),(19,206),(329,122),(329,206)]
feet = [(x,y) for x in (24,283) for y in (10,222)]
slots = [(56+i*233.6/58,y) for i in range(59) for y in (175,193.5)]
def vent_length(x,y):
    near_seat = any(x-3.10 < px < x+5.50 for px in (95,174,253))
    return 9.0 if y > 190 and near_seat else 15.5

stages = [
    ('ThroughBores',[cylinder(x,y,-.1,2.7,1.5) for x,y in case]),
    ('OuterCounterbores',[cylinder(x,y,-.1,4.9,.82) for x,y in case]),
    ('FootPockets',[pocket(x-.1,y-.1,-.15,41.2,5.4,2.55,.52) for x,y in feet]),
    ('InnerBoardRelief',[cylinder(x,y,.75,4.35,.65) for x,y in board]),
    ('FinishedCover',[pocket(x,y,-.85,2.4,vent_length(x,y),1.15,2.3) for x,y in slots])]
doc = App.newDocument('DATUM_P15_D_Cover_05A')
last = doc.addObject('Part::Feature','PerimeterBlank')
last.Shape = blank
for name, cutters in stages:
    shape = last.Shape
    for cutter in cutters:
        shape = shape.cut(cutter)
    last.Visibility = False
    last = doc.addObject('Part::Feature',name)
    last.Shape = shape
    assert shape.isValid() and len(shape.Solids)==1, name
doc.recompute()
doc.saveAs(str(out/'P15-D-cover-05A.FCStd'))
step = out/'P15-D-cover-05A.step'
Part.export([last],str(step))
keeper = cylinder(0,0,0,4.5,.35).cut(cylinder(0,0,-.1,2.1,.55))
wdoc = App.newDocument('Washer')
wf = wdoc.addObject('Part::Feature','PA66_keeper')
wf.Shape = keeper
wdoc.recompute()
Part.export([wf],str(out/'P15-keeper-05A.step'))
ref = Part.read(str(step))
assert len(ref.Solids)==1 and ref.isValid() and abs(ref.Volume-last.Shape.Volume)<.01
def inside(x,y,z):
    return ref.isInside(V(x,y,z),1e-6,False)
for x,y in case:
    assert not inside(x,y,1.05) and not inside(x+2.1,y,.70) and inside(x+2.1,y,.75)
for x,y in board:
    assert inside(x,y,.72) and not inside(x,y,.80)
for x,y in feet:
    assert not inside(x+7,y+2,.34) and inside(x+7,y+2,.40)
for x,y in slots:
    assert not inside(x+1.2,y+7.75,.60)
    if vent_length(x,y)==9.0:
        assert inside(x+1.2,y+10,.60)
for x in (100,244):
    assert inside(x,150,-.60) and inside(x,150,.53) and not inside(x,150,.58)
    assert not inside(x,150,-.68)
bb = ref.BoundBox
report = dict(step_reimport_valid=True,solid_count=len(ref.Solids),
    size_mm=[round(n,6) for n in (bb.XLength,bb.YLength,bb.ZLength)],
    volume_mm3=round(ref.Volume,2),mass_g_at_density_2_70=round(ref.Volume*.0027,2),
    through_bores=len(case),outside_counterbores=len(case),inner_clearance_pockets=len(board),
    feet_pockets=len(feet),intake_slots=len(slots),ssd_recess_depth_mm=.65,ssd_nominal_component_clearance_mm=.48,nominal_desk_clearance_under_pads_mm=.55)
(out/'STEP-inspection.json').write_text(json.dumps(report,indent=2)+'\n')
