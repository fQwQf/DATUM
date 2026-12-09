"""Check current internal envelopes in millimetres. Run in a clone containing the v44 commit."""
import argparse
from itertools import combinations
from pathlib import Path
import subprocess
import tempfile

import manifold3d as mf
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
BASE = "796cf7bb2d0dcf85a85056e73e80f662bd8ae9e4"
PARTS = {
    "A14": "pack guides backer board ssd wifi soc tim spreader contacts speakers".split(),
    "P15": "pack guides board ssds ram wifi blowers fins soc tim cooler speakers".split(),
}
# Thin coincident contact faces rendered to float32 STL can differ by a few microns.
TOL_MM3 = 0.02


def render(work, entry, *settings):
    dest = work / "mesh.stl"
    cmd = ["openscad", "--hardwarnings", "--export-format", "binstl", "-o", str(dest)]
    for setting in settings:
        cmd.extend(["-D", setting])
    subprocess.run(cmd + [str(entry)], capture_output=True, check=True)
    dtype = [("n", "<f4", 3), ("p", "<f4", (3, 3)), ("attr", "<u2")]
    triangles = np.fromfile(dest, dtype=dtype, offset=84)["p"]
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    solid = mf.Manifold(mf.Mesh(vertices, indices.reshape(-1, 3).astype("uint32")))
    if solid.status() != mf.Error.NoError or solid.is_empty():
        raise ValueError(f"Invalid solid in {entry}: {settings}")
    return solid


def check(work, model):
    entry = next((ROOT / model / "cad").glob("*v44*.scad"))
    original = work / "baseline" / entry.relative_to(ROOT)
    for path in (entry, ROOT / "shared/cad/DATUM_v44_common.scad"):
        copy = work / "baseline" / path.relative_to(ROOT)
        copy.parent.mkdir(parents=True, exist_ok=True)
        copy.write_bytes(subprocess.check_output(["git", "show", f"{BASE}:{path.relative_to(ROOT)}"], cwd=ROOT))
    shells = []
    for angle in (0, 105):
        settings = ("SHOW_INTERNALS=false", f"LID_OPEN_ANGLE={angle}")
        shell = render(work, entry, *settings)
        shells.append(shell)
        old = render(work, original, *settings)
        if model == "P15":
            from laptop_case import revised_shell
            old = revised_shell(work,old,model)
        delta = (shell-old).volume() + (old-shell).volume()
        if delta > TOL_MM3:
            raise ValueError(f"{model} exterior changed at {angle}° by {delta} mm³")
        print(f"{model} {angle}° unexplained shell symmetric difference {delta:.6f} mm³")
    probe = work / "part.scad"
    shapes = {}
    for part in PARTS[model]:
        probe.write_text(f'use <{entry.with_name("internal-fit.scad")}>\n$fn=36; {model.lower()}_internal_fit("{part}");\n')
        shapes[part] = render(work, probe)
    if model == "P15":
        for name in ("screws","cover_screws","keepers"):
            shapes[name] = render(work,entry,f'SERVICE_PART="{name}"')
    for (left, a), (right, b) in combinations([("shell", shell), *shapes.items()], 2):
        volume = (a ^ b).volume()
        if volume > TOL_MM3:
            raise ValueError(f"{model} {left}/{right}: {volume:.5f} mm³ collision")
    probe.write_text(f'use <{entry.with_name("internal-fit.scad")}>\n{model.lower()}_internal_fit("wire_space");\n')
    wires = render(work, probe)
    for name, part in shapes.items():
        if (part ^ wires).volume() > TOL_MM3 or (part ^ shells[0]).volume() > TOL_MM3:
            raise ValueError(f"{model} {name}: wiring reservation or closed shell interference")
    if any((body ^ wires).volume() > TOL_MM3 for body in shells):
        raise ValueError(f"{model} wiring intersects shell")
    if model == "A14":
        def battery_fixture(name):
            probe.write_text(f'use <{entry.with_name("internal-fit.scad")}>\na14_internal_fit("{name}");\n')
            return render(work, probe)

        gauge = battery_fixture("pack_gauge")
        finger = battery_fixture("finger_space")
        obstacles = [*shells, wires, *(body for name, body in shapes.items() if name != "pack")]
        for fixture in (gauge, finger):
            if any((fixture ^ body).volume() > TOL_MM3 for body in obstacles):
                raise ValueError("A14 battery tolerance or pull-tab envelope obstructed")
        if (gauge ^ finger).volume() > TOL_MM3 or (shapes["pack"]-gauge).volume() > TOL_MM3:
            raise ValueError("A14 pack, gauge and pull-tab reservations disagree")
        backer_z = shapes["backer"].bounding_box()[2]
        nominal = backer_z - shapes["pack"].bounding_box()[5]
        remaining = backer_z - gauge.bounding_box()[5]
        if remaining < 0.50:
            raise ValueError(f"A14 residual battery clearance {remaining:.3f} mm")
        print(f"A14 pack clearance to backer: nominal {nominal:.3f} mm, screened {remaining:.3f} mm")
    if model == "P15":
        probe.write_text(f'use <{entry.with_name("internal-fit.scad")}>\np15_internal_fit("pack_gauge");\n')
        gauge = render(work, probe)
        footprint = gauge.project().offset(.10)
        pack_top = gauge.bounding_box()[5]
        column = footprint.extrude(14).translate([0,0,1.41])
        obstacles = [*shells, wires, *(body for name, body in shapes.items() if name != "pack")]
        ceilings = [(column ^ body).bounding_box()[2] for body in obstacles if not (column ^ body).is_empty()]
        free = min(ceilings) - pack_top
        assert free >= .50, free
        print(f"P15 shell/deck-only screened pack clearance {free:.3f} mm; space for additional deck hardware "
              f"with 0.50 mm running clearance {free-.50:.3f} mm")
    cooler = shapes.get("spreader", shapes.get("cooler"))
    for name in ("ssd", "ssds", "wifi", "ram"):
        if name in shapes and (shapes[name].project() ^ cooler.project()).area() > 0.01:
            raise ValueError(f"{model} {name}: cooler overlaps vertical removal projection")
    all_parts = mf.Manifold.batch_boolean(list(shapes.values()), mf.OpType.Add)
    full = render(work, entry)
    assembled = shell + all_parts
    if (full-assembled).volume() + (assembled-full).volume() > TOL_MM3:
        raise ValueError(f"{model} check does not cover the default assembly")
    w,d,r,h = (304.8,214.8,2.2,5) if model == "A14" else (344.4,234.4,2.4,9.2)
    xy = w*d - (4-np.pi)*r*r
    print(f"{model} XY union {all_parts.project().area():.1f}/{xy:.1f} mm²; "
          f"XYZ union {all_parts.volume()/1000:.1f}/{xy*h/1000:.1f} cm³")
    return shapes


