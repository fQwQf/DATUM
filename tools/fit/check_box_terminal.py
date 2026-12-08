"""Check the six-position connector, reversed carrier and extraction against the Box LAN trial."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np
from check_box_dual_lan import ENTRY as LAN, clear, matches, pcb_solid, travel, export_placement
from check_internals import ROOT, render

ENTRY = ROOT/"Box/cad/field-terminal.scad"
BOARD = ROOT/"Box/pcb/field-io/Box-field-terminal-fit.kicad_pcb"


def check(work):
    parts = {p:render(work,ENTRY,f'PART="{p}"') for p in
             ("carrier","header","hood","main","pack","screws","plug","upright")}
    parts.update({p:render(work,LAN,f'PART="{p}"') for p in
                  ("base","ssd","flex","wifi","jacks","card","link")})
    for a,b in combinations([n for n in parts if n not in ("plug","upright")],2):
        clear(parts[a],parts[b],f"{a}/{b}")
    for n in ("base","hood","main","pack","carrier"):
        clear(parts["plug"],parts[n],"plug approach / "+n)
    assert (parts["upright"] ^ parts["hood"]).volume() > 1
    original_hood = render(work,LAN,'PART="hood"')
    inner_bay = mf.Manifold.cube([35,10,4.60]).translate([10,12,12.59])
    for change in (original_hood-parts["hood"], parts["hood"]-original_hood):
        assert (change-inner_bay).volume() < .001, "hood change outside hidden support bay"
    assert len(parts["hood"].decompose()) == 1
    stock = render(work,LAN,'PART="main"')
    assert (parts["header"] ^ stock).volume() > 1
    assert np.isclose((stock-parts["main"]).volume(),21.6*7.6*1.2,atol=.01)
    # Transform the actual PCB outline and NPTHs: X=44-Xpcb, Y=20.2-Ypcb.
    card, _ = pcb_solid(BOARD,0,20.2,12.6,48)
    matches(card.mirror((1,0,0)).translate((44,0,0)),parts["carrier"],"carrier outline and holes")
    placement=work/"Box-front-and-LAN-placement.kicad_pcb"
    export_placement(placement,front_terminal=True)
    main, _ = pcb_solid(placement,4,78,7.1,48)
    matches(main,parts["main"],"combined front and rear mainboard notches")
    subassembly=parts["carrier"]+parts["header"]+parts["screws"]
    for n in ("base","main","pack","ssd","flex","wifi","jacks","card","link"):
        clear(travel(subassembly+(parts["hood"]-original_hood),18),parts[n],"lift port with hood / "+n)
    battery_gap = parts["header"].min_gap(parts["pack"],2)
    panel_gap = parts["header"].min_gap(parts["hood"],2)
    print(f"Body to pack gauge {battery_gap:.3f} mm; to hood {panel_gap:.3f} mm; "
          f"to notched mainboard {parts['header'].min_gap(parts['main'],2):.3f} mm")
    assert np.isclose(parts["header"].min_gap(parts["main"],2),.5,atol=.002)
    assert .55 < battery_gap < .57 and .39 < panel_gap < .41
    return parts


def plot(p,path):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font=font_manager.FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    plt.rcParams["font.family"]=font.get_name()
    fig,axes=plt.subplots(2,1,figsize=(9,6.5),layout="constrained")
    colors={"base":"#606e79","hood":"#606e79","main":"#51836d","pack":"#d3a35d","carrier":"#399b9b","header":"#38485c","plug":"#abbbc8"}
    for ax,view in zip(axes,("plan","side")):
        for n in ("base","hood","pack","main","carrier","plug","header"):
            if view=="plan" and n in ("base","hood"):continue
            shape=p[n]
            rings=shape.project().to_polygons() if view=="plan" else shape.rotate((0,-90,0)).slice(27).to_polygons()
            for ring in rings:
                x,y=ring.T if view=="plan" else (ring[:,1],-ring[:,0])
                ax.fill(x,y,color=colors[n],linewidth=0)
        ax.set_aspect("equal")
    axes[0].set(xlim=(3,54),ylim=(-4,23),title="前端俯视 · 插头沿原开口进入",xlabel="机身 X / mm",ylabel="机身 Y / mm")
    axes[1].set(xlim=(-6,33),ylim=(0,18.5),title="穿过端子中心的剖面 · 金黄色为电池膨胀检具",xlabel="机身 Y / mm",ylabel="机身 Z / mm")
    axes[1].annotate("倒装小板",xy=(13,13.1),xytext=(20,14.6),arrowprops={"arrowstyle":"->"})
    axes[1].annotate("主板让位",xy=(11.6,7.6),xytext=(21,9.7),arrowprops={"arrowstyle":"->"})
    fig.savefig(path,dpi=155)
    plt.close(fig)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--drawing",type=Path)
    args=ap.parse_args()
    with TemporaryDirectory() as work:
        parts=check(Path(work))
    if args.drawing:
        plot(parts,args.drawing)
