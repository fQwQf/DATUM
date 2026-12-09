"""Check the front connector, reversed carrier and extraction against the Box LAN trial."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import pcbnew as k
import numpy as np
from check_box_dual_lan import ENTRY as LAN, clear, matches, pcb_solid, travel, export_placement
from check_internals import ROOT, render

ENTRY = ROOT/"Box/cad/field-terminal.scad"
BOARD = ROOT/"Box/pcb/field-io/Box-field-terminal-fit.kicad_pcb"


def check(work,positions=6):
    names = "carrier header hood main pack screws plug upright".split()
    if positions == 7:
        names += ["internal_header", "leads", "strap"]
    parts = {p:render(work,ENTRY,f'PART="{p}"', f"POSITIONS={positions}") for p in names}
    parts.update({p:render(work,LAN,f'PART="{p}"') for p in
                  ("base","ssd","flex","wifi","jacks","card","link")})
    for a,b in combinations([n for n in parts if n not in ("plug","upright")],2):
        if {a,b} != {"internal_header","leads"}:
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
    removed_area = 21.6 * 7.6 if positions == 6 else 24.7 * 7.9 - 2 * (1 - np.pi / 4)
    assert np.isclose((stock-parts["main"]).volume(), removed_area * 1.2, atol=.01)
    # Transform the actual PCB outline and NPTHs: X=44-Xpcb, Y=20.2-Ypcb.
    board_path = BOARD if positions == 6 else BOARD.with_name("Box-field-seven.kicad_pcb")
    card, pcb = pcb_solid(board_path,0,20.2,12.6,48)
    matches(card.mirror((1,0,0)).translate((44,0,0)),parts["carrier"],"carrier outline and holes")
    placement=work/"Box-front-and-LAN-placement.kicad_pcb"
    export_placement(placement,front_terminal=True,terminal_positions=positions)
    main, _ = pcb_solid(placement,4,78,7.1,48)
    matches(main,parts["main"],"combined front and rear mainboard notches")
    subassembly=parts["carrier"]+parts["header"]+parts["screws"]
    if positions == 7:
        jst = pcb.FindFootprintByReference("J2")
        assert (jst.GetPosition().x, jst.GetPosition().y) == (17000000,4200000)
        assert jst.GetLayer() == k.B_Cu
        assert jst.FindPadByNumber("1").GetPosition().x == k.FromMM(14)
        subassembly += parts["internal_header"] + parts["leads"] + parts["strap"]
        # Compare with the rejected straight lead run on the lower face.
        clear(parts["leads"],parts["ssd"],"wires over mainboard")
        lower = mf.Manifold.cube([6.8,6,.8]).translate([23.6,20.225,10.7])
        assert (travel(lower,18) ^ parts["ssd"]).volume() > .1
        assert parts["leads"].min_gap(parts["ssd"],2) >= .34
        assert parts["strap"].min_gap(parts["ssd"],2) >= .23
        assert parts["strap"].min_gap(parts["hood"],1) < .001
        assert parts["internal_header"].min_gap(parts["hood"],2) >= .39
        print("Mated JST / roof %.3f mm; starter wires / SSD %.3f mm" %
              (parts["internal_header"].min_gap(parts["hood"],3), parts["leads"].min_gap(parts["ssd"],3)))
    for n in ("base","main","pack","ssd","flex","wifi","jacks","card","link"):
        clear(travel(subassembly+(parts["hood"]-original_hood),18),parts[n],"lift port with hood / "+n)
    battery_gap = parts["header"].min_gap(parts["pack"],2)
    panel_gap = parts["header"].min_gap(parts["hood"],2)
    print(f"Body to pack gauge {battery_gap:.3f} mm; to hood {panel_gap:.3f} mm; "
          f"to notched mainboard {parts['header'].min_gap(parts['main'],2):.3f} mm")
    gap = parts["header"].min_gap(parts["main"], 2)
    if positions == 7:
        assert .71 < gap < .72
        for dx in (-.1, .1):
            adverse = parts["header"].translate([dx, .1, 0]).min_gap(parts["main"], 2)
            assert adverse >= .57, adverse
            print(f"Header shifted by ({dx:+.1f}, +0.1) mm: {adverse:.3f} mm to routed board")
    else:
        assert np.isclose(gap, .5, atol=.002)
    assert .55 < battery_gap < .57 and .39 < panel_gap < .41
    return parts


def plot(p,path):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    font=font_manager.FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    plt.rcParams["font.family"]=font.get_name()
    fig,axes=plt.subplots(2,1,figsize=(9,6.5),layout="constrained")
    colors={"base":"#606e79","hood":"#606e79","main":"#51836d","pack":"#d3a35d","carrier":"#399b9b","header":"#38485c","plug":"#abbbc8"}
    components = ["base","hood","pack","main","carrier","plug","header"]
    if "leads" in p:
        components.extend(["ssd","internal_header","leads","strap"])
        colors.update(ssd="#735a76", internal_header="#d5d2ae", leads="#ba483c", strap="#ba782b")
    for ax,view in zip(axes,("plan","side")):
        for n in components:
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
    if "leads" in p:
        axes[0].set(ylim=(-3,30),title="七位端子试装 · 从上方看接线位置")
        axes[1].texts[0].remove()
        axes[1].set(ylim=(6,18.5),title="剖面 X=27 mm · 上层线束越过 SSD 前沿")
        axes[1].annotate("JST 插座和胶壳",xy=(16.5,15.5),xytext=(2,19.5),annotation_clip=False,
                         arrowprops={"arrowstyle":"->"})
        axes[1].annotate("线束",xy=(24,15.45),xytext=(24,19.5),annotation_clip=False,
                         arrowprops={"arrowstyle":"->"})
        axes[1].set_ylim(6,21)
        axes[1].text(29,13,"SSD",color="white",ha="center",va="center")
    fig.savefig(path,dpi=155)
    plt.close(fig)


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--positions",type=int,choices=(6,7),default=6)
    ap.add_argument("--drawing",type=Path)
    args=ap.parse_args()
    with TemporaryDirectory() as work:
        parts=check(Path(work),args.positions)
    if args.drawing:
        plot(parts,args.drawing)
