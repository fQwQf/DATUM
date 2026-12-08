"""Measure the rejected flush-mount TM21R trial against the current Box."""
from pathlib import Path
import tempfile
from check_internals import ROOT, render

entry = ROOT/"Box/cad/rear-lan-trial.scad"
base = ROOT/"Box/cad/Para_Box_v1.2_RK3572.scad"
with tempfile.TemporaryDirectory() as temp:
    def shape(path, name):
        return render(Path(temp),path,f'PART="{name}"')
    panel = shape(entry,"panel")
    window = shape(entry,"window")
    top = shape(entry,"top")
    sunk = shape(entry,"sunk")
    gauge = shape(base,"gauge")
    shell = shape(base,"hood")
    slot_top = window.bounding_box()[5]
    slot_bottom = window.bounding_box()[2]
    notch = panel.bounding_box()[5] - panel.bounding_box()[2] - (slot_top-slot_bottom)
    print(f"Box rear slot {slot_top-slot_bottom:.2f}; HRS reference cutout "
          f"height including latch notch exceeds slot by {notch:.2f} mm")
    overlap = (sunk ^ gauge).volume()
    print(f"At PCB top, body exceeds window top by {top.bounding_box()[5]-slot_top:.2f} mm. "
          f"At lowered seat Z={sunk.bounding_box()[2]:.2f}, two bodies overlap screened pack with clearance "
          f"by {overlap:.1f} mm³.")
    assert notch > 2.69 and overlap > 0 and (top ^ shell).volume() > 0
