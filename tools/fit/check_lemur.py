"""Measure interference against solids rebuilt from the flat A14 Lemur trial CAD."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
from check_internals import ROOT, render
from check_zoned import clear

ENTRY = ROOT / "A14/cad/A14-lemur-fit.scad"
LAYOUTS = ("baseline", "forward", "thin", "pad_left", "rear_limit")


def evaluate(work, layout):
    probe = work / "probe.scad"

    def build(expression):
        probe.write_text(f'use <{ENTRY}>\n$fn=36; {expression}')
        return render(work, probe)

    def part(name):
        return build(f'trial_part("{layout}","{name}");')

    names = ["other", "keyboard", "backer", "speakers"]
    if layout != "baseline":
        names += ["guides", "cables", "service"]
    parts = {name: part(name) for name in names}
    for (left, a), (right, b) in combinations(parts.items(), 2):
        clear(a, b, f"{layout}: {left}/{right}")
    pack, gauge = part("pack"), part("gauge")
    x, y, seat, xx, yy, top = pack.bounding_box()
    gauge_top = gauge.bounding_box()[5]
    xy = pack.project()
    key_overlap = xy ^ parts["keyboard"].project()
    overlap_depth = key_overlap.area() / (xx - x)
    # Search the whole tolerance footprint for the first hard face above the seat.
    footprint = mf.CrossSection.square([xx-x+0.2, yy-y+0.2]).translate([x-.1,y-.1])
    column = footprint.extrude(8.30-seat-.01).translate([0,0,seat+.01])
    for angle in (0, 105):
        shell = render(work, ENTRY, f'LAYOUT="{layout}"', 'VIEW="shell"', f"LID_OPEN_ANGLE={angle}")
        for name, body in parts.items():
            clear(shell, body, f"{layout}: shell/{name}")
        roof = shell + parts["keyboard"] + parts["backer"]
        minimum = (column ^ roof).bounding_box()[2]
        # Intentionally count collisions; a failed layout must stay reproducible.
        assert (gauge ^ roof).volume() > 0.1
        for name, body in parts.items():
            if name not in ("keyboard", "backer"):
                clear(gauge, body, f"{layout}: pack/{name}")
        if layout != "baseline":
            floor = footprint.extrude(.63).translate([0,0,.01])
            assert (floor - shell).volume() < .02
        if angle == 0:
            closed = minimum
        else:
            assert abs(minimum-closed) < .001
    nominal, screened = minimum-top, minimum-gauge_top
    limiting_part = parts["backer" if layout=="rear_limit" else "keyboard"]
    assert abs((limiting_part ^ column).bounding_box()[2]-minimum)<.001
    if layout=="rear_limit":
        assert key_overlap.is_empty() and nominal>0 and screened<0
    else:
        assert overlap_depth>0 and nominal<0
    print(f"{layout:10s}  key overlap {overlap_depth:6.2f} mm  "
          f"ceiling {minimum:.3f}  new {nominal:+.3f}  screened {screened:+.3f}  "
          f"short of 0.50 {0.5-screened:.3f} mm")
    return parts, pack, gauge, shell, overlap_depth, nominal, screened


def draw(results, dest):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Rectangle, Patch

    font_file = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    if font_file.exists():
        font_manager.fontManager.addfont(str(font_file))
    plt.rcParams.update({"font.family":["Noto Sans CJK JP", "DejaVu Sans"],"axes.unicode_minus":False})
    parts, pack, gauge, shell, depth, nominal, _ = results["thin"]
    x,y,z,xx,yy,top=pack.bounding_box()
    kb=parts["keyboard"].bounding_box()
    fig,(plan,side)=plt.subplots(2,1,figsize=(9,7),height_ratios=(1.3,1),layout="constrained")
    plan.set_title("平底 A14  ·  71.61 Wh 现货包前移试排")
    plan.add_patch(Rectangle((0,0),308,218,facecolor="#f3f3ee",edgecolor="#454849"))
    plan.add_patch(Rectangle((8,kb[1]),292,106,fc="#cddbe2",ec="#647c89"))
    plan.add_patch(Rectangle((x,y),xx-x,yy-y,fc="#b1cebd",ec="#3b6b55"))
    for contour in parts["speakers"].project().to_polygons():
        plan.fill(*contour.T,color="#717686")
    for contour in parts["backer"].project().to_polygons():
        plan.plot(*contour[[*range(len(contour)),0]].T,"--",color="#40546c",lw=1.1)
    plan.add_patch(Rectangle((x,kb[1]),xx-x,depth,fc="#d9876a",ec="none"))
    plan.text(154,44,"触控板投影",ha="center");plan.text(154,149,"键盘",ha="center")
    plan.annotate(f"仍重叠 {depth:.2f} mm",xy=(225,96),xytext=(234,132),ha="center",
                  arrowprops={"arrowstyle":"->","color":"#773e29"})
    plan.set(xlim=(-3,311),ylim=(-3,221),aspect="equal",ylabel="Y（mm，前缘为 0）")
    plan.set_xticks([])
    # Construct a longitudinal centre slice from the actual CSG solids.
    def section(body):
        return body.rotate([0,-90,0]).slice(154).to_polygons()
    def fill(body,colour):
        for poly in section(body):
            side.fill(poly[:,1],-poly[:,0],color=colour,lw=.4,ec=colour)
    fill(shell,"#a8a9aa");fill(parts["backer"],"#5f6270");fill(parts["keyboard"],"#567d91")
    fill(pack,"#abceb6")
    fill(pack ^ (parts["keyboard"] + parts["backer"] + shell),"#ce765d")
    side.annotate(f"新包侵入键盘预留 {-nominal:.2f} mm", xy=(99,5.98),xytext=(59,4.5),
                  arrowprops={"arrowstyle":"->","color":"#864a35"},color="#713724",fontsize=9)
    side.plot([y,yy],[gauge.bounding_box()[5]]*2,"--",color="#ad4d2e",lw=1.6)
    side.plot([y,yy],[gauge.bounding_box()[5]+.5]*2,":",color="#68462b",lw=1.6)
    side.set(xlim=(0,112),ylim=(0,8.4),xlabel="Y（mm）",ylabel="Z（mm）",
             title="机身中线剖面  ·  假设薄键盘使底面抬高 0.30 mm（纵向放大）")
    side.grid(axis="y",alpha=.18)
    side.legend(handles=[Patch(color="#abceb6",label="新包"),Patch(color="#5f6270",label="触控板补强"),
                         Patch(color="#567d91",label="键盘底部预留"),*side.lines[-2:]],
                labels=["新包","触控板补强","键盘底部预留","计入增厚与公差","再留 0.50 mm"],
                loc="lower center",bbox_to_anchor=(.5,-.56),ncol=5,frameon=False,fontsize=9)
    fig.savefig(dest,dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing",type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        results = {layout:evaluate(Path(temp),layout) for layout in LAYOUTS}
    if args.drawing:
        draw(results,args.drawing)
