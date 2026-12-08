"""Check mechanical NPTH from the actual KiCad footprint against the CAD drills."""
import manifold3d as mf
import pcbnew
import numpy as np


def with_mount_holes(board, profile, transform):
    holes = [fp for fp in board.GetFootprints() if fp.GetFPID().GetLibNickname()=="MountingHole"]
    assert {fp.GetReference() for fp in holes}=={"H1","H2","H3","H4"}
    for fp in holes:
        pad, = fp.Pads()
        assert pad.GetAttribute()==pcbnew.PAD_ATTRIB_NPTH
        assert (pad.GetDrillSize().x,pad.GetDrillSize().y)==(2200000,2200000)
        x,y=transform(pad.GetPosition())
        for other in board.GetFootprints():
            if other.GetFPID().GetLibNickname()=="MountingHole":
                continue
            for item in other.GraphicalItems():
                box=item.GetBoundingBox()
                a,b=transform(box.GetOrigin())
                c,d=transform(box.GetEnd())
                nearest=np.clip([x,y],[min(a,c),min(b,d)],[max(a,c),max(b,d)])
                assert np.linalg.norm([x-nearest[0],y-nearest[1]])>=2.45,(fp.GetReference(),other.GetReference())
        courtyard=mf.CrossSection.circle(2.45,48).translate([x,y])
        assert (courtyard-profile).area()<.001
        profile=profile-mf.CrossSection.circle(1.10,48).translate([x,y])
    return profile
