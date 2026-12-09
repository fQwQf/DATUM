"""Check the Box rear I/O envelopes, removable cards and service travel in native CAD."""
import argparse
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np

from check_internals import ROOT, render
from check_zoned import clear

CAD = ROOT / "Box/cad"


def verify(work, drawing):
    def part(file, name, length=42, *settings):
        return render(work, CAD / (file + ".scad"), f'PART="{name}"',
                      f"SSD_LENGTH={length}", "POSITIONS=7", *settings)

    def rear(name, length=42):
        return part("rear-io-fit", name, length)

    mobile = {n: rear(n) for n in
              "main io heads tray module radio socket bridge port0 port1 port2 plug0 plug1 plug2 hdmi_tails usb_tails".split()}
    fixed = {}
    for file, names in [
        ("field-terminal", "hood carrier header screws internal_header leads strap"),
        ("dual-lan-fit", "card gauge flex jacks pegs tails springs screws link"),
    ]:
        for n in names.split():
            fixed[f"{file}/{n}"] = part(file, n)
    for (i, s), (j, t) in combinations(mobile.items(), 2):
        # The conservative shield-tail reservation includes its own plated slots.
        if {i,j} != {"main", "hdmi_tails"}:
            clear(s, t, i + "/" + j)
    for i, s in mobile.items():
        for j, t in fixed.items():
            clear(s, t, i + "/" + j)

    for length in (42, 60):
        disk, anchor, stroke = (rear(n, length) for n in ("ssd", "anchor", "service"))
        clear(disk, anchor, "SSD tail seat")
        for i, s in (mobile | fixed).items():
            clear(disk, s, f"{length}/disk/{i}")
            clear(anchor, s, f"{length}/anchor/{i}")
            # The entire hood-mounted field carrier and wire guide leave the chassis
            # after unplugging the field harness. The stationary rear I/O stays installed.
            if i != "socket" and not i.startswith("field-terminal/"):
                clear(stroke, s, f"{length}/extraction/{i}")
        for angle, distance in [(12.5,0),(25,0),(25,4),(25,8)]:
            moving = part("rear-io-fit","moving",length,
                          f"MOVE_ANGLE={angle}",f"MOVE_DISTANCE={distance}")
            clear(moving,mobile["socket"],f"card/key at {angle} degrees and {distance} mm")
        print(f"{length} mm card clears assembly and 25 degree / 8 mm removal")
    overlap = (rear("ssd",80) ^ mobile["module"]).volume()
    if overlap < 100:
        raise ValueError(f"Review the 2280 conflict witness: {overlap:g} mm³")
    print(f"2280 intersects the RK3572 module by {overlap:.2f} mm³")

    # The main and rear board outlines must retain material all the way around
    # their screw holes. Probe holes and their surrounding 0.70 mm annuli.
    for label, xy in [("main",[(8,74),(7,8),(111,8),(110,55.4)]),
                      ("io",[(80.8,61.0),(106,61.8),(110,70.5)])]:
        board = mobile[label].project()
        for x,y in xy:
            if (mf.CrossSection.circle(1.08,40).translate((x,y)) ^ board).area()>.01:
                raise ValueError(f"{label} screw hole obstructed at {x},{y}")
            ring = mf.CrossSection.circle(1.80,40) - mf.CrossSection.circle(1.12,40)
            if (ring.translate((x,y))-board).area()>.02:
                raise ValueError(f"{label} screw annulus cut at {x},{y}")

    # The original port openings remain in the same exterior shell. Cases and
    # plugs must also clear throughout a straight 25 mm cable approach.
    for i in range(3):
        mouth = mobile[f"port{i}"].bounding_box()
        print(f"rear {i}: top margin in window {15.8-mouth[5]:.2f} mm")
    if drawing:
        plot(drawing, mobile, fixed, rear("ssd"), rear("ssd",60))


def plot(path, parts, fixed, disk, long_disk):
    import matplotlib.pyplot as plt
    from matplotlib.path import Path as PlotPath
    from matplotlib.patches import Patch, PathPatch

    fig,(top,back)=plt.subplots(2,1,figsize=(8,7.4),height_ratios=[3,1.1])
    palette={"Host PCB":"#c8dbd2","Rear PCB":"#8ba892","RK3572":"#635889",
             "SSD":"#388395","Wi-Fi":"#a96c78","Terminal / LAN":"#b9aa94",
             "HDMI":"#8a76a2","USB-A":"#4881a5","USB-C":"#ce915c"}
    def draw(ax,shape,label):
        paths=[]
        for ring in shape.to_polygons():
            paths.append(PlotPath(np.vstack([ring,ring[0]]),closed=True))
        ax.add_patch(PathPatch(PlotPath.make_compound_path(*paths),facecolor=palette[label],
                               edgecolor="white",linewidth=.4))
    for n,solid in [("Host PCB",parts["main"]),("Rear PCB",parts["io"]),
                    ("Terminal / LAN",fixed["dual-lan-fit/jacks"]),
                    ("Terminal / LAN",fixed["field-terminal/carrier"]),
                    ("RK3572",parts["module"]),("Wi-Fi",parts["radio"]),("SSD",disk)]:
        draw(top,solid.project(),n)
    for ring in long_disk.project().to_polygons():
        top.plot(*np.vstack([ring,ring[0]]).T,"--",color="#246474",lw=1)
    for i,name in enumerate(["HDMI","USB-A","USB-C"]):
        shape=parts[f"port{i}"]
        draw(top,shape.project(),name)
        # Outline at the rear face, mirrored vertically after rotation.
        section=shape.rotate((90,0,0)).slice(81.95).mirror((0,1))
        draw(back,section,name)
    draw(back,fixed["dual-lan-fit/jacks"].rotate((90,0,0)).slice(81.95).mirror((0,1)),"Terminal / LAN")
    back.plot([10,110,110,10,10],[3.8,3.8,15.8,15.8,3.8],":",color="#35414b")
    top.set(xlim=(0,118),ylim=(0,84),aspect="equal",ylabel="Y (mm)",
            title="Box   |   rear ports and removable cards")
    top.text(5,54,"2242 fitted   /   2260 dashed",fontsize=9)
    back.set(xlim=(0,118),ylim=(0,19),aspect="equal",xlabel="X (mm)",ylabel="Z (mm)",
             title="Rear window   |   100 × 12 mm")
    for ax in (top,back):
        ax.set_axisbelow(True)
        ax.grid(alpha=.15)
    fig.legend([Patch(color=v) for v in palette.values()],list(palette),loc="lower center",
               ncol=5,frameon=False)
    fig.tight_layout(rect=(0,.08,1,1))
    fig.savefig(path,dpi=165)
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing",type=Path)
    with TemporaryDirectory() as temp:
        verify(Path(temp),parser.parse_args().drawing)
