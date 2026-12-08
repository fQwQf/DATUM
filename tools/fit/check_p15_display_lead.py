"""Check the component-side display cable against PCB artwork and P15 CAD (millimetres)."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np
from check_internals import PARTS, ROOT, render

CAD = ROOT / "P15/cad"
SOURCE = CAD / "display-lead.scad"
ENTRY = CAD / "DATUM_P15_v44_CD8180.scad"
BOARD = ROOT / "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"


def artwork(work):
    subprocess.run(["kicad-cli", "pcb", "export", "gerbers", "--layers", "F.Cu,F.Paste,F.Mask",
                    "-o", str(work), str(BOARD)], check=True, capture_output=True)
    expected = {(104.45 - i*.50, 58.) for i in range(40)}
    expected.update({(105.35,58), (84.05,58), (107.55,55.18), (81.85,55.18)})
    for suffix in ("gtl","gtp","gts"):
        gerber = next(work.glob(f"*.{suffix}")).read_text()
        assert "%FSLAX46Y46" in gerber and "%MOMM" in gerber
        actual = set()
        our_part = False
        for line in gerber.splitlines():
            if line.startswith(("%TO.P,", "%TO.C,")):
                our_part = line.split(",")[1].split("*")[0] == "J_EDP"
            elif line.startswith("%TD"):
                our_part = False
            elif our_part and (flash := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*",line)):
                actual.add((int(flash[1])/1e6, -int(flash[2])/1e6))
        assert actual == expected, (suffix, actual ^ expected)
        if suffix == "gtl":
            for pin in range(1,41):
                x = 104450000 - (pin-1)*500000
                assert re.search(rf"%TO.P,J_EDP,{pin}\*%\s+(?:%TO\.N,[^\n]+\s+)?(?:D\d+\*\s+)?X{x}Y-58000000D03",gerber)
    print("Artwork verified: 40 numbered contacts and four shell lands on copper, mask and paste.")


def check(work):
    probe = work / "part.scad"

    def module(src, call):
        probe.write_text(f"use <{src}>\n$fn=36; {call};\n")
        return render(work,probe)

    plug, bundle, unlock = [module(SOURCE, f'p15_edp_fixed("{p}")') for p in ("plug","bundle","unlock")]
    # The top-side footprint rule must follow the cable across the PCB.
    zone = BOARD.read_text().split('(name "J_EDP cable fanout")',1)[1].split("(polygon (pts",1)
    assert "(footprints not_allowed)" in zone[0] and "(tracks allowed)" in zone[0]
    outline = re.findall(r"\(xy ([-.\d]+) ([-.\d]+)\)", zone[1].split("))",1)[0])
    keepout = mf.CrossSection([np.array([(37+float(x),222-float(y)) for x,y in outline])],
                              mf.FillRule.EvenOdd)
    on_board = mf.CrossSection.square((40,222-169.8)).translate((110,169.8))
    assert ((bundle.project() ^ on_board)-keepout).area() < .001
    track = plug + bundle
    assert track.status() == mf.Error.NoError and len(track.decompose()) == 1
    assert np.allclose(plug.bounding_box(),[118.375,163.50,4.20,145.025,169.5,5.30],atol=.001)
    obstacles = {p:module(CAD/"internal-fit.scad",f'p15_internal_fit("{p}")')
                 for p in [*PARTS["P15"],"keyboard_allowance","wire_space"]}
    for p in ("upper","lower","screws","keepers","cover_screws"):
        obstacles[p] = render(work,ENTRY,f'SERVICE_PART="{p}"')
    for angle in (0,105):
        case = render(work,ENTRY,'SHOW_INTERNALS=false',f'LID_OPEN_ANGLE={angle}')
        assert (track ^ case).volume() < .005, angle
    # VRM has an XY reservation on the placement PCB but no component height yet.
    text = BOARD.read_text().split('(footprint "DATUM_v44:VRM1"',1)[1].split('(footprint ',1)[0]
    pos = re.search(r'\(at ([-.\d]+) ([-.\d]+)\)',text)
    box = re.search(r'\(fp_rect \(start ([-.\d]+) ([-.\d]+)\) \(end ([-.\d]+) ([-.\d]+)\)',text)
    x,y = map(float,pos.groups())
    x0,y0,x1,y1 = map(float,box.groups())
    obstacles["VRM"] = mf.Manifold.cube((x1-x0,y1-y0,12)).translate((37+x+x0,222-y-y1,0))
    for name, part in obstacles.items():
        clash = (track ^ part).volume()
        assert clash < .005, (name,clash)
    for name, minimum in {"ssds":1.40,"VRM":1.10,"cooler":.69,"upper":1.05,"keyboard_allowance":2.59}.items():
        gap = track.min_gap(obstacles[name],20)
        assert gap >= minimum, (name,gap)
        print(f"Installed clearance to {name}: {gap:.3f} mm")
    for name, part in obstacles.items():
        if name != "keyboard_allowance":
            assert (unlock ^ part).volume() < .005, f"Service volume hits {name}"
    ceiling = obstacles["keyboard_allowance"].bounding_box()[2]
    print(f"Unlock envelope exceeds keyboard allowance by {unlock.bounding_box()[5]-ceiling:.2f} mm")
    assert abs(unlock.bounding_box()[5]-ceiling-1.9) < .001
    # The loose gauge must seat on both shoulders around an exact 6 x 2.4 mm opening.
    base,cap = [render(work,SOURCE,f'PART="gauge_{p}"') for p in ("base","cap")]
    seated = base + cap.translate((0,0,base.bounding_box()[5]))
    void = mf.Manifold.cube((19.8,1,7)).translate((.1,1,.1)) - seated
    assert np.allclose(void.bounding_box(),(7,1,2.8,13,2,5.2),atol=.001)
    # Measure using the assembly hinge transform; the moving anchor is provisional.
    end_box = (bundle ^ mf.Manifold.cube((20,12,.10)).translate((120,226,12.1))).bounding_box()
    fixed = np.array([(end_box[0]+end_box[3])/2,(end_box[1]+end_box[4])/2,end_box[5]])
    chords = []
    for angle in (0,30,60,90,105):
        probe.write_text(f'use <{ENTRY}>\nuse <{SOURCE}>\np15_lid_pose({angle}) '
                         'translate(p15_lid_anchor()) cube([.1,.1,.1],center=true);\n')
        box = np.array(render(work,probe).bounding_box())
        centre = (box[:3]+box[3:])/2
        chords.append(np.linalg.norm(centre-fixed))
    print("Endpoint chords (0/30/60/90/105 deg, mm):", *(f"{d:.2f}" for d in chords))
    assert np.all(np.diff(chords)>0) and 6.2 < chords[-1]-chords[0] < 6.5
    return obstacles,plug,bundle,unlock


def plot(data, path):
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    obstacles,plug,bundle,unlock = data
    font=font_manager.FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    plt.rcParams["font.family"] = font.get_name()
    fig,(plan,side)=plt.subplots(1,2,figsize=(11,5.2),gridspec_kw={"width_ratios":[1,1.2]})
    colors={"board":"#e8eee9","ssds":"#b7c5ca","ram":"#bec9d3","VRM":"#d4c1a4","cooler":"#aa8971","soc":"#a2b6bd"}
    def draw(ax,section,color):
        for ring in section.to_polygons():
            ax.fill(*ring.T,color=color,lw=0)
    for n,color in colors.items():
        draw(plan,obstacles[n].project(),color)
    for shape,color in [(plug,"#286265"),(bundle,"#e27a39")]:
        draw(plan,shape.project(),color)
    plan.scatter([123],[217],s=18,c="#384351")
    for x,y,t in [(98,180,"SSD"),(157,155,"内存"),(151,203,"供电区"),(139,221,"散热器")]:
        plan.text(x,y,t,size=10)
    plan.set(xlim=(92,172),ylim=(150,237),aspect="equal",xlabel="机身 X / mm",ylabel="机身 Y / mm",title="俯视 · 左侧固态硬盘与供电区之间")
    # Project the full moving-width lead into YZ. Section fixed obstacles at X=130.
    def sideview(body):
        return [np.column_stack((r[:,1],-r[:,0])) for r in body.rotate((0,-90,0)).project().to_polygons()]
    def section(body):
        return [np.column_stack((r[:,1],-r[:,0])) for r in body.rotate((0,-90,0)).slice(130).to_polygons()]
    for n,col in [("upper","#596677"),("lower","#596677"),("board","#9db1a5"),("keyboard_allowance","#d3dae2"),("cooler","#aa8971")]:
        for r in section(obstacles[n]):side.fill(*r.T,color=col,lw=0)
    for body,col in [(unlock,"#91b8bb"),(plug,"#286265"),(bundle,"#e27a39")]:
        for r in sideview(body):side.fill(*r.T,color=col,lw=0,alpha=.85)
    side.set(xlim=(157,237),ylim=(0,14),xlabel="机身 Y / mm",ylabel="机身 Z / mm",title="侧视 · 固定段穿过散热器下方")
    side.annotate("解锁需要先取下键盘",xy=(167,10.7),xytext=(176,12.5),arrowprops={"arrowstyle":"->"})
    side.annotate("止于转轴入口",xy=(232.1,12.1),xytext=(209,13.25),arrowprops={"arrowstyle":"->"})
    fig.suptitle("P15  主板屏线固定段装配试排",fontsize=16)
    fig.tight_layout()
    fig.savefig(path,dpi=150)
    plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure",type=Path)
    args=parser.parse_args()
    with TemporaryDirectory() as d:
        work=Path(d)
        artwork(work)
        data=check(work)
    if args.figure:
        plot(data,args.figure)
