"""Verify real Box LAN PCB geometry, boot approach, pack budget and service travel."""
import argparse
from itertools import combinations
from pathlib import Path
import sys
import tempfile

import manifold3d as mf
import numpy as np
import pcbnew as k

from check_internals import ROOT, render
from check_desktops import clear, matches
sys.path.insert(0,str(ROOT/"tools/fabrication"))
from export_box_lan import CARD, export_placement

ENTRY=ROOT/"Box/cad/dual-lan-fit.scad"


def pcb_solid(path,xoff,yoff,z,segments=40):
    board=k.LoadBoard(str(path))
    outline=k.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline) and outline.OutlineCount()==1
    xy=lambda p:[xoff+k.ToMM(p.x),yoff-k.ToMM(p.y)]
    profile=mf.CrossSection([[xy(v) for v in outline.Outline(0).CPoints()]],mf.FillRule.EvenOdd)
    thickness=k.ToMM(board.GetDesignSettings().GetBoardThickness())
    metal=profile.extrude(thickness).translate([0,0,z])
    for fp in board.GetFootprints():
        for pad in fp.Pads():
            d=k.ToMM(pad.GetDrillSize().x)
            if d:
                x,y=xy(pad.GetPosition())
                cut=mf.Manifold.cylinder(2.5,d/2,d/2,segments).translate([x,y,z-.1])
                metal-=cut
    assert metal.status()==mf.Error.NoError and metal.volume()>100 and len(metal.decompose())==1
    return metal,board


def travel(body,distance):
    delta=mf.Manifold.cube([.00002,.00002,distance]).translate([-.00001,-.00001,0])
    return body.minkowski_sum(delta)


def verify(work):
    names="base hood main card gauge flex jacks pegs tails plugs ssd wifi screws link".split()
    p={n:render(work,ENTRY,f'PART="{n}"') for n in names}
    for a,b in combinations(names,2):
        clear(p[a],p[b],a+" / "+b)
    for n in ("base","hood","main","card"):
        assert len(p[n].decompose())==1
    assert np.allclose((p["base"]+p["hood"]).bounding_box(),[0,0,0,118,82,18],atol=.015)
    card,card_board=pcb_solid(CARD,4,80,2.5)
    matches(card,p["card"],"I/O board outline/drills differ from CAD")
    for ref in ("J1","J2"):
        pads=list(card_board.FindFootprintByReference(ref).Pads())
        assert sorted(x.GetNumber() for x in pads)==sorted([str(i) for i in range(1,18)]+["SH","SH","",""])
    assert len(list(card_board.FindFootprintByReference("J3").Pads()))==44 and not list(card_board.GetTracks())
    plug=card_board.FindFootprintByReference("J3")
    trial=work/"Box-main-LAN-placement.kicad_pcb"
    export_placement(trial)
    main,pcb=pcb_solid(trial,4,78,7.1,48)
    socket=pcb.FindFootprintByReference("J_LAN_LINK")
    assert socket.GetLayer()==k.B_Cu and len(list(socket.Pads()))==40
    # Local board origins have a 2 mm Y offset; mating terminals are at
    # different distances from the centerline but on the same physical side.
    assert plug.GetPosition().x==socket.GetPosition().x
    assert plug.GetPosition().y-socket.GetPosition().y==k.FromMM(2)
    for pad in plug.Pads():
        tag=pad.GetNumber()
        if tag:
            other=socket.FindPadByNumber(("B" if tag[0]=="A" else "A")+tag[1:])
            assert pad.GetPosition().x==other.GetPosition().x
            assert (pad.GetPosition().y-plug.GetPosition().y)*(other.GetPosition().y-socket.GetPosition().y)>0
    matches(main,p["main"],"mainboard routed bay differs from CAD")
    for fp in pcb.GetFootprints():
        for shape in fp.GraphicalItems():
            if isinstance(shape,k.PCB_SHAPE) and shape.GetShape()==k.SHAPE_T_RECT and shape.GetLayer()==k.F_SilkS:
                box=shape.GetBoundingBox()
                x,y=k.ToMM(box.GetLeft()),k.ToMM(box.GetTop())
                shadow=mf.CrossSection.square([k.ToMM(box.GetWidth()),k.ToMM(box.GetHeight())]).translate([4+x,78-y-k.ToMM(box.GetHeight())])
                assert (shadow-main.project()).area()<.001,fp.GetReference()
    # Hood moves first. Existing side clips deflect; compare the moving shell
    # against all installed rigid electronics, not against their latched side tabs.
    components=mf.Manifold.batch_boolean([p[n] for n in names if n not in ("base","hood","plugs")],mf.OpType.Add)
    clear(travel(p["hood"],18),components,"hood lift")
    # Mainboard and the upper half of its connector unmate vertically.
    clear(travel(main,16),p["jacks"]+p["screws"]+p["base"]+p["card"],"mainboard extraction")
    clear(travel(card+p["jacks"]+p["tails"]+p["pegs"],16),p["base"]+p["gauge"],"unfastened LAN module extraction")
    aperture=render(work,ENTRY,'PART="openings"')
    clear(aperture,p["hood"]+p["base"],"manufacturer panel opening")
    spring=render(work,ENTRY,'PART="springs"')
    # The side fingers touch the split bezel plane. Measure positive-volume
    # compression only above the rigid housing, and check for any other hit.
    raw=spring^p["hood"]
    collision=raw.trim_by_plane([0,0,1],17.0)
    assert collision.volume()>1 and abs(raw.volume()-collision.volume())<.0001
    assert abs(collision.volume()-2*16*6*.112)<.02
    # Measure thickness inside each spring gauge, excluding the shared rear panel face.
    samples=[(raw ^ mf.Manifold.cube([14,5,12]).translate([x-7,74.5,7])) for x in (22,44)]
    depths=[sample.bounding_box()[5]-sample.bounding_box()[2] for sample in samples]
    assert abs(depths[0]-depths[1])<.0001 and all(abs(sample.volume()-70*d)<.001 for sample,d in zip(samples,depths))
    deflection=depths[0]
    assert .10<deflection<.13,deflection
    metrics={
        "pack to main, above screened life/assembly envelope, before running allowance":7.1-p["gauge"].bounding_box()[5]+.5,
        "pack to front edge of LAN card":card.bounding_box()[1]-p["gauge"].bounding_box()[4],
        "rigid jack top to inner bezel":15.78-p["jacks"].bounding_box()[5],
        "free top finger interference at worst stack":deflection,
        "clear between bare plug approaches":22-11.8,
        "mezzanine stack":7.1-card.bounding_box()[5],
        "floor under peg pocket":4.1-.13*25.4-.22,
    }
    for name,v in metrics.items():print(f"{name}: {v:.3f} mm")
    return p,aperture,collision