def check_board(shape):
    import pcbnew
    from board_mounts import with_mount_holes
    board = pcbnew.LoadBoard(str(next((ROOT/"P15/pcb").glob("*v44*.kicad_pcb"))))
    outline = pcbnew.SHAPE_POLY_SET()
    if not board.GetBoardPolygonOutlines(outline) or outline.OutlineCount() != 1:
        raise ValueError("Open or disconnected P15 PCB outline")
    edge = outline.Outline(0)
    points = [[37+pcbnew.ToMM(p.x), 222-pcbnew.ToMM(p.y)] for p in edge.CPoints()]
    profile = mf.CrossSection([np.array(points)], mf.FillRule.EvenOdd)
    board_outline = profile
    profile=with_mount_holes(board,profile,lambda p:(37+pcbnew.ToMM(p.x),222-pcbnew.ToMM(p.y)))
    for fp in board.GetFootprints():
        if fp.GetFPID().GetLibNickname() == "MountingHole":
            continue
        for pad in fp.Pads():
            if pad.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH:
                p = pad.GetPosition()
                radius = pcbnew.ToMM(pad.GetDrillSize().x)/2
                profile -= mf.CrossSection.circle(radius,48).translate([37+pcbnew.ToMM(p.x),222-pcbnew.ToMM(p.y)])
    delta = (profile-shape.project()).area() + (shape.project()-profile).area()
    if delta > 0.02:
        raise ValueError(f"PCB/SCAD profile difference {delta} mm²")
    footprints = []
    for footprint in board.GetFootprints():
        if footprint.GetFPID().GetLibNickname()=="MountingHole":
            continue
        # Current connectors have lands and alignment holes; early reservations are rectangles.
        items = list(footprint.Pads()) or list(footprint.GraphicalItems())
        box = items[0].GetBoundingBox()
        for item in items[1:]:
            box.Merge(item.GetBoundingBox())
        x,y = pcbnew.ToMM(box.GetLeft()),pcbnew.ToMM(box.GetBottom())
        bounds = mf.CrossSection.square([pcbnew.ToMM(box.GetWidth()),pcbnew.ToMM(box.GetHeight())]).translate([37+x,222-y])
        if (bounds-board_outline).area() > 0.01:
            raise ValueError(footprint.GetReference()+" exceeds board outline")
        footprints.append((footprint.GetReference(),bounds))
    for (left,a),(right,b) in combinations(footprints,2):
        if (a ^ b).area() > 0.01:
            raise ValueError(f"{left}/{right}: overlapping placement rectangles")
    print(f"P15 KiCad profile difference {delta:.6f} mm²; {len(footprints)} placement rectangles clear")


def draw(models, filename):
    from matplotlib import pyplot as plt
    from matplotlib.patches import Rectangle, Patch
    colors = {"pack":"#9fcda7","board":"#91b4d4","blowers":"#b2b6ba","fins":"#bd8e6b",
              "spreader":"#d58856","cooler":"#d58856","speakers":"#9d948c",
              "ssd":"#526b88","ssds":"#526b88","wifi":"#866d92","ram":"#928a52"}
    fig, axes = plt.subplots(1,2,figsize=(12.8,5.8),sharex=True,sharey=True,layout="constrained")
    for ax,(model,parts) in zip(axes,models.items()):
        w,d = (308,218) if model=="A14" else (348,238)
        ax.add_patch(Rectangle((0,0),w,d,facecolor="#f3f1ee",edgecolor="#555",lw=1))
        for name in colors:
            if name not in parts:
                continue
            for contour in parts[name].project().to_polygons():
                ax.fill(contour[:,0],contour[:,1],color=colors[name],ec="#464747",linewidth=.55)
        ax.set(xlim=(-7,355),ylim=(-6,245),aspect="equal",title=f"{model}   ·   {w} × {d} mm",xlabel="X (mm)")
    axes[0].set_ylabel("Y (mm)   ·   hinge at rear")
    legend=[("pack","Battery"),("board","Mainboard"),("ssd","SSD"),("wifi","Wi-Fi"),("ram","LPCAMM2"),("blowers","Blowers"),("cooler","Thermal path"),("fins","Fins"),("speakers","Speakers")]
    fig.legend(handles=[Patch(facecolor=colors[key],label=name) for key,name in legend],loc="outside lower center",ncol=5,frameon=False)
    fig.savefig(filename,dpi=150)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--drawing", type=Path)
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        models = {m:check(Path(tmp),m) for m in PARTS}
        check_board(models["P15"]["board"])
        if args.drawing:
            draw(models,args.drawing)
