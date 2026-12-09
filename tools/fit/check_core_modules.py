"""Check the alternative A14 and Box compute envelopes against the native assemblies."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
import ast
import re
import pcbnew

import manifold3d as mf

from check_internals import ROOT, render
from check_zoned import clear


def check_host_board(host):
    project = ROOT / "A14/pcb/core-host/A14-Core-host.kicad_pcb"
    board = pcbnew.LoadBoard(str(project))
    assert board.GetDesignSettings().GetBoardThickness() == pcbnew.FromMM(.80)
    assert board.GetCopperLayerCount() == 4
    outlines = pcbnew.SHAPE_POLY_SET()
    assert board.GetBoardPolygonOutlines(outlines) and outlines.OutlineCount() == 1
    assert outlines.HoleCount(0) == 1  # Routed module window; the drill file defines the M2 holes.
    rings = [[(30 + pcbnew.ToMM(p.x), 202 - pcbnew.ToMM(p.y)) for p in chain.CPoints()]
             for chain in (outlines.Outline(0), outlines.Hole(0, 0))]
    shape = mf.CrossSection(rings, mf.FillRule.EvenOdd)
    holes = [fp for fp in board.GetFootprints() if fp.GetReference().startswith("H")]
    assert len(holes) == 8
    for fp in holes:
        [pad] = list(fp.Pads())
        assert pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH and pad.GetDrillSize().x == pcbnew.FromMM(2.2)
        pt = pad.GetPosition()
        shape -= mf.CrossSection.circle(1.1, 96).translate((30+pcbnew.ToMM(pt.x), 202-pcbnew.ToMM(pt.y)))
    target = host.slice(2.3)
    delta = (target - shape).area() + (shape - target).area()
    assert delta < .15, delta
    cad = (ROOT/"A14/cad/core-host-power.scad").read_text()
    components = ast.literal_eval(re.search(r"function host_power_parts\(\) = (\[.*?\]);", cad, re.S)[1])
    electrical = {fp.GetReference(): fp for fp in board.GetFootprints()
                  if not fp.GetReference().startswith(("NT", "TP", "H", "J"))}
    assert set(electrical) == {part[0] for part in components}
    for ref, x, y, angle, *_ in components:
        fp = electrical[ref]
        assert fp.GetLayer() == pcbnew.F_Cu and fp.GetPosition() == pcbnew.VECTOR2I(pcbnew.FromMM(x), pcbnew.FromMM(y)), ref
        assert abs((fp.GetOrientationDegrees()-angle+180) % 360 - 180) < .001, ref
    # Only the parallel exit and trunk from the output via cluster to TP3;
    # the local connections, plated holes and return plane require separate measurement.
    by_layer = {}
    for layer in [pcbnew.B_Cu, pcbnew.In2_Cu]:
        by_layer[layer] = sorted(
            (t.GetStart().x, t.GetStart().y, t.GetEnd().x, t.GetEnd().y, t.GetWidth())
            for t in board.GetTracks() if not isinstance(t, pcbnew.PCB_VIA)
            and t.GetNetname() == "/CORE_4V" and t.GetLayer() == layer
            and t.GetWidth() in (pcbnew.FromMM(1.30), pcbnew.FromMM(4.50))
        )
    trunk = by_layer[pcbnew.B_Cu]
    assert trunk and trunk == by_layer[pcbnew.In2_Cu]
    end = board.FindFootprintByReference("TP3").GetPosition()
    assert any((x2, y2) == (end.x, end.y) for _, _, x2, y2, _ in trunk)
    squares = sum(((x2-x1)**2 + (y2-y1)**2)**.5 / w for x1, y1, x2, y2, w in trunk)
    resistance = .01724 * .001 * squares / .053
    assert 0 < resistance < .015, resistance
    print(f"A14 positive trunk at 20 °C: {resistance*1000:.2f} mΩ, {3000*resistance:.1f} mV at 3 A.")
    print(f"A14 power host: native board vs CAD {delta:.4f} mm²; {len(components)} installed envelopes.")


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

    a14 = trial("A14", "module carrier host power")
    check_host_board(a14["host"])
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
    for name in ("module", "carrier", "power"):
        for neighbor, solid in neighbors.items():
            clear(a14[name], solid, f"A14/{name}/{neighbor}")

    power = a14["power"]
    assert (power.project() - a14["host"].project()).area() < .01
    assert not (neighbors["keys"].project() ^ power.project()).is_empty()
    clearance = neighbors["keys"].bounding_box()[2] - power.bounding_box()[5]
    assert clearance - .10 - .08 >= .50
    print(f"A14 power parts to keyboard deflection envelope: {clearance:.3f} mm nominal, {clearance-.18:.3f} mm budgeted.")

    dock = {n: part("A14/cad/core-module-fit.scad", n) for n in ("springs", "rails", "dock_heads", "loader")}
    for name in ("module", "carrier", "loader"):
        solid = dock["loader"] if name == "loader" else a14[name]
        dock[name] = solid.translate((0, 0, .10))
    for name in ("springs", "rails", "dock_heads"):
        for other in ("carrier", "module", "loader"):
            clear(dock[name], dock[other], f"A14 dock/{name}/{other}")
        clear(dock[name], a14["host"], f"A14 dock/{name}/host")
    for a, b in combinations(("springs", "rails", "dock_heads"), 2):
        clear(dock[a], dock[b], f"A14 dock/{a}/{b}")
    for name, solid in dock.items():
        for neighbor, fixed in neighbors.items():
            clear(solid, fixed, f"A14 dock/{name}/{neighbor}")
    for part_name, folder, stem, refs, dx, dy, side in (
        ("springs", "core-host", "A14-Core-host", ("J1","J2"), 30, 202, pcbnew.F_Cu),
        ("lands", "core-3588l", "A14-Core-3588L", ("TP20","TP21"), 85, 214, pcbnew.B_Cu),
    ):
        board = pcbnew.LoadBoard(str(ROOT/"A14/pcb"/folder/(stem+".kicad_pcb")))
        for ref, solid, net in zip(refs, sorted(dock["springs"].decompose(), key=lambda item: item.bounding_box()[1]), ("/CORE_4V","/GND")):
            pad = board.FindFootprintByReference(ref).FindPadByNumber("1")
            pos = pad.GetPosition()
            assert pad.IsOnLayer(side) and pad.GetNetname() == net
            x, y = dx + pcbnew.ToMM(pos.x), dy - pcbnew.ToMM(pos.y)
            x1, y1, _, x2, y2, _ = solid.bounding_box()
            assert abs(x - (x1+x2)/2) < .001 and abs(y - (y1+y2)/2) < .001, part_name
    print("A14 dock: matching 4 V / ground contacts; nominal installed gap 1.70 mm. No nominal solid interference.")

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
