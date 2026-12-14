"""Compare official FriendlyELEC / Radxa STEP solids with the current native A14 and Cube CAD."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import cadquery as cq
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
FILES = {
    "cm": (
        "CM3588_NAS_SDK_2309.stp",
        "095625b507cdd7e11b0291e70db92f904b42da9f2a30fc3d6b17766f770ac316",
    ),
    "orion": (
        "radxa_orion_o6n_3d_stp_v1.11.stp",
        "b05bc2847fd7bc98e9ebe643b50c3e3c786e83a87bb8e77fd06b5f37cb8af1ef",
    ),
}


def load_model(kind, archive, work):
    name, digest = FILES[kind]
    with ZipFile(archive) as source:
        (member,) = [n for n in source.namelist() if Path(n).name == name]
        data = source.read(member)
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f"Unexpected revision of {name}")
    step = work / name
    step.write_bytes(data)
    solids = cq.importers.importStep(str(step)).val().Solids()
    boxes = []
    for body in solids:
        b = body.BoundingBox()
        boxes.append([b.xmin, b.ymin, b.zmin, b.xmax, b.ymax, b.zmax])
    return solids, np.array(boxes)


def mesh(work, expr, *settings):
    src = work / "part.scad"
    src.write_text(expr)
    stl = work / "part.stl"
    subprocess.run(
        [
            "openscad",
            "--hardwarnings",
            "--export-format",
            "binstl",
            "-o",
            str(stl),
            *settings,
            str(src),
        ],
        check=True,
        capture_output=True,
    )
    return np.fromfile(
        stl, dtype=[("n", "<f4", 3), ("p", "<f4", (3, 3)), ("a", "<u2")], offset=84
    )["p"].astype(float)


def ray(mesh, u, v, axis=2):
    # Barycentric intersection with each non-edge-on triangle, rounded at STL tolerance.
    axes = [i for i in range(3) if i != axis]
    p, a, b = mesh[:, 0], mesh[:, 1] - mesh[:, 0], mesh[:, 2] - mesh[:, 0]
    i, j = axes
    det = a[:, i] * b[:, j] - a[:, j] * b[:, i]
    hit = np.abs(det) > 1e-10
    p, a, b, det = p[hit], a[hit], b[hit], det[hit]
    s = ((u - p[:, i]) * b[:, j] - (v - p[:, j]) * b[:, i]) / det
    t = (a[:, i] * (v - p[:, j]) - a[:, j] * (u - p[:, i])) / det
    mask = (s >= 0) & (t >= 0) & (s + t <= 1)
    return np.unique(np.round((p[:, axis] + s * a[:, axis] + t * b[:, axis])[mask], 4))


def clip(shape, bounds):
    lo, hi = bounds[:3], bounds[3:]
    return shape.intersect(cq.Solid.makeBox(*np.subtract(hi, lo), cq.Vector(*lo)))


def measure(cm, orion):
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        _, boxes = load_model("cm", cm, work)
        sizes = boxes[:, 3:] - boxes[:, :3]
        (module,) = boxes[np.all(np.isclose(sizes, [55, 65, 1.6], atol=0.02), axis=1)]
        (carrier,) = boxes[
            (sizes[:, 0] > 155) & (sizes[:, 1] > 110) & (sizes[:, 2] < 2)
        ]
        (chip,) = boxes[
            (sizes[:, 0] > 32)
            & (sizes[:, 0] < 33)
            & (sizes[:, 1] > 32)
            & (sizes[:, 1] < 33)
            & (boxes[:, 2] > 4.5)
        ]
        assert np.all(chip[:2] >= module[:2]) and np.all(chip[3:5] <= module[3:5])
        a14 = ROOT / "A14/cad/internal-assembly.scad"
        upper = mesh(work, f"use <{a14}>\n$fn=36; service_upper();")
        electronics = mesh(
            work,
            f'use <{ROOT}/A14/cad/A14-stock-retail.scad>\n$fn=36; retail_part(true,"board");',
        )
        host_top = electronics[:, :, 2].max()
        roof = min(z for z in ray(upper, 136.17, 166.13) if z > host_top)
        stack = chip[5] - carrier[5]
        solids, b = load_model("orion", orion, work)
        total = b[:, 3:].max(axis=0) - b[:, :3].min(axis=0)
        contour = ROOT / "Cube/cad/Para_Cube_Base.scad"

        def cube_part(name):
            return mesh(work, f"include <{contour}>", "-D", f'PART="{name}"')

        shell = cube_part("shell")
        rim = ray(shell, 78.271, 154.8)
        low, high = min(z for z in rim if z > 30), max(z for z in rim if z < 60)
        assert np.allclose([low, high], [39, 54]), rim
        fan_floor = cube_part("fan")[:, :, 2].min()
        deck = cube_part("board")[:, :, 2].min()
        cuts = []
        # I/O face at rear; its 120 mm PCB is centred in the 128 mm rear window.
        for y in (80.5, 81.3, 82.1):
            extents = []
            for i in np.where((b[:, 1] < y + 2.2) & (b[:, 4] > y) & (b[:, 5] > 6))[0]:
                shape = clip(solids[i], (40, y, -12, 165, y + 2.2, 25))
                if shape.Volume() > 0.001:
                    bb = shape.BoundingBox()
                    extents.append([bb.zmin, bb.zmax])
            assert len(extents) >= 6
            cuts.append([min(x[0] for x in extents), max(x[1] for x in extents)])
        low_port, high_port = cuts[1]
        # Interior rectangular region of the 120 mm fan gauge, away from all four screw bores.
        # x_world=180.82-x, y_world=237.3-y, z_world=deck+z (PCB lower face is z0).
        bounds = [
            180.82 - 125,
            237.3 - 115,
            fan_floor - deck,
            180.82 - 31,
            237.3 - 22,
            62 - deck,
        ]
        volume = 0
        intrusions = []
        for i in np.where(
            np.all((b[:, 3:] > bounds[:3]) & (b[:, :3] < bounds[3:]), axis=1)
        )[0]:
            common = clip(solids[i], bounds)
            volume += common.Volume()
            if common.Volume() > 0.001:
                intrusions.append(common.BoundingBox().zmax - bounds[2])
        assert volume > 0 and intrusions
        return {
            k: round(float(v), 3)
            for k, v in {
                "cm_step_stack": stack,
                "a14_carrier_top": host_top,
                "a14_deck_underside": roof,
                "a14_height_available": roof - host_top,
                "a14_chip_interference": host_top + stack - roof,
                "o6n_x": total[0],
                "o6n_y": total[1],
                "o6n_z": total[2],
                "cube_opening_height": high - low,
                "cube_min_port_span": min(h - l for l, h in cuts),
                "cube_excess_after_vertical_shift": high_port - low_port - (high - low),
                "cube_above_window": deck + high_port - high,
                "cube_below_window": low - deck - low_port,
                "cube_fan_intrusion": max(intrusions),
                "cube_fan_witness_volume": volume,
            }.items()
        }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cm_zip", type=Path)
    parser.add_argument("o6n_zip", type=Path)
    a = parser.parse_args()
    print(json.dumps(measure(a.cm_zip, a.o6n_zip), indent=2))
