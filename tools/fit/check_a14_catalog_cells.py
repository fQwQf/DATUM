"""Check three Shenzhen LiPol catalogue layouts in the A14 sealed-pack envelope."""
import argparse
import csv
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib.patches import Patch, Polygon

from check_future_battery import FUTURE, no_overlap
from check_internals import ROOT, TOL_MM3, render

CAD = ROOT / "A14/cad/catalog-cell-layout.scad"


def rows(work, count):
    probe = work / "rows.scad"
    probe.write_text(f"use <{CAD}>\necho(cell_rows({count}));")
    proc = subprocess.run(["openscad", "--hardwarnings", "-o", str(work / "rows.echo"), str(probe)],
                          capture_output=True, text=True, check=True)
    output = (work / "rows.echo").read_text()
    if not output.startswith("ECHO: "):
        raise ValueError(proc.stderr + output)
    return json.loads(output.removeprefix("ECHO: "))


def plot(output, pack, bms, channels, samples):
    plt.rcParams.update({"font.family": "Noto Sans CJK JP", "axes.unicode_minus": False})
    fig, axes = plt.subplots(2, 1, figsize=(9, 6.7), layout="constrained")
    colors = ["#e4e9e8", "#86b9bf", "#efbb69", "#709983", "#ab705e"]

    def fill(ax, solid, color):
        for points in solid.project().to_polygons():
            ax.add_patch(Polygon(points, facecolor=color, edgecolor="#51666a", linewidth=.45))

    for ax, count in zip(axes, (4, 8)):
        body, tabs, parts, energy = samples[count]
        for obj, color in zip((pack, body, tabs, channels, bms), colors):
            fill(ax, obj, color)
        for name, _, _, w, length, x, y, along_x in parts:
            dx, dy = (length, w) if along_x else (w, length)
            ax.text(x+(dx+.5)/2, y+(dy+.5)/2, name, fontsize=8, ha="center", va="center",
                    rotation=90 if dx<20 else 0)
        ax.text(154, 112, "保护板", ha="center", va="center", fontsize=7, color="white")
        ax.set_title(f"{count} 只电芯　·　{len(parts)} 种型号　·　目录能量合计 {energy:.2f} Wh",
                     loc="left", size=12, weight="bold")
        ax.set(xlim=(5,303), ylim=(0,126), aspect="equal")
        ax.axis("off")
    fig.suptitle("A14　规则电芯在随形包内的试排", fontsize=17)
    fig.legend([Patch(color=c) for c in colors], ["整包边界", "目录电芯", "假设极耳出口", "互连预留", "保护板预留"],
               loc="outside lower center", ncol=5, frameon=False, fontsize=9)
    fig.savefig(output / "a14-catalog-cells.png", dpi=150)
    fig.savefig(output / "a14-catalog-cells.pdf")
    plt.close(fig)


def export_bodies(work, count, parts, expected, output):
    sys.path.insert(0, str(ROOT / "tools/step"))
    from export_assembly import component_solids, App, Import, Part

    render(work, CAD, f"COUNT={count}", 'VIEW="body"')
    path = output / f"A14-catalog-{count}-bodies.step"
    doc = App.newDocument(f"A14_catalog_{count}")
    features = []
    try:
        for solid in component_solids(work / "mesh.stl"):
            bounds = solid.BoundBox
            right = bounds.XMin > 154
            left_x = 308 - bounds.XMax if right else bounds.XMin
            name, = [row[0] for row in parts if abs(row[5] + .25 - left_x) < .001
                     and abs(row[6] + .25 - bounds.YMin) < .001]
            obj = doc.addObject("Part::Feature", name + ("_R" if right else "_L"))
            obj.Shape = solid
            features.append(obj)
        doc.recompute()
        Import.export(features, str(path))
    finally:
        App.closeDocument(doc.Name)
    restored = Part.read(str(path))
    if not restored.isValid() or len(restored.Solids) != count:
        raise ValueError("Invalid STEP cell compound")
    cad_boxes = sorted(tuple(s.bounding_box()) for s in expected.decompose())
    boxes = []
    for solid in restored.Solids:
        b = solid.BoundBox
        boxes.append((b.XMin, b.YMin, b.ZMin, b.XMax, b.YMax, b.ZMax))
    for a, b in zip(sorted(boxes), cad_boxes, strict=True):
        if max(abs(x-y) for x, y in zip(a, b)) > .001:
            raise ValueError("Cell position changed on STEP export")
    if abs(restored.Volume - expected.volume()) > .05:
        raise ValueError("Cell volume changed on STEP export")


def check(work, output, step=False):
    output.mkdir(parents=True, exist_ok=True)
    pack = render(work, FUTURE, 'MODEL="A14"', 'VIEW="pack"')
    bms = render(work, FUTURE, 'MODEL="A14"', 'VIEW="protection"')
    channels = render(work, CAD, 'VIEW="channels"')
    samples = {}
    with (output / "a14-catalog-cells.csv").open("w", newline="") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(["cell_count", "model", "qty", "catalog_mAh", "nominal_V", "thickness_mm",
                        "width_mm", "length_mm", "planar_left_x_mm", "planar_front_y_mm",
                        "tabs_toward", "catalog_url"])
        for count in (4, 6, 8):
            parts = rows(work, count)
            body, maximum, tabs = [render(work, CAD, f"COUNT={count}", f'VIEW="{view}"')
                                   for view in ("body", "maximum", "tabs")]
            if len(maximum.decompose()) != count or len(tabs.decompose()) != count:
                raise ValueError("Overlapping cell bodies or tab reservations")
            envelope = maximum + tabs
            for a, b, label in [(maximum, tabs, "bodies / tabs"), (envelope, bms, "cells / BMS"),
                                (envelope, channels, "cells / channels"), (channels, bms, "channels / BMS")]:
                no_overlap(a, b, label)
            for obj in (envelope, channels):
                if (obj.translate((0, 0, .20)) - pack).volume() > TOL_MM3:
                    raise ValueError("Pack boundary including upper insulation exceeded")
                if (obj.translate((0, 0, -.15)) - pack).volume() > TOL_MM3:
                    raise ValueError("Pack boundary including lower insulation exceeded")
            if (body - maximum).volume() > TOL_MM3:
                raise ValueError("Catalogue bodies exceed reserved positive tolerances")
            # Check that each tab region has a face at the collection channel, within STL rounding.
            for tab in tabs.decompose():
                if tab.min_gap(channels, 1.0) > .001:
                    raise ValueError("Tab reservation is disconnected from the trunk")
            if len(channels.decompose()) != 1 or channels.min_gap(bms, 1.0) > .001:
                raise ValueError("Collection channel does not reach the BMS reservation")
            energy = sum(r[1] for r in parts)*2*3.7/1000
            for name, mah, t, w, length, x, y, along_x in parts:
                lower = mah//1000*1000 or mah//100*100
                url = f"https://www.lipolbattery.com/LiPo-Battery-{lower}mAh+.html"
                table.writerow([count, name, 2, mah, 3.7, t, w, length, x, y,
                                "centre" if along_x else "rear", url])
            print(f"{count} cells, {len(parts)} types, catalogue sum {energy:.2f} Wh, "
                  f"3% planning allowance {energy*.97:.2f} Wh")
            if step:
                export_bodies(work, count, parts, body, output)
            samples[count] = body, tabs, parts, energy
    plot(output, pack, bms, channels, samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--step", action="store_true", help="export and reopen three nominal cell layouts")
    options = parser.parse_args()
    with TemporaryDirectory() as tmp:
        check(Path(tmp), options.output, options.step)
