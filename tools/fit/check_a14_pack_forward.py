"""Sweep the stock 73.32 Wh pack along Y in the assembled flat A14."""
import argparse
import csv
from pathlib import Path
from tempfile import TemporaryDirectory

from check_internals import ROOT, TOL_MM3, render


def compare(output):
    entry = ROOT / "A14/cad/internal-assembly.scad"
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        probe = work / "probe.scad"

        def solid(body):
            probe.write_text(f"use <{entry}>\n$fn=36; {body}")
            return render(work, probe)

        obstacles = [solid(f'service_part("thinkbook","{name}");')
                     for name in ("keys", "lower", "upper", "backer")]
        new = solid("thinkbook_trial_envelope(3.20);")
        swollen = solid("thinkbook_trial_envelope(3.20, true);")
        top = swollen.bounding_box()[5]
        pad_gap = obstacles[-1].bounding_box()[2] - top
        rows = []
        for front in (3.20, 2.75, 2.71, 2.675, 2.67, 2.55):
            body = new.translate([0, front - 3.20, 0])
            collisions = [(body ^ obstacle).volume() for obstacle in obstacles]
            y0, y1 = body.bounding_box()[1:5:3]
            key_gap = obstacles[0].bounding_box()[1] - y1
            # The front rim face is taken from the actual collision solid at this X and Z.
            hit = body ^ obstacles[1]
            rows.append([front, round(key_gap, 4), *[round(v, 4) for v in collisions],
                         round(hit.bounding_box()[4] - y0, 4) if hit.volume() > TOL_MM3 else 0,
                         round(pad_gap, 4)])
        assert rows[0][1] < -0.52 and rows[0][3] < TOL_MM3
        assert rows[-2][1] >= 0 and rows[-2][3] > TOL_MM3
        assert all(r[-1] < 0 for r in rows)
    output.parent.mkdir(parents=True, exist_ok=True)
    with output.open("w", newline="") as dest:
        writer = csv.writer(dest, lineterminator="\n")
        writer.writerow(["front_y_mm", "keyboard_plan_gap_mm", "keyboard_hit_mm3",
                         "lower_pan_hit_mm3", "upper_shell_hit_mm3", "new_pack_touchpad_hit_mm3",
                         "front_rim_penetration_mm", "screened_touchpad_gap_mm"])
        writer.writerows(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    compare(parser.parse_args().output)
