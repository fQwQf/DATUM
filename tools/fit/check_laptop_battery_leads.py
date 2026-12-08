"""Check stock-battery harness envelopes against native CAD and KiCad placement."""
import ast
from math import dist, isfinite
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import manifold3d as mf
import pcbnew as k

from check_internals import ROOT, render
from check_zoned import clear


def check(work, model):
    lite = model == "A14"
    cad = ROOT / model / "cad"
    entry = cad / ("A14-lemur-fit.scad" if lite else "DATUM_P15_v44_CD8180.scad")
    probe = work / "part.scad"
    def part(expr):
        probe.write_text(f'use <{entry}>\nuse <{cad/"internal-fit.scad"}>\n$fn=36; {expr}')
        return render(work, probe)

    if lite:
        rear = 'pack_y("forward")+pack_d()'
        seated = part(f"lemur_lead({rear});")
        # Every arc sample moves linearly sideways with withdrawal. The plug
        # and the final straight move linearly as well, so this hull overbounds
        # all intermediate outer surfaces, including the space between bends.
        travel = part(f"hull() for(t=[0,5]) lemur_lead({rear},t);")
        probe.write_text(f'use <{entry}>\nfor(t=[0,2.5,5]) echo(lead_path({rear},t));')
        echoes = run(["openscad","-o",str(work/"path.csg"),str(probe)],
                     capture_output=True,text=True,check=True).stderr.splitlines()
        paths = [ast.literal_eval(line.split("ECHO: ",1)[1]) for line in echoes if line.startswith("ECHO: ")]
        lengths = [sum(dist(a,b) for a,b in zip(path,path[1:])) for path in paths]
        assert len(lengths)==3 and max(lengths)-min(lengths)<.01
        print(f"A14 path length at 0, 2.5, 5 mm withdrawal: {lengths}")
        obstacles = {key:part(f'trial_part("forward","{key}");')
                     for key in ("gauge","keyboard","backer","guides","service","speakers","other")}
        shells = [part(f'trial_shell("forward",{angle});') for angle in (0,105)]
        footprint = ROOT/"A14/pcb/A14-zoned-placement.kicad_pcb"
        origin = (30,202)
        target, dimensions = (154,145), (23,6)
    else:
        seated = part('p15_internal_fit("battery_interface");')
        travel = seated
        obstacles = {key:part(f'p15_internal_fit("{key}");')
                     for key in ("pack_gauge","board","ssds","speakers","ram","guides","keyboard_allowance")}
        shells = [render(work,entry,"SHOW_INTERNALS=false",f"LID_OPEN_ANGLE={angle}") for angle in (0,105)]
        pack = obstacles["pack_gauge"]
        projected = pack.project().offset(.10) ^ obstacles["keyboard_allowance"].project()
        _, ymin, _, ymax = projected.bounds()
        key_space = obstacles["keyboard_allowance"].bounding_box()[2]-pack.bounding_box()[5]
        print(f"P15 screened pack to keyboard: {key_space:.3f} mm over {ymax-ymin:.3f} mm at the edge")
        assert .08<ymax-ymin<.09 and key_space>=.50
        footprint = ROOT/"P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"
        origin = (37,222)
        target, dimensions = (216,113),(25,8)
        rear_stops=[s.bounding_box() for s in obstacles["guides"].decompose() if s.bounding_box()[1]>100]
        assert len(rear_stops)==2
        for centre,stop in zip((42.8,305.3), sorted(rear_stops)):
            assert stop[0]<centre-3.3 and stop[3]>centre+3.3
        ssd_left = min(p.bounding_box()[0] for p in obstacles["ssds"].decompose() if p.bounding_box()[0]>200)
        print(f"P15 right-side SSD clearance: {ssd_left-seated.bounding_box()[3]:.3f} mm")
        assert abs(ssd_left-seated.bounding_box()[3]-2.5)<.001
    for name,body in obstacles.items():
        clear(travel,body,f"{model} lead / {name}")
    top = seated.bounding_box()[5]
    column = seated.project().extrude(20-top).translate([0,0,top+.001])
    ceilings = []
    for angle,shell in zip((0,105),shells):
        clear(travel,shell,f"{model} lead / shell at {angle}")
        ceilings.append((column ^ shell).bounding_box()[2])
    key = obstacles["keyboard" if lite else "keyboard_allowance"]
    ceilings.append((column ^ key).bounding_box()[2])
    print(f"{model} conservative headroom over seated envelope: {min(ceilings)-top:.3f} mm")
    assert isfinite(min(ceilings)) and min(ceilings) > top
    board = k.LoadBoard(str(footprint))
    fp = board.FindFootprintByReference("J_BATT")
    assert not list(fp.Pads()), "Mechanical-only land reservation now has electrical pads"
    x,y = fp.GetPosition()
    assert (origin[0]+k.ToMM(x),origin[1]-k.ToMM(y))==target
    shape, = fp.GraphicalItems()
    assert (abs(k.ToMM(shape.GetEndX()-shape.GetStartX())),
            abs(k.ToMM(shape.GetEndY()-shape.GetStartY())))==dimensions
    # The socket body must occupy the board-side footprint throughout its height.
    z0,z1=(2.75,5.25) if lite else (4.2,7.45)
    w,h=dimensions
    socket=mf.Manifold.cube([w,h,z1-z0]).translate([target[0]-w/2,target[1]-h/2,z0])
    assert (socket-seated).volume()<.005


if __name__ == "__main__":
    with TemporaryDirectory() as d:
        for model in ("A14","P15"):
            check(Path(d),model)
