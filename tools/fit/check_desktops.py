"""Verify Cube and Box default solids, assembly sweeps and KiCad interfaces (mm)."""
import argparse
from itertools import combinations
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

import manifold3d as mf
import numpy as np
import pcbnew

from board_mounts import with_mount_holes
from check_internals import ROOT, TOL_MM3, render


def clear(a, b, label):
    overlap = (a ^ b).volume()
    if overlap > TOL_MM3:
        raise ValueError(f"{label}: {overlap:.4f} mm³ overlap")


def matches(a, b, label):
    error = (a-b).volume() + (b-a).volume()
    if error > TOL_MM3:
        raise ValueError(f"{label}: {error:.4f} mm³ mismatch")


def netcheck(work, path, board):
    dest = work/"fan.xml"
    subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                    "-o", str(dest), str(path.with_suffix(".kicad_sch"))], check=True)
    nets = {}
    for net in ET.parse(dest).findall(".//nets/net"):
        for pin in net.findall("node"):
            nets[pin.get("ref"), pin.get("pin")] = net.get("name")
    expected = {(ref,str(i)): name for ref in ("J101","J102")
                for i,name in enumerate(("GND","+12V_FAN","FAN_TACH","FAN_PWM"), 1)}
    pads = {(fp.GetReference(), pad.GetNumber()): pad.GetNetname()
            for fp in board.GetFootprints() if fp.GetReference() in ("J101", "J102")
            for pad in fp.Pads() if pad.GetNumber()}
    assert nets == pads == expected, (nets, pads)
    assert sorted(t.GetNetname() for t in board.GetTracks()) == sorted(set(expected.values()))


def check_drawer_locks(work, entry, parts, drawers, limit):
    # One master rotor mesh; mounting coordinates follow the Cube assembly datum.
    origin = render(work, entry, 'PART="rotor"').translate([0,0,-6.60])
    fixed = parts["shell"] + parts["keepers"] + parts["keeper_screws"]
    disk_parts = sorted(limit.decompose(), key=lambda solid: solid.bounding_box()[0])
    minimum_gap = 1.0
    for cx, drawer, disk in zip((40.6,115.4), drawers, disk_parts):
        crop = mf.Manifold.cube([38,18,28]).translate([cx-19,0,6])
        local_fixed = fixed ^ crop
        axle = parts["axles"] ^ crop
        def rotor(angle, dx=0, dz=0):
            return origin.rotate([0,angle,0]).translate([cx+dx,.20,21.55+dz])

        for dx in (-.325,.325):
            for dz in (0,.10):
                locked = rotor(0,dx,dz)
                for shift in ([0,-.60,0],[0,0,1.2]):
                    assert (locked.translate(shift) ^ local_fixed).volume() > .25
                # No vertex is more than 13 mm from the axle. At one-degree
                # intervals the closest sampled pose is within 0.114 mm of any pose.
                for angle in range(91):
                    pose = rotor(angle,dx,dz)
                    for dy in (0,.30):
                        gap = pose.translate([0,dy,0]).min_gap(local_fixed,.3)
                        minimum_gap = min(minimum_gap,gap)
                        assert gap > .115
                for angle in (88,90,92):
                    released = rotor(angle,dx,dz)
                    sweep = mf.Manifold.batch_hull([released,released.translate([0,-120,0])])
                    clear(sweep, fixed, "released front grip withdrawal")
        for angle in range(0,91):
            clear(rotor(angle), drawer+axle, "rotor bearing and angular slot")
        for angle in (-5,95):
            assert (rotor(angle)^drawer).volume() > .05, "missing rotation stop"
        assert (drawer.translate([0,.60,0]) ^ parts["shell"]).volume() > .1
        # Stationary ball-ended access gauge enters beside the upright grip and
        # then slides behind it, entirely within the original front opening.
        ball = mf.Manifold.sphere(4,48)
        press = ball.translate([cx-9.1,1.19,25.45])
        clear(mf.Manifold.batch_hull([press.translate([0,-10,0]),press]),
              fixed+drawer+axle+rotor(0)+disk,"reach closed thumb lever")
        assert (press.translate([0,.4,0])^rotor(0)).volume() > .02
        path = [(cx+16,-8,27.25),(cx+16,11.72,27.25),(cx+3.9,11.72,27.25)]
        obstacle = fixed+disk+drawer+axle+rotor(90)
        for a,b in zip(path,path[1:]):
            clear(mf.Manifold.batch_hull([ball.translate(a),ball.translate(b)]),
                  obstacle, "8 mm front grip access")
        for hardware in axle.decompose():
            sweep = mf.Manifold.batch_hull([hardware,hardware.translate([0,-120,0])])
            clear(sweep,fixed,"pivot hardware withdrawal")
    print(f"Cube: minimum sampled rotor-to-case gap {minimum_gap:.3f} mm")
    print("Cube: lock blocks 0.60 mm pull and 1.20 mm lift; 90-degree swing, "
          "120 mm withdrawal and 8 mm grip access pass in both bays")


