"""Check top-access SSD service geometry and two installed TE sockets against KiCad."""

import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import pcbnew as k
from check_internals import ROOT, render
from check_zoned import clear

CAD = ROOT / "P15/cad"
BOARD = ROOT / "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"


def check(work, figure=None):
    probe = work / "parts.scad"
    sources = (
        "ssd-service.scad",
        "internal-fit.scad",
        "display-lead.scad",
        "DATUM_P15_v44_CD8180.scad",
    )

    def solid(expr):
        probe.write_text(
            "".join(f"use <{CAD / src}>\n" for src in sources)
            + "$fn=36;\n"
            + expr
            + ";"
        )
        return render(work, probe)

    board = k.LoadBoard(str(BOARD))
    pcb = solid('p15_internal_fit("board")')
    sockets = solid('p15_storage("sockets")')
    clips = solid('p15_storage("clips")')
    fasteners = solid('p15_storage("fasteners")')
    cards = solid('p15_storage("cards")')
    case = render(work, CAD / sources[-1], 'SERVICE_PART="upper"')
    lower = render(work, CAD / sources[-1], 'SERVICE_PART="lower"')
    obstacles = solid(
        'for(n=["blowers","fins","ram","soc","tim","cooler","wifi","pack_gauge","guides","speakers","wire_space"]) p15_internal_fit(n); p15_edp_fixed()'
    )
    obstacles += solid(
        f'use <{ROOT}/shared/cad/laptop-mounts.scad>\nlaptop_screws("P15")'
    )
    lid = solid(
        f"use <{ROOT}/shared/cad/DATUM_v44_common.scad>\np15_lid_pose(105) datum_v44_lid(348,238,4.8,1.40,28,3.5)"
    )
    keyboard = solid('p15_internal_fit("keyboard_allowance")')
    installed = cards + sockets + clips + fasteners
    power = solid('p15_internal_fit("ssd_power")')
    envelopes = power.decompose()
    assert len(envelopes) == 10
    for bay in (1, 2):
        for key in ("U1", "C1", "C2", "C3", "R1"):
            ref = f"{key[0]}{bay}0{key[1]}"
            part = board.FindFootprintByReference(ref)
            assert part and part.GetLayer() == k.B_Cu, ref
            x = 37 + k.ToMM(part.GetPosition().x)
            y = 222 - k.ToMM(part.GetPosition().y)
            matches = [e for e in envelopes if all(
                abs((e.bounding_box()[i] + e.bounding_box()[i+3])/2 - pos) < .002
                for i, pos in enumerate((x, y))
            )]
            assert len(matches) == 1, ref
    for name, fixed in (("case", case), ("bottom", lower), ("SSD", installed),
                        ("board", pcb), ("components and cables", obstacles)):
        clear(power, fixed, f"SSD power / {name}")
    gap = power.min_gap(lower, 2)
    assert gap >= .449, gap
    print(f"Both socket power stages match ten back-side footprints; bottom gap {gap:.3f} mm.")
    for name, body in (
        ("pcb", pcb),
        ("components", obstacles),
        ("upper case", case),
        ("bottom cover", lower),
        ("keyboard", keyboard),
    ):
        clear(installed, body, name)
    for name, solid_a, solid_b in (
        ("card in socket", cards, sockets),
        ("clip/card", clips, cards),
        ("retention screw/card", fasteners, cards),
        ("screws/clip", fasteners, clips),
    ):
        clear(solid_a, solid_b, name)
    assert len(clips.decompose()) == 2
    for x, ref in ((106, 1), (242, 2)):
        # The larger peg is on the right when looking down on the host from the keyboard side.
        connector = board.FindFootprintByReference(f"J_NVME{ref}")
        tail = board.FindFootprintByReference(f"H_SSD{ref}")

        def pos(p):
            return (round(37 + k.ToMM(p.x), 3), round(222 - k.ToMM(p.y), 3))

        assert connector.GetLayer() == k.F_Cu and pos(connector.GetPosition()) == (
            x,
            190.75,
        )
        assert pos(tail.GetPosition()) == (x, 112.5)
        pads = list(connector.Pads())
        assert {p.GetNumber() for p in pads if p.GetNumber().isdigit()} == {
            str(n) for n in range(1, 76) if n not in range(59, 67)
        }
        assert sum(p.GetNumber() == "MP" for p in pads) == 2
        assert pos(connector.FindPadByNumber("1").GetPosition()) == (x - 9.25, 196.025)
        for p in pads + list(tail.Pads()):
            if not p.GetDrillSize().x:
                continue
            xx, yy = pos(p.GetPosition())
            dia = k.ToMM(p.GetDrillSize().x)
            assert (xx, yy, dia) in (
                (x - 10, 190.75, 1.1),
                (x + 10, 190.75, 1.6),
                (x, 112.5, 2.2),
            )
            hole = mf.Manifold.cylinder(
                1.0, dia / 2 - 0.006, circular_segments=48
            ).translate([xx, yy, 3.1])
            clear(hole, pcb, "KiCad drill versus CAD")
        # Use convex sweeps of each solid separately; raise card away from the board.
        # The curved arc deviates from a 1-degree chord by under 0.004 mm over 81 mm.
        other_card = solid(f"ssd_card({348 - x})")
        fixed = lid + case + obstacles + other_card + pcb
        start = solid(f"ssd_card({x})")
        bolt = solid(f"captive_bolt({x})")
        # m2_pose uses the gold-finger end as pivot. Rotate placed mesh about local assembly X.
        pivot = [x, 192.5, 6.14]

        prev = start
        for angle, pull in [(a, 0) for a in range(1, 26)] + [(25, 8)]:
            current = (
                start.translate([-v for v in pivot])
                .translate([0, -pull, 0])
                .rotate([-angle, 0, 0])
                .translate(pivot)
            )
            swept = mf.Manifold.batch_hull([prev, current])
            # Socket and seat contact interfaces are checked separately.
            assert swept.min_gap(fixed, 2) > 0.01, (
                "tilt/withdrawal clearance below chord budget"
            )
            clear(current, bolt, "SSD notch versus retained bolt")
            if angle in (20, 25):
                clear(current, sockets, "SSD socket/key at service angle")
            prev = current
        up = prev.minkowski_sum(mf.Manifold.cube([0.001, 0.001, 16]))
        clear(up, fixed + sockets, "detached card lifts clear")
        tool = mf.Manifold.cylinder(20, 3.5, circular_segments=36).translate(
            [x, 112.5, 6.84]
        )
        clear(tool, fixed + sockets, "M2 screw access")
        print(
            f"Bay {ref}: top-access tool, 0–25° tilt, 8 mm withdrawal, 16 mm lift; CAD/PCB hole and pad checks passed."
        )
    print(
        f"Keyboard budget clears installed parts by {keyboard.bounding_box()[2] - installed.bounding_box()[5]:.2f} mm."
    )
    print(
        f"Installed clearance over fitted bottom cover: {installed.min_gap(lower, 3):.3f} mm."
    )
    if figure:
        import numpy as np
        from matplotlib import pyplot as plt
        from matplotlib.font_manager import FontProperties
        from matplotlib.patches import PathPatch
        from matplotlib.path import Path as PlotPath

        font = FontProperties(
            fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
        )

        def fill(ax, section, color, alpha=1):
            paths = []
            for poly in section.to_polygons():
                pts = np.asarray(poly)
                paths.append(
                    PlotPath(
                        np.vstack([pts, pts[0]]),
                        [PlotPath.MOVETO]
                        + [PlotPath.LINETO] * (len(pts) - 1)
                        + [PlotPath.CLOSEPOLY],
                    )
                )
            if paths:
                ax.add_patch(
                    PathPatch(
                        PlotPath.make_compound_path(*paths),
                        facecolor=color,
                        alpha=alpha,
                        edgecolor="#354747",
                        lw=0.6,
                    )
                )

        fig, (plan, side) = plt.subplots(
            2, 1, figsize=(9, 6.7), height_ratios=(2.5, 1.15)
        )
        plan.set_title(
            "P15   |   双 2280 存储与电池位置",
            loc="left",
            fontproperties=font,
            fontsize=16,
        )
        pack = solid('p15_internal_fit("pack")')
        for body, color in [
            (pcb, "#869d9e"),
            (pack, "#b3cbb4"),
            (cards, "#4e7970"),
            (sockets, "#3f5055"),
            (clips, "#d19f68"),
            (fasteners, "#d4c5aa"),
        ]:
            fill(plan, body.project(), color)
        for label, x, y in [
            ("88.92 Wh 电池", 174, 52),
            ("SSD 1", 106, 149),
            ("SSD 2", 242, 149),
        ]:
            plan.text(
                x,
                y,
                label,
                ha="center",
                fontproperties=font,
                fontsize=11,
                color="#ffffff" if "SSD" in label else "#223d33",
            )
        plan.set(xlim=(15, 333), ylim=(0, 229), aspect="equal")
        side.set_title(
            "左盘侧视   |   键盘移开后，盘尾抬起 25°，再顺盘面拔出 8 mm",
            loc="left",
            fontproperties=font,
            fontsize=12,
        )

        # Project assembly Y horizontally and Z vertically.
        def side_view(body):
            return body.transform([[0, 1, 0, 0], [0, 0, 1, 0], [1, 0, 0, 0]]).project()

        left = lambda b: b ^ mf.Manifold.cube([25, 110, 60]).translate([93.5, 102, 0])
        for body, color in [
            (left(pcb), "#869d9e"),
            (left(clips), "#d19f68"),
            (left(sockets), "#3f5055"),
            (left(cards), "#99b8ac"),
            (solid("ssd_card(106,25,8)"), "#4e7970"),
        ]:
            fill(side, side_view(body), color)
        side.set(xlim=(100, 204), ylim=(0, 46), aspect="equal")
        for ax in (plan, side):
            ax.axis("off")
        fig.tight_layout()
        fig.savefig(figure, dpi=165, bbox_inches="tight")
        plt.close(fig)
    return installed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--figure", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        check(Path(tmp), args.figure)
