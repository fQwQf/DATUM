"""Check open-bottom service paths, the joint, metal contacts and head stack in millimetres."""
import argparse
import json
from itertools import combinations
from pathlib import Path
import shutil
import subprocess
import tempfile

import manifold3d as mf
import numpy as np
import pcbnew

from check_internals import ROOT, render
from check_zoned import clear

MODELS = {
    "A14": ("A14-stock-retail.scad","A14-zoned-placement.kicad_pcb"),
    "P15": ("DATUM_P15_v44_CD8180.scad","DATUM_P15_v44_CD8180.kicad_pcb"),
}


def downward(body, distance):
    # Preserve holes and bays while sweeping each component vertically.
    return body.project().extrude(distance + body.bounding_box()[5]-body.bounding_box()[2]).translate(
        [0,0,body.bounding_box()[2]-distance])


def check_copper_rules(work, source, centre):
    # Exercise the rule as KiCad loads it, with actual copper on each outside layer.
    fixture = work/source.name
    board = pcbnew.LoadBoard(str(source))
    for ref, offset, layer in (("TEST1", 2, pcbnew.F_Cu), ("TEST2", -2, pcbnew.B_Cu),
                               ("CTRL", 4, pcbnew.F_Cu)):
        fp = pcbnew.FOOTPRINT(board)
        fp.SetReference(ref)
        fp.SetPosition(centre + pcbnew.VECTOR2I(pcbnew.FromMM(offset), 0))
        pad = pcbnew.PAD(fp)
        pad.SetAttribute(pcbnew.PAD_ATTRIB_SMD)
        pad.SetNumber("1")
        pad.SetSize(pcbnew.VECTOR2I(pcbnew.FromMM(.4), pcbnew.FromMM(.4)))
        pad.SetPosition(fp.GetPosition())
        layers = pcbnew.LSET()
        layers.AddLayer(layer)
        pad.SetLayerSet(layers)
        fp.Add(pad)
        board.Add(fp)
    pcbnew.SaveBoard(str(fixture), board)
    shutil.copy(source.with_suffix(".kicad_dru"), fixture.with_suffix(".kicad_dru"))
    report = work/"seat-drc.json"
    subprocess.run(["kicad-cli", "pcb", "drc", "--format", "json", "-o", str(report),
                    str(fixture)], check=True, capture_output=True)
    errors = [item["description"] for v in json.loads(report.read_text())["violations"]
              if v["type"] == "items_not_allowed" for item in v["items"]]
    assert len(errors) == 2 and all(any(ref in item for item in errors)
                                    for ref in ("TEST1", "TEST2")), errors


