"""Check the alternative A14 and Box compute envelopes against the native assemblies."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf

from check_internals import ROOT, render
from check_zoned import clear


def verify(work, drawing):
    def part(path, name, *settings):
        return render(work, ROOT / path, f'PART="{name}"', *settings)

    def a14_service(name, pack="lemur"):
        probe = work / "service.scad"
        entry = ROOT / "A14/cad/internal-assembly.scad"
        probe.write_text(f'use <{entry}>\n$fn=36; service_part("{pack}","{name}");\n')
        return render(work, probe)

    def trial(model, names):
        items = {n: part(f"{model}/cad/core-module-fit.scad", n) for n in names.split()}
        for (i, a), (j, b) in combinations(items.items(), 2):
            clear(a, b, f"{model}/{i}/{j}")
        return items

    a14 = trial("A14", "module carrier host")
    neighbors = {n: a14_service(n) for n in (
        "lower upper keys gauge speakers speaker_wires cover board_screws interface battery_lead"
    ).split()}
    for pack in ("thinkbook", "asus"):
        neighbors[pack] = a14_service("gauge", pack)
    for n in ("ssd", "wifi"):
        probe = work / "card.scad"
        entry = ROOT / "A14/cad/A14-stock-retail.scad"
        probe.write_text(f'use <{entry}>\n$fn=36; retail_part(true,"{n}");\n')
        neighbors[n] = render(work, probe)
    for name in ("module", "carrier"):
        for neighbor, solid in neighbors.items():
            clear(a14[name], solid, f"A14/{name}/{neighbor}")

    box = trial("Box", "module ssd wifi")
    fixed = {}
    for entry, names in [
        ("field-terminal", "hood main carrier header screws internal_header leads strap"),
        ("dual-lan-fit", "base gauge flex jacks springs card screws link pegs tails"),
    ]:
        for name in names.split():
            other = part(f"Box/cad/{entry}.scad", name, "POSITIONS=7")
            fixed[entry, name] = other
            for key, solid in box.items():
                clear(solid, other, f"Box/{key}/{entry}/{name}")

    def bounds_at(solid, x, y):
        column = mf.Manifold.cube((.1, .1, 25)).translate((x, y, 0))
        intersection = solid ^ column
        if intersection.is_empty():
            raise ValueError(f"No surface at {x}, {y}")
        return intersection.bounding_box()

    pan = bounds_at(neighbors["lower"], 136, 170)[5]
    deck = bounds_at(neighbors["upper"], 136, 170)[2]
    hood = bounds_at(fixed["field-terminal", "hood"], 80, 61)[2]
    print(f'A14 die gauge to pan: {a14["module"].bounding_box()[2]-pan:.2f} mm')
    print(f'A14 carrier to deck: {deck-a14["carrier"].bounding_box()[5]:.2f} mm')
    print(f'Box trial module to hood: {hood-box["module"].bounding_box()[5]:.2f} mm')
    print(f'Box SSD to module along Y: {box["module"].bounding_box()[1]-box["ssd"].bounding_box()[4]:.2f} mm')
    if drawing:
        draw(drawing, a14, neighbors, box, fixed)


def draw(path, a14, neighbors, box, fixed):
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as PlotPath
    from matplotlib.patches import Patch, PathPatch
    import numpy as np

    fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4.5), width_ratios=[1, 1.2])
    colors = {"Shell": "#aeb8bf", "Host PCB": "#4c7f68", "Carrier PCB": "#a6743b",
              "Compute envelope": "#585978", "SSD": "#518799", "Wi-Fi": "#a26d8b",
              "Terminal / LAN": "#b7a690"}

    def plot(axis, solid, label, section=False):
        # Rotate so Y becomes Z. Undo the sign on the vertical plot coordinate.
        shape = solid.rotate((90, 0, 0)).slice(170) if section else solid.project()
        paths = []
        for ring in shape.to_polygons():
            vertices = np.vstack([ring, ring[0]])
            if section:
                vertices[:, 1] *= -1
            paths.append(PlotPath(vertices, closed=True))
        if paths:
            axis.add_patch(PathPatch(PlotPath.make_compound_path(*paths),
                                     facecolor=colors[label], linewidth=0))

    for n in ("lower", "upper"):
        plot(left, neighbors[n], "Shell", True)
    for n, label in [("host", "Host PCB"), ("carrier", "Carrier PCB"), ("module", "Compute envelope")]:
        plot(left, a14[n], label, True)
    left.set(xlim=(98,174), ylim=(0,8.4), xlabel="X (mm)", ylabel="Z (mm)",
             title="A14  |  section at Y = 170 mm")
    for n, label in [("main","Host PCB"), ("carrier","Terminal / LAN")]:
        plot(right, fixed["field-terminal", n], label)
    plot(right, fixed["dual-lan-fit","jacks"], "Terminal / LAN")
    for n,label in [("module","Compute envelope"),("ssd","SSD"),("wifi","Wi-Fi")]:
        plot(right, box[n], label)
    right.set(xlim=(0,118), ylim=(0,82), xlabel="X (mm)", ylabel="Y (mm)",
              title="Box  |  top view, rear ports at top", aspect="equal")
    for axis in (left,right):
        axis.set_axisbelow(True)
        axis.grid(alpha=.18)
    fig.legend(handles=[Patch(color=c,label=l) for l,c in colors.items()], loc="lower center",
               ncol=4, frameon=False)
    fig.tight_layout(rect=(0,.15,1,1))
    fig.savefig(path,dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing", type=Path)
    with TemporaryDirectory() as tmp:
        verify(Path(tmp), parser.parse_args().drawing)