def check_bay_power(work, entry, parts):
    """Compare native PCB to both CAD solids, then check local lead and service sweeps."""
    pcb = ROOT / "Cube/pcb/sata-bay/Cube-SATA-bay.kicad_pcb"
    board = pcbnew.LoadBoard(str(pcb))
    outline = pcbnew.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outline) and outline.OutlineCount() == 1
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetDrillSize().x]
    assert len(pads) == 11  # three screws, four lace holes, four solder leads
    case = parts["shell"]
    leads = render(work, entry, 'PART="bay_leads"')
    for cx in (40.6, 115.4):
        def xy(p):
            return (cx - 26 + pcbnew.ToMM(p.x), 149 - pcbnew.ToMM(p.y))
        face = mf.CrossSection([[xy(v) for v in outline.Outline(0).CPoints()]])
        for pad in pads:
            diameter = pcbnew.ToMM(pad.GetDrillSize().x)
            face -= mf.CrossSection.circle(diameter / 2, 36).translate(xy(pad.GetPosition()))
        pcb_solid = face.extrude(board.GetDesignSettings().GetBoardThickness()/1e6).translate([0, 0, 10])
        region = mf.Manifold.cube([65, 40, 20]).translate([cx-32.5, 119, 0])
        matches(pcb_solid, parts["bay_pcbs"] ^ region, "KiCad outline and eleven bay holes")
        clear(face.extrude(58).translate([0,0,10]), case, "vertical board installation before mainboard")
    for name in ("shell", "bay_pcbs", "bay_parts", "bay_screws", "sata_space", "board", "drives"):
        clear(leads, parts[name], "bay lead and lacing / "+name)
    obstacles = parts["bay_parts"] + parts["bay_pcbs"] + parts["bay_screws"] + leads
    gap = parts["sata_space"].min_gap(obstacles, 5)
    assert gap >= .695
    assert len(render(work,entry,'PART="bay_power_jig"').decompose()) == 1
    print(f"Cube: both 52 x 24 mm boards and eleven holes match native KiCad; "
          f"plug corridor to populated/lashed boards {gap:.3f} mm; both install vertically.")