def draw(data,path):
    from matplotlib import pyplot as plt
    from matplotlib.path import Path as PlotPath
    from matplotlib.patches import PathPatch,Patch
    parts,aperture,collision=data
    colors={"gauge":"#9cba82","card":"#388574","main":"#d5e1df","jacks":"#81949e","base":"#c9c6bf",
            "hood":"#475862","link":"#a45e43","screws":"#b39959","flex":"#c79258","collision":"#d84b46"}
    def paint(ax,section,col):
        paths=[]
        for loop in section.to_polygons():
            pts=list(loop)+[loop[0]]
            paths.append(PlotPath(pts,[1]+[2]*(len(pts)-2)+[79]))
        if paths:
            ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths),facecolor=col,edgecolor="#4b5554",lw=.5))
    fig,(ax,cut)=plt.subplots(2,1,figsize=(9,6.7),gridspec_kw={"height_ratios":[2.7,1]},layout="constrained")
    for n in ("main","gauge","flex","card","jacks","screws","link"):
        paint(ax,parts[n].project(),colors[n])
    ax.set(xlim=(0,118),ylim=(0,84),aspect="equal",title="Box  /  rear LAN fit study",xlabel="X (mm)",ylabel="Front to rear (mm)")
    for n in ("base","hood","gauge","card","jacks","main","collision"):
        body=collision if n=="collision" else parts[n]
        # (X,Y,Z) -> (Y,Z,X), allowing a true YZ slice at X=22.
        section=body.rotate([0,0,-90]).rotate([-90,0,0]).slice(22)
        paint(cut,section,colors[n])
    cut.set(xlim=(0,83),ylim=(0,19),aspect="equal",title="Through left port axis  /  X = 22 mm",xlabel="Y (mm)",ylabel="Z (mm)")
    labels={"main":"Mainboard","gauge":"Battery allowance","card":"LAN board","jacks":"Jack envelope","link":"Board link","collision":"Free spring overlap"}
    fig.legend(handles=[Patch(facecolor=colors[n],label=t) for n,t in labels.items()],loc="outside lower center",ncol=3,frameon=False)
    fig.savefig(path,dpi=155)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--drawing",type=Path)
    args=ap.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        result=verify(Path(folder))
        if args.drawing:draw(result,args.drawing)
