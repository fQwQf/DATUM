"""Export exact pre-tap cover coupons and a retainer blank in mm, in assembly coordinates."""
import argparse
from pathlib import Path
from export_mount_coupons import Part, V, bore


def coupon_shapes():
    # Fixture holes are outside the screw seat. The upper coupon copies the thin A14 roof.
    lower=Part.makeBox(16,28,.75,V(-8,-14,0)).fuse(bore(0,0,.74,6,.76))
    lower=lower.cut(bore(0,0,-.01,4.55,.81)).cut(bore(0,0,.79,2.30,.72))
    upper=Part.makeBox(28,16,1.075,V(-14,-8,5.75)).fuse(bore(0,0,1.50,6,4.26))
    upper=upper.cut(bore(0,0,1.49,5,.66)).cut(bore(0,0,2.14,2.45,1.86))
    upper=upper.cut(bore(0,0,3.99,1.60,2.26))
    for p in (-10,10):
        lower=lower.cut(bore(0,p,-.01,3.2,.78))
        upper=upper.cut(bore(p,0,5.7,3.2,1.2))
    ring=bore(0,0,1.5,4.2,.30).cut(bore(0,0,1.49,1.65,.32))
    return {"panel":lower,"anchor":upper,"PA66-keeper":ring}


def main(output):
    output.mkdir(parents=True,exist_ok=True)
    solids=[]
    for name,part in coupon_shapes().items():
        shape=part.removeSplitter()
        path=output/f"cover-{name}.step"
        assert shape.isValid() and len(shape.Solids)==1
        shape.exportStep(str(path))
        imported=Part.read(str(path))
        assert imported.isValid() and len(imported.Solids)==1
        assert abs(imported.Volume-shape.Volume)<.0001
        assert all(imported.common(other).Volume<.0001 for other in solids)
        solids.append(imported)
        print(f"{path.name}: {imported.Volume:.3f} mm³")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    main(parser.parse_args().output)
