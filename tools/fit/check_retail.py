"""Rebuild the two A14 stock-pack layouts and measure their limiting Z clearance."""
import argparse
from itertools import combinations
from pathlib import Path
import tempfile

import manifold3d as mf

from check_internals import render, TOL_MM3
from laptop_case import revised_shell
from check_zoned import CAD, clear, same, board_check

ENTRY = CAD / "A14-stock-retail.scad"
PARTS = "pack speakers guides board ssd spreader wifi soc tim backer contacts".split()


def check(work, flat):
    mode = str(flat).lower()
    probe = work / "part.scad"

    def solid(source):
        probe.write_text(source)
        return render(work, probe)

    def part(name):
        return solid(f'use <{ENTRY}>\n$fn=36; retail_part({mode},"{name}");')

    pieces = {name: part(name) for name in PARTS}
    for name in ("screws","cover_screws","keepers"):
        pieces[name] = render(work,ENTRY,f'SERVICE_PART="{name}"')
    for (n,a),(m,b) in combinations(pieces.items(),2):
        clear(a,b,f"{n}/{m}")
    reservations = {name: part(name) for name in ("finger","keyboard_margin","harness")}
    for name,a in reservations.items():
        for n,b in pieces.items():
            clear(a,b,f"{name}/{n}")
    gauge = part("gauge")
    inflated = gauge.minkowski_sum(mf.Manifold.cube([.2,.2,.5])).translate([-.1,-.1,0])
    for name,body in {**pieces,**reservations}.items():
        if name != "pack":
            clear(inflated,body,f"gauge/{name}")
    assembly = mf.Manifold.batch_boolean(list(pieces.values()),mf.OpType.Add)
    for angle in (0,105):
        args = (f"FLAT_BASE={mode}",f"LID_OPEN_ANGLE={angle}")
        shell = render(work,ENTRY,*args,"SHOW_INTERNALS=false")
        for name,body in {"assembly":assembly,"gauge":inflated,**reservations}.items():
            clear(body,shell,f"{name}/shell")
        same(render(work,ENTRY,*args),assembly+shell,"default assembly incomplete")
        reference = solid(f'use <{CAD/"DATUM_A14_v44_Fanless.scad"}>\n'
                          f'$fn=36; a14_assembly(false,{mode},{angle},false);')
        if flat:
            cuts = solid(f'use <{ENTRY}>\nretail_reliefs();')
            reference = reference-cuts
            # Continuous material under the pack, including the side undercut.
            x,y,_,xx,yy,_ = gauge.bounding_box()
            floor = mf.Manifold.cube([xx-x+.2,yy-y+.2,.51]).translate([x-.1,y-.1,.13])
            keyboard_skin = mf.Manifold.cube([292,48.5,.34]).translate([8,88.5,5.855])
            assert (floor-shell).volume()<TOL_MM3
            assert (keyboard_skin-shell).volume()<TOL_MM3
        same(revised_shell(work,reference,"A14"),shell,"unintended shell change")
    board_check(pieces["board"],pieces["ssd"])
    obstacles = shell + pieces["backer"] + reservations["keyboard_margin"]
    def clearance(body):
        x,y,_,xx,yy,top = body.bounding_box()
        lo,hi = 0.,2.
        for _ in range(22):
            mid=(lo+hi)/2
            column=mf.Manifold.cube([xx-x,yy-y,mid]).translate([x,y,top])
            if (column ^ obstacles).volume()>1e-4:
                hi=mid
            else:
                lo=mid
        return lo
    nominal, screened = clearance(pieces["pack"]),clearance(gauge)
    assert screened>=.5
    print(f"{'flat' if flat else 'wedge'}: nominal {nominal:.3f}, screened {screened:.3f} mm")
    return {**pieces, **reservations}


def draw(layouts, dest):
    from matplotlib import pyplot as plt
    from matplotlib.patches import Patch, Rectangle
    palette = {
        "board": ("#a9bfcb", "Mainboard"),
        "spreader": ("#c3956e", "Heat spreader"),
        "ssd": ("#506c86", "SSD"),
        "pack": ("#a8c9ae", "Battery envelope"),
        "speakers": ("#85828b", "Speakers"),
        "harness": ("#ce9a3b", "Cable reserves"),
    }
    labels = [("Wedge", "CS-MCR176SL", "44.66 Wh"), ("Flat", "CS-AUX360NB", "55.44 Wh")]
    fig, axes = plt.subplots(1,2,figsize=(10,4.6),layout="constrained")
    for ax, parts, (title, sku, energy) in zip(axes, layouts, labels):
        ax.add_patch(Rectangle((0,0),308,218,fc="#f3f3f0",ec="#45494a",lw=1))
        for name,(color,_) in palette.items():
            for contour in parts[name].project().to_polygons():
                ax.fill(*contour.T,color=color,ec="#505453",lw=.45)
        x,y,_,xx,yy,_=parts["pack"].bounding_box()
        ax.text((x+xx)/2,(y+yy)/2,sku+"\n"+energy,ha="center",va="center")
        ax.set(xlim=(-4,312),ylim=(-4,222),aspect="equal",title=title,xlabel="X (mm)")
    axes[0].set_ylabel("Y (mm)  ·  hinge at rear")
    fig.legend(handles=[Patch(facecolor=c,label=l) for c,l in palette.values()],
               loc="outside lower center",ncol=6,frameon=False,fontsize=8)
    fig.savefig(dest,dpi=150)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing",type=Path)
    args=parser.parse_args()
    with tempfile.TemporaryDirectory() as temp:
        layouts=[check(Path(temp),flat) for flat in (False,True)]
        if args.drawing:
            draw(layouts,args.drawing)
