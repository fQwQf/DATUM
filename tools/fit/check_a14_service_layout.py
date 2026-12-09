"""Verify battery space and bottom-access service in the common flat A14 chassis."""

import argparse
import csv
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
from check_internals import ROOT, TOL_MM3, render
from check_zoned import clear

ENTRY = ROOT / "A14/cad/internal-assembly.scad"


def check(work, output):
    output.mkdir(parents=True, exist_ok=True)
    probe = work / "subassembly.scad"

    def part(name, pack="lemur"):
        probe.write_text(f'use <{ENTRY}>\n$fn=36;service_part("{pack}","{name}");\n')
        return render(work, probe)

    upper, lower = part("upper"), part("lower")
    speakers, screws = part("speakers"), part("speaker_screws")
    electrical, leads, board_screws = (
        part("electronics"),
        part("speaker_wires"),
        part("board_screws"),
    )
    keys, pad, cover = part("keys"), part("backer"), part("cover")
    components = {
        "upper": upper,
        "lower": lower,
        "speakers": speakers,
        "screws": screws,
        "electrical": electrical,
        "leads": leads,
        "board_screws": board_screws,
        "keys": keys,
        "pad": pad,
        "cover": cover,
    }
    for (na, a), (nb, b) in combinations(components.items(), 2):
        clear(a, b, na + "/" + nb)
    assert len(speakers.decompose()) == 2
    assert len(upper.decompose()) == 1 and len(lower.decompose()) == 1
    # Remove individual pods downwards after unplugging their own leads and undoing two screws.
    pod_sweeps = []
    for pod in speakers.decompose():
        sweep = pod.minkowski_sum(
            mf.Manifold.cube([0.001, 0.001, 10]).translate([-0.0005, -0.0005, -10])
        )
        pod_sweeps.append(sweep)
        for name in ("upper", "electrical", "board_screws", "pad", "keys"):
            clear(sweep, components[name], "speaker extraction/" + name)
    # Compare to the previous flat shell. Only an internal seat cut and four internal bosses are permitted.
    probe.write_text(
        f"use <{ENTRY}>\nuse <{ROOT}/A14/cad/A14-lemur-fit.scad>\n"
        f"use <{ROOT}/shared/cad/laptop-mounts.scad>\n$fn=36; "
        'upper_case("A14") trial_base("forward"); lower_pan("A14") trial_base("forward");'
    )
    previous = render(work, probe)
    common = upper + lower
    removed = previous - common
    added = common - previous
    seat_allowance = mf.Manifold.cube([302.8, 115, 0.12]).translate([2.6, 9.55, 0.65])
    assert (removed - seat_allowance).volume() < TOL_MM3
    probe.write_text(
        f"use <{ENTRY}>\n$fn=36;for(r=[false,true]) on_speaker_side(r) speaker_bosses();"
    )
    bosses = render(work, probe)
    assert (added - bosses).volume() < TOL_MM3
    assert (added + removed).volume() > 5
    persistent = upper + speakers + screws + electrical + leads + board_screws
    interface = part("interface")
    for name in (
        "upper",
        "lower",
        "speakers",
        "speaker_wires",
        "electrical",
        "board_screws",
        "keys",
    ):
        body = leads if name == "speaker_wires" else components[name]
        clear(interface, body, "battery unplug stroke/" + name)
    lemur_lead = part("battery_lead", "lemur")
    for name, component in components.items():
        clear(lemur_lead, component, "Lemur lead/" + name)
    results = []
    for model in ("lemur", "thinkbook", "asus"):
        bodies = part("pack", model)
        gauge = part("gauge", model)
        front = part("finger", model)
        clear(interface, gauge, model + "/battery and unplug stroke")
        x, y, seat, xx, yy, newtop = bodies.bounding_box()
        top = gauge.bounding_box()[5]
        tol = mf.CrossSection.square([xx - x + 0.20, yy - y + 0.20]).translate(
            [x - 0.10, y - 0.10]
        )
        inflated = tol.extrude(top - seat).translate([0, 0, seat])
        for sweep in pod_sweeps:
            clear(sweep, inflated, model + "/speaker removal beside battery")
        for label, body in [
            ("speakers", speakers),
            ("screws", screws),
            ("electronics", electrical),
            ("speaker leads", leads),
            ("motherboard screws", board_screws),
            ("cover hardware", cover),
            ("pan", lower),
        ]:
            clear(inflated, body, model + "/" + label)
        clear(front, common + persistent, model + "/finger access")
        column = tol.extrude(8 - seat - 0.02).translate([0, 0, seat + 0.02])
        limits = {
            n: (column ^ o).bounding_box()[2]
            for n, o in [("keyboard", keys), ("touchpad", pad), ("chassis", upper)]
            if not (column ^ o).is_empty()
        }
        key_area = (tol ^ keys.project()).area()
        key_overlap = key_area / (xx - x + 0.20) if key_area else 0
        nominal = min(limits.values()) - newtop
        margin = min(limits.values()) - top
        # The terminal stroke is evaluated for Lemur in the existing harness model.
        # For unresolved pack contours check the space taken AFTER leaving the seat, not a fictitious fit.
        down = tol.extrude(12).translate([0, 0, seat - 12])
        clear(down, persistent, model + "/unplugged pack exit below seat plane")
        if model == "asus":
            clear(
                tol.extrude(top - seat + 12).translate([0, 0, seat - 12]),
                persistent + pad + keys,
                model + "/whole screened pack extraction",
            )
            assert margin >= 0.50
        else:
            assert margin < 0.5
        results.append(
            [
                model,
                round(y, 3),
                round(yy, 3),
                round(138 - yy, 3),
                round(key_overlap, 3),
                round(limits.get("touchpad", 0) - top, 3),
                round(nominal, 3),
                round(margin, 3),
            ]
        )
    with (output / "layouts.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(
            [
                "stock_pack",
                "front_y_mm",
                "rear_y_mm",
                "to_board_mm",
                "keyboard_overlap_with_xy_tol_mm",
                "touchpad_screened_gap_mm",
                "minimum_new_gap_mm",
                "minimum_screened_gap_mm",
            ]
        )
        w.writerows(results)
    for angle in (0, 105):
        probe.write_text(
            f"use <{ROOT}/A14/cad/DATUM_A14_v44_Fanless.scad>\n$fn=36;a14_lid({angle});"
        )
        lid = render(work, probe)
        clear(
            lid,
            speakers + screws + leads + interface + part("gauge", "asus"),
            f"modules/lid {angle}",
        )
    for row in results:
        print(*row)
    print(
        "Two speaker modules and the ASUS screened pack clear bottom removal; exterior difference confined to internal seat and bosses."
    )
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        check(Path(folder), args.output)
