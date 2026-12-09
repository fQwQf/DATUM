"""Draw the A14 host power path and assembly locations directly from its native PCB."""
import argparse
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Polygon
import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]


def xy(point):
    return (k.ToMM(point.x), k.ToMM(point.y))


def draw(output):
    board = k.LoadBoard(str(ROOT/"A14/pcb/core-host/A14-Core-host.kicad_pcb"))
    shape = k.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(shape)
    front = "#354a43"
    colors = {"/CORE_4V": "#eca05b", "/GND": "#6ea5af", "/VSYS": "#e5cd73", "/SW": "#ce929e"}
    with plt.rc_context({"font.family": ["Noto Sans CJK JP", "DejaVu Sans"]}):
        fig, (overview, detail) = plt.subplots(2, 1, figsize=(11, 6.6), gridspec_kw={"height_ratios": [1, 1]})
        for ax in (overview, detail):
            ax.add_patch(Polygon([xy(p) for p in shape.Outline(0).CPoints()], color=front))
            ax.add_patch(Polygon([xy(p) for p in shape.Hole(0, 0).CPoints()], color="white"))
            ax.set_aspect("equal")
            ax.axis("off")
        for track in board.GetTracks():
            net = track.GetNetname()
            color = colors.get(net, "#a4a89a")
            if isinstance(track, k.PCB_VIA):
                detail.add_patch(Circle(xy(track.GetPosition()), k.ToMM(track.GetWidth(k.F_Cu))/2, color=color))
                continue
            a, b = xy(track.GetStart()), xy(track.GetEnd())
            if net == "/CORE_4V" and track.GetLayer() == k.In2_Cu and k.ToMM(track.GetWidth()) >= 1.3:
                overview.plot([a[0],b[0]], [a[1],b[1]], color=color, lw=2.1, solid_capstyle="round")
            if track.GetLayer() == k.F_Cu:
                detail.plot([a[0],b[0]], [a[1],b[1]], color=color, lw=min(5, 4*k.ToMM(track.GetWidth())))
        offsets = {"R1":(-1.3,-1.0),"R2":(0,-1.2),"R3":(0,-1.1),"R4":(1,-1.3),"R5":(-.8,-1.2),
                   "R6":(-1,-.45),"C1":(0,2.65),"C2":(0,2.65),"C3":(.4,2),"C4":(1.2,.6),
                   "C5":(0,2.65),"C6":(0,2.65),"C7":(0,2.65),"C8":(-.8,-1.1),"NT1":(-.55,-1.45)}
        for fp in board.GetFootprints():
            ref = fp.GetReference()
            x, y = xy(fp.GetPosition())
            for pad in fp.Pads():
                if pad.GetAttribute() == k.PAD_ATTRIB_NPTH:
                    overview.add_patch(Circle((x,y),1.1,color="white"))
                    continue
                if not pad.GetNumber():
                    continue
                face = pad.GetEffectivePolygon(k.F_Cu)
                if face.OutlineCount():
                    verts = [xy(p) for p in face.Outline(0).CPoints()]
                    detail.add_patch(Polygon(verts, color=colors.get(pad.GetNetname(), "#c6c6b5"), lw=.4))
            if ref.startswith("H"):
                continue
            if ref in ("L1","U1"):
                w, h = (7.0,6.6) if ref == "L1" else (3,3)
                detail.add_patch(Rectangle((x-w/2,y-h/2),w,h,fc="#4f5556",ec="white",lw=.7,zorder=4))
            if ref in ("J1", "J2"):
                overview.add_patch(Rectangle((x-1.75,y-2.90),3.5,5.8,
                                             color=colors["/CORE_4V" if ref == "J1" else "/GND"]))
            if ref.startswith("TP"):
                overview.add_patch(Circle((x,y),1.0,fc="white",ec="none"))
            if ref in ("TP3","TP4"):
                overview.text(x-3,y,ref,ha="right",va="center",fontsize=7,color="white")
                continue
            dx, dy = offsets.get(ref,(0,0))
            if not (200 < x < 243):
                continue
            detail.text(x+dx,y+dy,ref,ha="center",va="center",fontsize=7,
                        color="white" if (dx or dy or ref in ("L1","U1")) else "#202a27",zorder=5,
                        bbox=dict(facecolor=front,alpha=.85,edgecolor="none",pad=.5) if (dx or dy) else None)
        # U1 pin 1 dot at the package corner nearest its actual EN land.
        pin = board.FindFootprintByReference("U1").FindPadByNumber("1").GetPosition()
        detail.add_patch(Circle(xy(pin),.18,fc="white",ec="none",zorder=6))
        overview.add_patch(Rectangle((199,59.2),44,16.2,fill=False,edgecolor="#f7e4b6",lw=.8,ls="--"))
        overview.text(107,31,"计算模块开窗",fontsize=10,ha="center",color=front)
        overview.set(xlim=(-1,249),ylim=(78,-1),title="A14 短主板顶视图　|　橙线为通往计算载板的 4 V 主干")
        detail.set(xlim=(201.8,242.1),ylim=(76.7,60.5),title="右前电源区　|　元件位号与测点")
        fig.tight_layout()
        fig.savefig(output,dpi=160,bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    draw(parser.parse_args().output)