def check(work, model):
    entry, = (ROOT/model/"cad").glob("Para*.scad")
    names = ("shell lid sled board fan drives pads headers ssds locks keepers axles keeper_screws sata_space latch latch_released bay_pcbs bay_parts bay_screws" if model=="Cube"
             else "base hood board pack gauge cables ssd wifi").split()
    parts = {name:render(work, entry, f'PART="{name}"') for name in names}
    structural = ["shell","lid","sled","latch"] if model=="Cube" else ["base","hood"]
    for name in structural:
        assert len(parts[name].decompose()) == 1, f"{model} {name} disconnected"
    pcb, = (ROOT/model/"pcb").glob("Para*.kicad_pcb")
    board = pcbnew.LoadBoard(str(pcb))
    ox,oy = (7,149) if model=="Cube" else (4,78)

    def transform(point):
        return (ox+pcbnew.ToMM(point.x), oy-pcbnew.ToMM(point.y))

    edges = pcbnew.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(edges) and edges.OutlineCount()==1
    profile = mf.CrossSection([np.array([transform(p) for p in edges.Outline(0).CPoints()])],
                              mf.FillRule.EvenOdd)
    profile = with_mount_holes(board, profile, transform)
    actual = parts["board"].project()
    assert (actual-profile).area() + (profile-actual).area() < .02
    if model=="Cube":
        check_bay_power(work, entry, parts)
        released = parts.pop("latch_released")
        clear(released, parts["shell"], "pressed latch")
        # Convex hull of the entire bent latch would artificially fill the rear undercut.
        # Inspect the lower tip as it passes the striker; the upper strap lies forward of it.
        striker_region = mf.Manifold.cube([10,5,2.0]).translate([132,152.74,53.8])
        assert (parts["latch"].translate([0,0,.8]) ^ parts["shell"]).volume() > 1
        tip = released ^ mf.Manifold.cube([16,8,4.2]).translate([130,149,50.5])
        clear(mf.Manifold.batch_hull([tip,tip.translate([0,0,15])]), parts["shell"], "released tip lift")
        assert (released ^ striker_region).is_empty()
        for name in ("board","headers","ssds"):
            body = parts[name]
            sweep = body.project().extrude(50).translate([0,0,body.bounding_box()[2]])
            clear(sweep, parts["shell"], name+" straight through top of Cube")
        netcheck(work, pcb, board)
        cards = mf.CrossSection()
        for fp in board.GetFootprints():
            if fp.GetReference().startswith("J_NVME"):
                rect, = fp.GraphicalItems()
                x,y = transform(rect.GetStart())
                xx,yy = transform(rect.GetEnd())
                cards += mf.CrossSection.square([abs(xx-x),abs(yy-y)]).translate([min(x,xx),min(y,yy)])
        actual_cards = parts["ssds"].project()
        assert (actual_cards-cards).area() + (cards-actual_cards).area() < .02
        sled = parts.pop("sled")
        drawers = [sled.translate([centre-72.15/2,.2,14.95]) for centre in (40.6,115.4)]
        parts["drawers"] = drawers[0] + drawers[1]
        # Continuous extraction, each drive and sled swept toward the front.
        for body in [*drawers,*parts["drives"].decompose()]:
            sweep = mf.Manifold.batch_hull([body,body.translate([0,-120,0])])
            clear(sweep, parts["shell"], "loaded drawer extraction")
        # Verify the full-width and full-depth manufacturer limit, including the
        # physical pilot bores. The hull is a conservative bound of the extraction.
        limit = render(work, entry, 'PART="drive_limit"')
        for height in (7,9.5,15):
            gauge = render(work,entry,'PART="drive_gauge"',f'DRIVE_H={height}')
            assert len(gauge.decompose()) == 1
            assert np.allclose(np.subtract(gauge.bounding_box()[3:], gauge.bounding_box()[:3]),
                               [70.10,100.55,height], atol=.002)
        # Full-body interference without the mock threaded holes must occur only at
        # the four retaining pins per drive, otherwise the drive is just loose.
        for body in limit.decompose():
            lo = np.array(body.bounding_box()[:3]); hi = np.array(body.bounding_box()[3:])
            blank = mf.Manifold.cube(hi-lo).translate(lo)
            tips = (blank ^ parts["drawers"]).decompose()
            assert len(tips) == 4 and all(1 < tip.volume() < 4 for tip in tips)
        for body in limit.decompose():
            sweep = mf.Manifold.batch_hull([body,body.translate([0,-120,0])])
            clear(sweep, parts["shell"], "maximum drive extraction")
        for name in ("shell","board","drawers","pads","sata_space"):
            clear(limit, parts[name], "maximum drive/"+name)
        # Additional lateral/vertical play does not include the compliant mounting pins.
        for dx in (-.325,.325):
            for dz in (0,.10):
                for body in [*drawers,*limit.decompose()]:
                    body = body.translate([dx,0,dz])
                    clear(mf.Manifold.batch_hull([body,body.translate([0,-120,0])]),
                          parts["shell"], "off-centre loaded drawer extraction")
        print("Cube: 70.10 x 100.55 x 15.00 mm disk envelopes pass full travel "
              "at +/-0.325 mm X and +0.10 mm Z")
        check_drawer_locks(work,entry,parts,drawers,limit)
        cables = parts.pop("sata_space")
        for name, part in parts.items():
            clear(cables, part, "two SATA corridors/"+name)
        sweep = mf.Manifold.batch_hull([parts["fan"], parts["fan"].translate([0,0,28])])
        clear(sweep, parts["shell"]+parts["headers"], "fan lift")
        print(f"Cube: pair of sleds {parts['drawers'].volume()/1000:.2f} cm³; "
              "2 drawer sweeps and fan lift clear; eight connector pins match netlist")
    else:
        # Two assembly drawings on User.Drawings are the full top-side card outlines.
        rectangles = mf.CrossSection()
        for item in board.GetDrawings():
            if item.GetLayer() == pcbnew.Dwgs_User and item.GetShape() == pcbnew.SHAPE_T_RECT:
                x,y = transform(item.GetStart())
                xx,yy = transform(item.GetEnd())
                rectangles += mf.CrossSection.square([abs(xx-x),abs(yy-y)]).translate([min(x,xx),min(y,yy)])
        cards = parts["ssd"].project() + parts["wifi"].project()
        assert (cards-rectangles).area() + (rectangles-cards).area() < .02
        for label in ("ssd","wifi"):
            sweep = parts[label].project().extrude(30).translate([0,0,12.4])
            clear(sweep, parts["base"], label+" removal through open bottom assembly")
            cover = sweep ^ parts["hood"]
            gap = cover.bounding_box()[2] - parts[label].bounding_box()[5]
            assert gap >= 1.0
            print(f"Box {label} to roof {gap:.3f} mm")
        gauge = parts.pop("gauge")
        cables = parts.pop("cables")
        for label, obstacle in parts.items():
            if label != "pack":
                clear(gauge, obstacle, "pack gauge/"+label)
            clear(cables, obstacle, "service flex/"+label)
        # Install pack and board with hood removed, starting above the base.
        for label in ["pack","board"]:
            # Preserve NPTH and concavities by union with the extruded projection.
            test = parts[label].project().extrude(20).translate([0,0,parts[label].bounding_box()[2]])
            clear(test, parts["base"], label+" insertion")
        margin = parts["board"].bounding_box()[2] - gauge.bounding_box()[5] + .50
        assert margin > .50
        print(f"Box: pack to PCB {margin:.3f} mm after stock rounding, swelling and assembly "
              f"allowance; base / hood {parts['base'].volume()/1000:.2f} / "
              f"{parts['hood'].volume()/1000:.2f} cm³")
    for (a,left),(b,right) in combinations(parts.items(),2):
        clear(left,right,model+" "+a+"/"+b)
    full = render(work,entry)
    matches(full,mf.Manifold.batch_boolean(list(parts.values()),mf.OpType.Add), model)
    limits = [156,156,68] if model=="Cube" else [118,82,18]
    assert np.allclose(full.bounding_box(), [0,0,0,*limits], atol=.015)
    return parts


