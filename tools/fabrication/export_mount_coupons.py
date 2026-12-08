"""Export two machinable 6061-T6 mount test pieces as exact STEP solids (mm)."""
import argparse
import os
from pathlib import Path
import sys

sys.path.append(os.environ.get("FREECAD_LIB", "/usr/lib/freecad/lib"))
import FreeCAD as App
import Part

V = App.Vector


def bore(x, y, z, diameter, depth):
    return Part.makeCylinder(diameter / 2, depth, V(x, y, z))


def a14():
    # Retain the worst-case keyboard-seat roof. Thicken only the fixture ears.
    plate = Part.makeBox(30, 20, .45, V(0, 0, 5.75))
    boss = bore(15, 10, 2.75, 4.8, 3.02)
    part = plate.fuse(boss)
    for x in (0, 23):
        part = part.fuse(Part.makeBox(7, 20, 2, V(x, 0, 6.2)))
        part = part.cut(bore(x + 3.5, 10, 5.7, 3.2, 2.6))
    return part.cut(bore(15, 10, 2.70, 1.60, 2.80)).removeSplitter()


def p15():
    # CAD Y=114 translates to coupon Y=10. X is unchanged.
    clamp = Part.makeBox(13, 20, 5.10, V(0, 0, 5.10))
    rib = Part.makeBox(43, 8, 2.60, V(8, 6, 5.10))
    boss = bore(51, 10, 4.20, 4.8, 3.50)
    part = clamp.fuse(rib).fuse(boss).cut(bore(51, 10, 4.15, 1.60, 3.60))
    for y in (5, 15):
        part = part.cut(bore(4, y, 5, 3.2, 5.3))
    return part.removeSplitter()


def export(model, shape, output):
    assert shape.isValid() and len(shape.Solids) == 1
    path = output/f"{model}-mount-test.step"
    shape.exportStep(str(path))
    reopened = Part.read(str(path))
    assert reopened.isValid() and len(reopened.Solids) == 1
    assert abs(reopened.Volume - shape.Volume) < .0001
    print(f"{path.name}: {reopened.Volume:.3f} mm³, one solid")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    dest = parser.parse_args().output
    dest.mkdir(exist_ok=True, parents=True)
    export("A14", a14(), dest)
    export("P15", p15(), dest)
