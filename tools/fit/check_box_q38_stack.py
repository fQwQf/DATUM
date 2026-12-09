"""Check Q38's native mechanical datums and the host-top-to-module gap in the Box."""
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np
import pcbnew

from check_internals import ROOT, render

SCAD = ROOT/"Box/cad/rear-io-fit.scad"
HOST = ROOT/"Box/pcb/q38/Box-Q38-carrier.kicad_pcb"


def xy(point):
    return round(4+pcbnew.ToMM(point.x), 4), round(78-pcbnew.ToMM(point.y), 4)


def check(work):
    hood = render(work, SCAD.with_name("field-terminal.scad"), 'PART="hood"', "POSITIONS=7")
    substrate = render(work, SCAD, 'PART="q38_substrate"')
    assert np.allclose(substrate.bounding_box(), [76,13,10.3,114,51,11.9])
    # Recover hole centres from the four inner loops of the actual STL.
    holes = {}
    for contour in substrate.slice(11).to_polygons():
        span = np.ptp(contour, axis=0)
        if max(span) < 3:
            assert np.allclose(span, [2,2], atol=.005)
            centre = (np.max(contour,axis=0)+np.min(contour,axis=0))/2
            holes[tuple(np.round(centre,4))] = span
    expected = {(78,15), (112,15), (78,49), (112,49)}
    assert set(holes) == expected
    board = pcbnew.LoadBoard(str(HOST))
    rings = [d for d in board.GetDrawings() if isinstance(d,pcbnew.PCB_SHAPE)
             and d.GetLayer()==pcbnew.Dwgs_User and d.GetShape()==pcbnew.SHAPE_T_CIRCLE]
    assert {xy(r.GetCenter()) for r in rings} == expected
    assert all(abs(pcbnew.ToMM(r.GetRadius())-1) < .001 for r in rings)
    for footprint in board.GetFootprints():
        for pad in footprint.Pads():
            assert not (xy(pad.GetPosition()) in expected and pad.GetDrillSize().x > 0)

    # Intersect the complete roof with a vertical prism over the entire module.
    column = mf.Manifold.cube((38,38,20)).translate((76,13,8.3))
    overhead = (hood ^ column).bounding_box()[2]
    for gap in (1.5, 2.0, 2.5, 2.7, 3.0, 3.2, 3.3):
        module = render(work,SCAD,'PART="module"',f"Q38_GAP={gap}")
        collision = (hood ^ module).volume()
        margin = overhead - module.bounding_box()[5]
        assert abs(margin-(3.2-gap)) < .002
        assert (collision>.1) == (gap>3.2)
        print(f"PCB gap {gap:.2f} mm | roof margin {margin:+.2f} mm | intersection {collision:.2f} mm³")
    print("Four 2 mm module holes match host drawing marks; no corresponding host drills.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        check(Path(directory))