def check(work, model, flat=False):
    entry,pcb = MODELS[model]
    entry = ROOT/model/"cad"/entry
    mode = [f'FLAT_BASE={str(flat).lower()}'] if model=="A14" else []
    parts = {name:render(work,entry,*mode,f'SERVICE_PART="{name}"')
             for name in ("upper","lower","board","screws")}
    for name,p in parts.items():
        assert len(p.decompose()) == (4 if name=="screws" else 1), (model,name)
    for (n,a),(m,b) in combinations(parts.items(),2):
        clear(a,b,f"{model} {n}/{m}")
    a14 = model=="A14"
    def part(name):
        source = entry if a14 else entry.with_name('internal-fit.scad')
        call = f'retail_part({str(flat).lower()},"{name}")' if a14 else f'p15_internal_fit("{name}")'
        probe=work/"service.scad"
        probe.write_text(f'use <{source}>\n$fn=36; {call};\n')
        return render(work,probe)
    fixed=["pack","guides","speakers","backer","spreader"] if a14 else ["pack","guides","speakers","blowers","fins","cooler"]
    obstacles=mf.Manifold.batch_boolean([parts["upper"],*(part(n) for n in fixed)],mf.OpType.Add)
    for name in (["board","ssd","wifi","soc"] if a14 else ["board","ssds","wifi","soc","ram"]):
        body=parts["board"] if name=="board" else part(name)
        # RAM and radio retention must travel with the card/board when the cooler is released.
        for solid in body.decompose():
            clear(downward(solid,16),obstacles,f"{model} {name} removal")
    # The tongue must pass the upper case continuously, not just fit at both ends.
    # Sweep 0.8 mm of downward travel by convex dilation; further travel is below the seat.
    delta=mf.Manifold.cube([.00002,.00002,.8]).translate([-.00001,-.00001,-.8])
    clear(parts["lower"].minkowski_sum(delta),parts["upper"],model+" cover withdrawal")

    board = pcbnew.LoadBoard(str(ROOT/model/"pcb"/pcb))
    zones={z.GetZoneName():z for z in board.Zones()}
    xoff,yoff=(30,202) if a14 else (37,222)
    mounts = [fp for fp in board.GetFootprints() if fp.GetFPID().GetLibNickname()=="MountingHole"]
    assert {fp.GetReference() for fp in mounts} == {"H1","H2","H3","H4"}
    for fp in mounts:
        zone=zones[fp.GetReference()+" metal seat keepout"]
        assert zone.GetIsRuleArea() and zone.GetDoNotAllowTracks() and zone.GetDoNotAllowVias()
        assert not zone.GetDoNotAllowPads() and zone.GetDoNotAllowCopperPour()
        assert set(zone.GetLayerSet().Seq())=={pcbnew.F_Cu,pcbnew.B_Cu}
        centre=fp.GetPosition()
        outline=zone.Outline().Outline(0)
        pts=np.array([[pcbnew.ToMM(p.x-centre.x),pcbnew.ToMM(p.y-centre.y)] for p in outline.CPoints()])
        edges=np.roll(pts,-1,axis=0)-pts
        distances=abs(edges[:,0]*pts[:,1]-edges[:,1]*pts[:,0])/np.linalg.norm(edges,axis=1)
        assert distances.min() > 2.69999 and outline.PointInside(centre)
        x,y=xoff+pcbnew.ToMM(centre.x),yoff-pcbnew.ToMM(centre.y)
        # 5 mm OD straight driver to bearing face. Cover removed and drive screw out first.
        tool=mf.Manifold.cylinder(18,2.5,2.5,48).translate([x,y,parts["board"].bounding_box()[2]-18])
        clear(tool,obstacles,f"{model} driver {fp.GetReference()}")
        # Measure actual floor under *whole* head rather than only on the screw axis.
        column=mf.Manifold.cylinder(3,2.0,2.0,48).translate([x,y,0])
        floor=(column ^ parts["lower"]).bounding_box()[5]
        head=parts["screws"].bounding_box()[2]
        assert head-floor >= (.299 if a14 else .899)
        # Surrounding 2.20 .. 4.80 contact ring should support the board at each screw.
        seat_z=parts["board"].bounding_box()[5]
        ring=(mf.Manifold.cylinder(.03,2.38,2.38,48)-mf.Manifold.cylinder(.04,1.12,1.12,48)).translate([x,y,seat_z+.001])
        assert (ring-parts["upper"]).volume()<.001
    if not flat:
        centre = next(fp.GetPosition() for fp in mounts if fp.GetReference() == "H1")
        check_copper_rules(work, ROOT/model/"pcb"/pcb, centre)
    print(f"{model}{' flat' if flat else ''}: two connected case pieces, 4 screw/tool paths, "
          f"populated board extraction, 4 outer-layer copper clearances; head gap {head-floor:.3f}")
    return parts


def draw(data,path):
    from matplotlib import pyplot as plt
    from matplotlib.patches import Patch
    fig,axes=plt.subplots(2,1,figsize=(10,5.4),layout="constrained")
    colors={"upper":"#53666a","lower":"#92a0a6","board":"#357154","screws":"#ca865b"}
    for ax,(m,parts),y,limits in zip(axes,data.items(),[142,114],[(28,43),(1,56)]):
        for n,body in parts.items():
            # Slice at Y using rotation about X. Slice coordinates are X and Z.
            for loop in body.rotate([-90,0,0]).slice(-y).to_polygons():
                ax.fill(loop[:,0],loop[:,1],color=colors[n],ec="#415150",lw=.5)
        ax.set(xlim=limits,ylim=(-.5,9 if m=="A14" else 12.4),aspect="equal",
               title=f"{m}   |   Y = {y} mm",xlabel="X (mm)",ylabel="Z (mm)")
    fig.legend(handles=[Patch(color=c,label=n) for n,c in colors.items()],loc="outside lower center",ncol=4,frameon=False)
    fig.savefig(path,dpi=165)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing",type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        work=Path(temp)
        data={model:check(work,model) for model in MODELS}
        check(work,"A14",True)
        if args.drawing:
            draw(data,args.drawing)
