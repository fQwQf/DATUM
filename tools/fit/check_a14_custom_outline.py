"""Compare A14 pack outlines in the same assembly datum and check rectangular pouch windows."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon
from check_future_battery import FUTURE, no_overlap
from check_internals import ROOT, render, TOL_MM3


def check(work, output):
    output.mkdir(parents=True, exist_ok=True)
    probe = work/"geometry.scad"
    def shape(expr):
        cad = ROOT/"A14/cad/internal-assembly.scad"
        probe.write_text(f"use <{FUTURE}>\nuse <{cad}>\n$fn=36;\n{expr}")
        return render(work,probe)

    pack = shape('future_pack("A14");')
    bms = shape('protection("A14");')
    legacy = shape('for(r=zones("A14")) translate([r[0],r[1],seat("A14")]) cube([r[2],r[3],r[4]]);')
    stock = shape('battery_body("lemur");')
    footprint = pack.project()
    stock_prism = stock.project().extrude(10)
    flat = footprint.extrude(3.45)
    assert (legacy-pack).volume() < TOL_MM3
    layouts = [shape(f'a14_pouch_windows({flag});') for flag in ("false","true")]
    for count,layout in zip((6,8),layouts):
        assert len(layout.decompose()) == count and (layout-pack).volume() < TOL_MM3
        no_overlap(layout,bms,"pouch windows / protection")
        # Allow restoration of nominal package skins and verify vertical clearance.
        assert (layout.translate((0,0,.199))-pack).volume() < TOL_MM3

    rows = [
        ("stock_footprint_mm2",stock.project().area()),
        ("custom_footprint_mm2",footprint.area()),
        ("custom_outside_stock_XY_cm3",(pack-stock_prism).volume()/1000),
        ("previous_stepped_pack_cm3",legacy.volume()/1000),
        ("uniform_custom_outline_3p45_cm3",flat.volume()/1000),
        ("contoured_stepped_pack_cm3",pack.volume()/1000),
        ("additional_outboard_cm3",(pack-legacy).volume()/1000),
    ]
    for count,layout in zip((6,8),layouts):
        volume = layout.volume()/1000
        rows += [(f"{count}_pouch_windows_cm3",volume),
                 (f"{count}_pouch_fraction_pct",100*layout.volume()/pack.volume()),
                 (f"{count}_pouch_outside_previous_cm3",(layout-legacy).volume()/1000),
                 (f"{count}_required_Wh_L_at_0p97_yield",72000/(.97*volume))]
    with (output/"a14-shape.csv").open("w",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(("measure","value"))
        writer.writerows((name,round(value,3)) for name,value in rows)

    plt.rcParams.update({"font.family":"Noto Sans CJK JP","axes.unicode_minus":False})
    fig,axes = plt.subplots(2,1,figsize=(8.2,7.7))
    fig.patch.set_facecolor("#fbfaf6")
    def paint(ax,cs,fill,edge="none",**style):
        for ring in cs.to_polygons():
            ax.add_patch(Polygon(ring,facecolor=fill,edgecolor=edge,**style))
    def mark(ax,x,y,s):
        ax.text(x,y,s,ha="center",va="center",size=9,color="#173f42")
    z = pack.bounding_box()[2]
    for ax in axes:
        ax.set_facecolor("#fbfaf6")
        ax.set(xlim=(-1,309),ylim=(-4,139),aspect="equal")
        ax.set_axis_off()
        paint(ax,footprint,"#dce7df","#51715f",linewidth=1.2)
    top,bottom = axes
    top.set_title("同一副平底机壳内的整包轮廓",loc="left",weight="bold",size=13)
    paint(top,pack.slice(z+3.5),"#a9c8b6")
    paint(top,pack.slice(z+4.7),"#76a68f")
    paint(top,stock.project(),"none","#a05e37",linestyle="--",linewidth=1.6)
    for x,y,s in [(55,48,"5.20"),(154,48,"4.65 mm"),(250,48,"5.20"),(110,114,"3.45"),(20,63,"3.45"),(288,63,"3.45")]:
        mark(top,x,y,s)
    bottom.set_title("规则矩形电芯试排 · 三对主区及一对可选窄区",loc="left",weight="bold",size=13)
    paint(bottom,layouts[0].project(),"#8db7a1")
    paint(bottom,(layouts[1]-layouts[0]).project(),"#c5b782")
    paint(bottom,bms.project(),"#b46e47")
    for x,y,s in [(57,44,"50 × 77"),(118,44,"66.5 × 77"),(79,104,"125 × 33"),(230,104,"125 × 33")]:
        mark(bottom,x,y,s)
    fig.suptitle("A14  /  机身形状能换来多少电池空间",x=.07,ha="left",y=.982,size=18,weight="bold")
    fig.legend(handles=[Patch(facecolor="none",edgecolor="#a05e37",linestyle="--",label="Lemur 现货目录外框"),
                        Patch(facecolor="#c5b782",label="可选 19 × 66.5 mm 窄窗"),
                        Patch(facecolor="#b46e47",label="保护板")],
               loc="lower center",ncol=3,frameon=False,fontsize=9)
    fig.subplots_adjust(left=.07,right=.98,top=.89,bottom=.07,hspace=.21)
    fig.savefig(output/"a14-shape.png",dpi=155)
    plt.close(fig)
    print(dict(rows))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        check(Path(temp),args.output)