def draw(models, dest):
    from matplotlib import pyplot as plt
    fig, axes = plt.subplots(2,1,figsize=(10,6.1),layout="constrained")
    for ax,(model,parts),x in zip(axes,models.items(),(113,70)):
        colors = {"bay_pcbs":"#23523e","bay_parts":"#49464b","bay_screws":"#aaa9a2","shell":"#444d54","base":"#444d54","hood":"#56646b","lid":"#56646b",
                  "board":"#245d48","pack":"#91bc83","pads":"#66695c","locks":"#a88464","keepers":"#647e82",
                  "axles":"#a7a7a7","keeper_screws":"#8c9193","drives":"#abbac7","drawers":"#a17750",
                  "fan":"#767c83","headers":"#be8052","ssds":"#5d7998","ssd":"#5d7998","wifi":"#947e9a","latch":"#9b917d"}
        for name,solid in parts.items():
            # Rotate around Y to make X the slicing axis, then plot Y versus Z.
            section = solid.rotate([0,-90,0]).slice(x)
            for loop in section.to_polygons():
                ax.fill(loop[:,1],-loop[:,0],color=colors[name] if mf.CrossSection([loop]).area() else "white",
                        ec="#343d41",lw=.5)
        ax.set(aspect="equal",xlabel="Front to rear (mm)",ylabel="Z (mm)",title=f"{model}   |   X = {x} mm")
        ax.grid(axis="y",alpha=.18)
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=colors[n],label=l) for n,l in
               [("board","PCB"),("pack","battery"),("drives","drive"),("drawers","sled"),
                ("ssds","SSD"),("fan","fan"),("headers","plug")]],
               loc="outside lower center",ncol=7,frameon=False)
    fig.savefig(dest,dpi=145)


if __name__=="__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as d:
        models = {m: check(Path(d),m) for m in ("Cube","Box")}
        if args.drawing:
            draw(models,args.drawing)
