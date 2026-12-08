"""Check the six captive cover stations and their continuous axial service travel (mm)."""
import argparse
from pathlib import Path
import tempfile
import manifold3d as mf

from check_internals import ROOT, render
from check_laptop_service import MODELS
from check_zoned import clear


def cylinder(x, y, z, diameter, height):
    return mf.Manifold.cylinder(height, diameter/2, diameter/2, 60).translate([x, y, z])


def sweep_down(body, travel):
    # A tiny lateral allowance keeps the line-segment Minkowski operand a valid solid.
    delta = mf.Manifold.cube([.00002, .00002, travel]).translate([-.00001, -.00001, -travel])
    return body.minkowski_sum(delta)


def check(work, model, flat):
    entry = ROOT/model/"cad"/MODELS[model][0]
    settings = [f'FLAT_BASE={str(flat).lower()}'] if model == "A14" else []
    def part(name):
        return render(work, entry, *settings, f'SERVICE_PART="{name}"')
    upper, lower, screws, rings = (part(n) for n in ("upper","lower","cover_screws","keepers"))
    assert len(upper.decompose()) == len(lower.decompose()) == 1
    stations = screws.decompose()
    assert len(stations) == len(rings.decompose()) == 6
    assert abs(screws.bounding_box()[2]-.08) < .0001
    for moving in (rings, screws):
        clear(moving, upper, "installed upper")
        clear(moving, lower, "installed cover")
    clear(screws, rings, "installed retainers")
    loose = screws.translate([0,0,-1.95])
    released = lower + rings + loose
    for screw in stations:
        a,b,_,c,d,_ = screw.bounding_box()
        x,y = (a+c)/2, (b+d)/2
        clear(sweep_down(screw,1.95),upper+lower+rings,"release to 1.95 mm")
        # The tip hits the retained washer after 2.15 mm total free travel.
        assert (screw.translate([0,0,-2.20]) ^ rings).volume() > .035
        # Test a bearing ring just inside OD 6 and outside the counterbore.
        for z, metal in ((1.47,lower),(1.505,upper)):
            seat = cylinder(x,y,z,5.88,.020) - cylinder(x,y,z-.01,5.10,.040)
            assert (seat - metal).volume() < .0001
        # Test the floor left under the screw head over the annular load surface.
        floor = cylinder(x,y,.801,3.90,.698)-cylinder(x,y,.79,2.34,.72)
        assert (floor-lower).volume() < .0001
        # Measure full coverage above the flat-bottom thread bore, up to its first opening.
        lo,hi = 0,6
        for _ in range(16):
            mid = (lo+hi)/2
            column = cylinder(x,y,6.251,2.02,mid)
            if (column-upper).volume() < .00001:
                lo = mid
            else:
                hi = mid
        if lo < .45:
            raise ValueError(f"{model} roof at {x},{y}: {lo:.3f}")
        yield (x,y,lo)
    # All released screw tips and keepers travel with the bottom panel.
    clear(sweep_down(released,7),upper,"vertical cover removal with retained hardware")


def draw(data,work,path):
    from matplotlib import pyplot as plt
    from matplotlib.patches import Rectangle
    from matplotlib.path import Path as PlotPath
    from matplotlib.patches import Patch, PathPatch
    fig,axes=plt.subplots(2,2,figsize=(9.2,6.9),layout="constrained")
    for ax,(name,rows) in zip(axes[0],data.items()):
        w,d=(308,218) if name=="A14" else (348,238)
        ax.add_patch(Rectangle((0,0),w,d,facecolor="#edf0f1",edgecolor="#46515a"))
        for x,y,roof in rows:
            ax.scatter(x,y,s=30,color="#985a26")
            ax.annotate(f"{roof:.2f}",(x,y),xytext=(8 if x<w/2 else -8,1),
                        textcoords="offset points",ha="left" if x<w/2 else "right",fontsize=8)
        ax.set(xlim=(-5,w+5),ylim=(-7,d+7),aspect="equal",title=name,xlabel="X (mm)",ylabel="Y (mm)")
    entry=ROOT/"A14"/"cad"/MODELS["A14"][0]
    parts={n:render(work,entry,f'SERVICE_PART="{n}"') for n in ("upper","lower","cover_screws","keepers")}
    colors={"upper":"#617478","lower":"#b1c2c7","cover_screws":"#b9844d","keepers":"#704674"}
    for ax,travel in zip(axes[1],(0,1.95)):
        for n,body in parts.items():
            if n=="cover_screws":
                body=body.translate([0,0,-travel])
            loops=body.rotate([-90,0,0]).slice(-5.6).to_polygons()
            paths=[]
            for loop in loops:
                pts=[(x-5.8,z) for x,z in loop]
                paths.append(PlotPath(pts+[pts[0]], [PlotPath.MOVETO]+[PlotPath.LINETO]*(len(pts)-1)+[PlotPath.CLOSEPOLY]))
            ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths),facecolor=colors[n],lw=.5,edgecolor="#393e40"))
        ax.set(xlim=(-4.7,4.7),ylim=(-2.25,7.25),aspect="equal",xlabel="Offset from axis (mm)",
               ylabel="Z (mm)",title="A14 front / "+("seated" if travel==0 else "released 1.95 mm"))
    fig.legend(handles=[Patch(color=c,label=n.replace("cover_screws","screw").replace("keepers","retainer"))
                        for n,c in colors.items()],loc="outside lower center",ncol=4,frameon=False)
    fig.suptitle("Six captive fasteners / blind-hole roof thickness (mm)")
    fig.savefig(path,dpi=155)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing",type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as folder:
        data={}
        for model,flat in (("A14",False),("A14",True),("P15",False)):
            rows=list(check(Path(folder),model,flat))
            if not flat:
                data[model]=rows
            print(model,"flat" if flat else "base",f"6 captive stations: minimum roof {min(r[2] for r in rows):.3f} mm",flush=True)
        if args.drawing:
            draw(data,Path(folder),args.drawing)
