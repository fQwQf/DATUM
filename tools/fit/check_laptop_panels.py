"""Render the v44 lid fit study, check reserve volumes, optionally draw mesh sections."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np
from check_internals import ROOT, render

ENTRY = ROOT / "shared/cad/laptop-panel-fit.scad"
# Remaining rear-edge and thickness clearance after all study allowances, mm.
CASES = [
    ("P15", "ny1_short", 8.24, .55),
    ("P15", "ny1_long", .24, 0),
    ("P15", "nz1", 8.24, -1.6),
    ("A14", "matebook14", -5.95, -.95),
    ("A14", "fhd_reference", -10.12, -.30),
]


def mesh(work, model, part, case="ny1_long"):
    return render(work, ENTRY, f'MODEL="{model}"', f'PART="{part}"', f'CASE="{case}"')


def check(work):
    sections = []
    for model in ("P15", "A14"):
        blank, shell, coupon = [mesh(work, model, p) for p in ("blank", "shell", "coupon")]
        w, d, h = blank.bounding_box()[3:]
        # Extract the actual pocket and the strip protected around it.
        cut = blank - shell
        x0, y0, _, x1, y1, floor = cut.bounding_box()
        expected = (4.5, 9, 1.8) if model == "A14" else (5.8, 8.5, 3.)
        assert np.allclose([x0, w-x1, y0, d-y1, h-floor], [expected[0], expected[0], 5.5, expected[1], .9], atol=.001)
        assert (shell-blank).volume() < .002
        # Sample the recessed logo face directly over the machined region.
        mark = mf.Manifold.cube((1, 1, h)).translate((w*.88-3, d*.17+.5, 0))
        skin = (shell ^ mark).volume()
        assert abs(skin - .68) < .001, skin
        # Verify the printed fork's actual opening, at mid-jaw, using both faces.
        jaw = mf.Manifold.cube((1, 20, 1)).translate((16, 0, 4))
        faces = sorted((coupon ^ jaw).decompose(), key=lambda p: p.bounding_box()[1])
        assert len(faces) == 2
        gap = faces[1].bounding_box()[1] - faces[0].bounding_box()[4]
        assert abs(gap - expected[2]) < .001, gap

        for machine, case, tail_expected, stack_expected in CASES:
            if machine != model:
                continue
            body, gauge = [mesh(work, model, part, case) for part in ("envelope", "gauge")]
            box = gauge.bounding_box()
            tail, stack = y1-box[4], floor-box[5]
            assert np.allclose([tail, stack], [tail_expected, stack_expected], atol=.001), (tail, stack)
            tail, stack = round(tail, 2), round(stack, 2)
            if stack == 0:
                stack = 0.0
            side_gap = min(box[0]-x0, x1-box[3])
            if case == "matebook14":
                assert abs(side_gap+1.555) < .001
            else:
                assert side_gap > 0
            clash = (shell ^ gauge).volume()
            assert (clash > .01) == (min(tail_expected, stack_expected) < 0), clash
            print(f"{model} {case:14} rear {tail:+.2f} mm, Z {stack:+.2f} mm, side {side_gap:+.2f} mm, interference {clash:.2f} mm³")
            # Rotate so slice normal is old +X; in section coordinates (u,v)=(-Z,Y).
            def cross(part):
                return [np.column_stack((p[:, 1], -p[:, 0]))
                        for p in part.rotate((0,-90,0)).slice(w*.88-3).to_polygons()]
            sections.append((model, case, cross(shell), cross(gauge), cross(body),
                             cross(shell ^ gauge), tail, stack, d))
    return sections


def plot(rows, output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager
    from matplotlib.patches import Patch

    font = font_manager.FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    plt.rcParams.update({"font.family": font.get_name(), "axes.unicode_minus": False})
    titles = {"ny1_short":"NE153QDM-NY1 · 短尺寸记录", "ny1_long":"NE153QDM-NY1 · 长尺寸记录",
              "nz1":"NE153QDM-NZ1 · 240 Hz", "fhd_reference":"原版 FHD+ · 厂图最大值，仅作检具参考"}
    titles["matebook14"] = "TV140WTM-NH0 · 14 英寸 3:2，60 Hz"
    fig, axs = plt.subplots(len(rows), 1, figsize=(11,9.25))
    for ax, (model, case, shell, gauge, body, collision, tail, stack, d) in zip(axs,rows):
        for rings, color in ((shell,"#394757"),(gauge,"#b5c4cb"),(body,"#388584"),(collision,"#d65942")):
            for ring in rings:
                ax.fill(*ring.T,color=color,lw=0)
        ax.set_xlim(-1,241)
        ax.set_ylim(-.2,6)
        ax.set_yticks([0,3,6])
        ax.set_ylabel("Z / mm")
        ax.set_title(f"{model}   {titles[case]}",loc="left",fontsize=12)
        ax.set_title(f"铰链侧 {tail:+.2f} mm     厚度 {stack:+.2f} mm",loc="right",fontsize=10)
        ax.spines[["top","right"]].set_visible(False)
    axs[-1].set_xlabel("距相机侧边缘 Y / mm")
    fig.suptitle("原盖内侧试切 · 面板包络剖面",x=.10,ha="left",size=18)
    fig.legend(handles=[Patch(color=c,label=s) for c,s in
        [("#394757","盖体"),("#388584","面板外包络"),("#b5c4cb","垫片与预留"),("#d65942","干涉")]],
        loc="upper right",ncol=4,frameon=False,bbox_to_anchor=(.96,.992))
    fig.text(.10,.014,"切面经过背盖标记。厚度方向放大，红色为筛选包络与壳体交集。A14 的 2.8K 屏尚无完整尺寸。",fontsize=10)
    fig.tight_layout(rect=(.03,.032,.99,.94),h_pad=.85)
    fig.savefig(output,dpi=145)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure",type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as temp:
        rows = check(Path(temp))
    if args.figure:
        plot(rows,args.figure)
