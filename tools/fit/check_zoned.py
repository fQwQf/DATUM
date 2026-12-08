"""Measure the two A14 battery development assemblies. See docs/engineering/a14-zoned.md."""
from itertools import combinations
from pathlib import Path
import tempfile

import manifold3d as mf
import numpy as np
import pcbnew

from board_mounts import with_mount_holes
from check_internals import ROOT, TOL_MM3, render

CAD = ROOT / "A14/cad"
NAMES = "cells bms carrier speakers backer board ssd spreader soc tim contacts wifi".split()


def clear(a, b, label):
    volume = (a ^ b).volume()
    if volume > TOL_MM3:
        raise ValueError(f"{label}: {volume:.4f} mm³")


def same(a, b, label):
    if (a-b).volume() + (b-a).volume() > TOL_MM3:
        raise ValueError(label)


def board_check(shape, ssd):
    pcb = pcbnew.LoadBoard(str(ROOT/"A14/pcb/A14-zoned-placement.kicad_pcb"))
    polys = pcbnew.SHAPE_POLY_SET()
    assert pcb.GetBoardPolygonOutlines(polys) and polys.OutlineCount() == 1
    def xy(p):
        return (30+pcbnew.ToMM(p.x), 202-pcbnew.ToMM(p.y))
    profile = mf.CrossSection([np.array([xy(p) for p in polys.Outline(0).CPoints()])], mf.FillRule.EvenOdd)
    profile=with_mount_holes(pcb,profile,xy)
    assert (profile-shape.project()).area()+(shape.project()-profile).area() < .02
    rects = []
    for fp in pcb.GetFootprints():
        if fp.GetFPID().GetLibNickname()=="MountingHole":
            continue
        rect, = list(fp.GraphicalItems())
        box = rect.GetBoundingBox()
        x,y = xy(box.GetOrigin())
        w,h = pcbnew.ToMM(box.GetWidth()),pcbnew.ToMM(box.GetHeight())
        area = mf.CrossSection.square([w,h]).translate([x,y-h])
        assert (area-profile).area()<.01, fp.GetReference()
        if fp.GetReference()=="J_NVME1":
            assert (ssd.project()-area).area()<.01
            assert np.allclose(xy(fp.GetPosition()), [228,152])
        rects.append((fp.GetReference(),area))
    for (n,a),(m,b) in combinations(rects,2):
        assert (a ^ b).area()<.01,(n,m)
    assert len(rects)==9
    print(f"KiCad: {profile.area():.0f} mm²; {len(rects)} placement rectangles")


def check(work, flat):
    mode = str(flat).lower()
    module = CAD/"zoned-internals.scad"
    probe = work/"check.scad"
    def part(name):
        probe.write_text(f'use <{module}>\n$fn=36; a14_zoned({mode},"{name}");')
        return render(work,probe)
    parts = {n:part(n) for n in NAMES}
    for (n,a),(m,b) in combinations(parts.items(),2):
        clear(a,b,n+"/"+m)
    gauge=part("gauge")
    extra=gauge.minkowski_sum(mf.Manifold.cube([.20,.20,.50])).translate([-.10,-.10,0])
    extras = {n:part(n) for n in ("harness","finger","keyboard_margin")}
    for n,obstacle in {**parts,**extras}.items():
        if n!="cells":
            clear(extra,obstacle,"expanded gauge/"+n)
    for n,obstacle in parts.items():
        clear(extras["harness"],obstacle,"wiring/"+n)
        clear(extras["finger"],obstacle,"service/"+n)
    assert (parts["ssd"].project() ^ parts["spreader"].project()).area()<.01
    assembled = mf.Manifold.batch_boolean(list(parts.values()),mf.OpType.Add)
    for angle in (0,105):
        args=(f"FLAT_BASE={mode}",f"LID_OPEN_ANGLE={angle}")
        shell=render(work,CAD/"A14-zoned.scad",*args,"SHOW_INTERNALS=false")
        clear(shell,assembled,"assembly/shell")
        clear(shell,extra,"expanded gauge/shell")
        for n,obj in extras.items():clear(shell,obj,"shell/"+n)
        same(render(work,CAD/"A14-zoned.scad",*args),shell+assembled,"incomplete assembly")
        if flat:
            probe.write_text(f'use <{CAD/"DATUM_A14_v44_Fanless.scad"}>\n$fn=36; a14_assembly(false,true,{angle},false);')
            ref_flat=render(work,probe)
            probe.write_text(f'use <{module}>\na14_palm_reliefs(true);')
            same(ref_flat-render(work,probe),shell,"flat changed beyond approved profile and pockets")
            stock=render(work,CAD/"DATUM_A14_v44_Fanless.scad",f"LID_OPEN_ANGLE={angle}","SHOW_INTERNALS=false")
            assert (stock.project()-shell.project()).area()+(shell.project()-stock.project()).area()<.02
        else:
            stock=render(work,CAD/"DATUM_A14_v44_Fanless.scad",f"LID_OPEN_ANGLE={angle}","SHOW_INTERNALS=false")
            probe.write_text(f'use <{module}>\na14_palm_reliefs(false);')
            relief=render(work,probe)
            same(stock-relief,shell,"wedge changed outside internal pockets")
            for cut in relief.decompose():
                x,y,_,xx,yy,top=cut.bounding_box()
                # Verify an unbroken skin 0.65 mm above the full relief.
                skin=mf.Manifold.cube([xx-x,yy-y,.65]).translate([x,y,top])
                assert (skin-stock).volume()<TOL_MM3
    # Upward clearance per cell, using the measured solid faces above its whole footprint.
    obstructions=shell + parts["backer"] + extras["keyboard_margin"]
    results=[]
    for body in sorted(gauge.decompose(),key=lambda b:b.bounding_box()[:2]):
        x,y,z,xx,yy,top=body.bounding_box()
        low,high=0.,2.
        for _ in range(22):
            mid=(low+high)/2
            column=mf.Manifold.cube([xx-x,yy-y,mid]).translate([x,y,top])
            if (column ^ obstructions).volume()>1e-4:
                high=mid
            else:
                low=mid
        results.append(round(low,3))
    print("  remaining Z by cell (sorted by x):",results)
    assert min(results)>=.50
    if flat:
        board_check(parts["board"],parts["ssd"])
    volume=parts["cells"].volume()/1e6
    print(f"{'flat' if flat else 'wedge'}: {volume*1000:.3f} cm³ of sealed cells, {72/(volume*.97):.1f} Wh/L for 72 Wh")
    print("  rated Wh at 400/510/545/600 Wh/L:",[round(volume*r*.97,2) for r in (400,510,545,600)])
    return parts


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as temp:
        for flat in (False,True):
            check(Path(temp),flat)
