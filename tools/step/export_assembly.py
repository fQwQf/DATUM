"""Export one DATUM assembly as a named, 105-degree STEP model."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

import manifold3d as manifold
import numpy as np

# Debian packages FreeCAD's extension modules outside Python's site-packages.
sys.path.append(os.environ.get("FREECAD_LIB", "/usr/lib/freecad/lib"))
import FreeCAD as App
import Import
import Part

ROOT = Path(__file__).resolve().parents[2]
ANGLE = 105


def render_component(source, work, label, expression):
    wrapper = work / (label + ".scad")
    wrapper.write_text(f"include <{source.as_posix()}>\n{expression};\n")
    mesh = work / (label + ".stl")
    result = subprocess.run(
        ["openscad", "-D", 'PART="step_component"', "-D", f"LID_OPEN_ANGLE={ANGLE}",
         "--export-format", "binstl",
         "-o", str(mesh), str(wrapper)], capture_output=True, text=True,
    )
    if result.returncode or re.search(r"^(ERROR|WARNING):", result.stderr, re.M):
        raise RuntimeError(f"{label}: {result.stderr}")
    return mesh


def component_solids(path):
    # Use the historical 0.5 µm coplanar simplification before sewing faces.
    record = np.dtype([("normal", "<f4", 3), ("vertices", "<f4", (3, 3)), ("attribute", "<u2")])
    triangles = np.fromfile(path, dtype=record, offset=84)["vertices"]
    vertices, indices = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    mesh = manifold.Mesh(np.ascontiguousarray(vertices), np.asarray(indices.reshape(-1, 3), dtype="uint32"))
    body = manifold.Manifold(mesh)
    if body.is_empty() or body.status() != manifold.Error.NoError:
        mesh.merge()
        body = manifold.Manifold(mesh)
    if body.is_empty() or body.status() != manifold.Error.NoError:
        raise ValueError(f"Non-manifold mesh: {path.name}")
    body = body.simplify(0.0005)
    units = body.decompose()
    if any(unit.volume() < 0 for unit in units):
        units = [body]  # Cavity shells belong to their surrounding solid.
    solids = []
    for unit in units:
        triangulation = unit.to_mesh()
        points = triangulation.vert_properties[:, :3]
        verts, remap = np.unique(points, axis=0, return_inverse=True)
        facets = remap.reshape(-1)[triangulation.tri_verts]
        topology = ([App.Vector(*p) for p in verts], [tuple(map(int, f)) for f in facets])
        shape = Part.Shape()
        shape.makeShapeFromMesh(topology, 0.000005)
        shells = shape.Shells
        if not shells or not all(shell.isClosed() for shell in shells):
            raise ValueError(f"Open shell: {path.name}")
        solid = Part.makeSolid(shells[0]) if len(shells) == 1 else Part.Solid(shells)
        if solid.Volume < 0:
            solid.reverse()
        refined = solid.removeSplitter()
        if refined.isValid():
            solid = refined
        if not solid.isValid():
            raise ValueError(f"Invalid solid: {path.name}")
        solids.append(solid)
    return solids


def read_hinge(source, work):
    probe = work / "hinge.scad"
    probe.write_text(f"include <{source.as_posix()}>\necho(step_hinge=[PIVOT_Y,PIVOT_Z]);\n")
    result = subprocess.run(["openscad", "-D", 'PART="step_component"', "-o",
                             str(work / "hinge.csg"), str(probe)], capture_output=True, text=True, check=True)
    m = re.search(r"ECHO: step_hinge = (\[[^\]]+\])", result.stderr)
    if not m:
        raise ValueError(result.stderr)
    return json.loads(m[1])


def compound(shapes):
    return shapes[0] if len(shapes) == 1 else Part.Compound(shapes)


def board_parts(board, points):
    selected = []
    for point in points:
        matches = [s for s in board if (s.BoundBox.Center - App.Vector(*point)).Length < 0.005]
        if len(matches) != 1:
            raise ValueError(f"Expected one board solid at {point}, found {len(matches)}")
        selected.append(matches[0].copy())
    return compound(selected).translated(App.Vector(76, 190, 5.175))


def export(model, output, work, jobs):
    folder = ROOT / model / "cad"
    source = folder / "assembly.scad"
    groups = json.loads((folder / "step-parts.json").read_text())
    hinge_y, hinge_z = read_hinge(source, work)
    with ThreadPoolExecutor(max_workers=jobs) as pool:
        futures = {name: pool.submit(render_component, source, work, name, part["scad"])
                   for name, part in groups.items() if "scad" in part}
        meshes = {name: future.result() for name, future in futures.items()}
    doc = App.newDocument(model + "_Assembly")
    board = Part.read(str(folder / "mainboard.step")).Solids if model == "A14" else []
    features = []
    for label, spec in groups.items():
        if "part" in spec:
            shape = Part.read(str(ROOT / spec["part"])).translated(App.Vector(*spec["translate"]))
        elif "board_centres_mm" in spec:
            shape = board_parts(board, spec["board_centres_mm"])
        else:
            mesh = ROOT / spec["mesh"] if "mesh" in spec else meshes[label]
            shape = compound(component_solids(mesh))
        if label.startswith("Display_"):
            shape.rotate(App.Vector(0, hinge_y, 0), App.Vector(1, 0, 0), -ANGLE)
            shape.translate(App.Vector(0, 0, hinge_z))
        if model == "P15":
            shape.translate(App.Vector(0, 0, -0.45))
        obj = doc.addObject("Part::Feature", label)
        obj.Label = label
        obj.Shape = shape
        features.append(obj)
    doc.recompute()
    solid_count = sum(len(f.Shape.Solids) for f in features)
    volume = sum(f.Shape.Volume for f in features)
    # Keep an existing deliverable intact if conversion or readback fails.
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        candidate = Path(staging) / output.name
        Import.export(features, str(candidate))
        restored = Part.read(str(candidate)).Solids
        if (len(restored) != solid_count or not all(s.isValid() for s in restored)
                or not math.isclose(sum(s.Volume for s in restored), volume, abs_tol=0.01, rel_tol=1e-8)):
            raise ValueError("STEP readback failed for solid count, validity or total volume")
        candidate.replace(output)
    print(f"{output}: {len(features)} groups, {solid_count} valid solids")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=("A14", "P15"))
    parser.add_argument("--output-dir", type=Path, default=ROOT / "build" / "step")
    parser.add_argument("--jobs", type=int, choices=range(1, 33), default=2, metavar="N")
    args = parser.parse_args()
    args.output_dir.mkdir(exist_ok=True, parents=True)
    output = args.output_dir.resolve() / f"DATUM-{args.model}-assembly-105deg.step"
    with tempfile.TemporaryDirectory() as temporary:
        export(args.model, output, Path(temporary), args.jobs)


if __name__ == "__main__":
    main()
