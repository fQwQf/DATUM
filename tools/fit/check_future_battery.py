"""Check future sealed-pack reservations in the current A14, P15 and seven-terminal Box."""
import argparse
import csv
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
from check_internals import ROOT, render, TOL_MM3

FUTURE = ROOT / "shared/cad/future-battery.scad"
# Only modelled hardware is included. Removed parts differ with service direction.
CONFIG = {
    "A14": (
        ["A14/cad/internal-assembly.scad"],
        'service_upper(); for(n=["keys","backer","electronics","speakers","speaker_screws",'
        '"speaker_wires","board_screws"]) service_part("lemur",n);'
        'power_bay_board();power_bay_components();',
        'service_lower();service_part("lemur","cover");',
        'service_part("lemur","interface");', -1, 72),
    "P15": (
        ["P15/cad/internal-fit.scad", "P15/cad/DATUM_P15_v44_CD8180.scad",
         "shared/cad/laptop-mounts.scad", "shared/cad/cover-fasteners.scad"],
        'upper_case("P15") p15_base();for(n=["keyboard_allowance","guides","board","ssds","ssd_power",'
        '"ram","wifi","blowers","fins","soc","cooler","speakers"]) p15_internal_fit(n);'
        'laptop_screws("P15");',
        'lower_pan("P15") p15_base();cover_screw_set("P15");cover_rings("P15");',
        'p15_internal_fit("battery_interface");', -1, 94),
    "Box": (
        ["Box/cad/dual-lan-fit.scad", "Box/cad/field-terminal.scad"],
        'revised_base();io_card();package_body(true);pins("pegs");pins("metal");'
        'io_screws();link_envelope();',
        'port_main();trial_hood();terminal_body();terminal_carrier();terminal_screws();'
        'sh_mated();sh_leads();sh_strap();',
        'flex();', 1, 15),
}


def no_overlap(a, b, label):
    overlap = (a ^ b).volume()
    if overlap > TOL_MM3:
        raise ValueError(f"{label}: overlap {overlap:.3f} mm³")


def export_step(mesh, expected, path):
    sys.path.insert(0, str(ROOT / "tools/step"))
    from export_assembly import component_solids, Part

    solid, = component_solids(mesh)
    solid.exportStep(str(path))
    reopened = Part.read(str(path))
    bounds = reopened.BoundBox
    result = (bounds.XMin, bounds.YMin, bounds.ZMin, bounds.XMax, bounds.YMax, bounds.ZMax)
    if (len(reopened.Solids) != 1 or not reopened.isValid()
            or abs(reopened.Volume - expected.volume()) > .05
            or any(abs(a-b) > .001 for a, b in zip(result, expected.bounding_box()))):
        raise ValueError("STEP readback does not match pack geometry: " + str(path))


def check(model, work, step_dir=None):
    files, stays, removed, interface, direction, target = CONFIG[model]
    source = "".join(f"use <{ROOT / f}>\n" for f in files) + f"use <{FUTURE}>\n"
    probe = work / "part.scad"

    def shape(code):
        probe.write_text(source + "$fn=36;\n" + code)
        return render(work, probe)

    fixed, removable, mating = [shape(code) for code in (stays, removed, interface)]
    pack, screened, protection, lead, tab = [shape(f'{part}("{model}"{extra});')
        for part, extra in [("future_pack", ""), ("future_pack", ",true"),
                            ("protection", ""), ("lead", ""), ("lift_slot", "")]]
    if len(pack.decompose()) != 1 or (protection - pack).volume() > TOL_MM3:
        raise ValueError(model + " protection must fit entirely inside one pack")
    chassis = fixed + removable
    no_overlap(screened, chassis + mating, model + " screened pack")
    no_overlap(tab, screened + chassis + mating, model + " lifting tab")
    no_overlap(lead, chassis, model + " battery lead")
    if (lead ^ mating).volume() < .01 or lead.min_gap(pack, 2) > .002:
        raise ValueError(model + " lead does not join pack to reserved interface")
    # The disconnected lead stays on the pack. Any removable lead fixtures
    # are detached before translating it straight out.
    extent = 20
    stroke = mf.Manifold.cube((.001, .001, extent)).translate(
        (-.0005, -.0005, -extent if direction < 0 else 0))
    body = screened + tab
    if model == "P15":
        # The lead extends past the front PCB edge. After unplugging, shift
        # the whole pack forward first so the lead can exit beside the PCB.
        shift = (0, -2, 0)
        slide = mf.Manifold.cube((.001, 2, .001)).translate((-.0005, -2, -.0005))
        no_overlap(body.minkowski_sum(slide), fixed, "P15 forward slide")
        no_overlap(lead.minkowski_sum(slide), fixed, "P15 lead forward slide")
        body = body.translate(shift)
        lead = lead.translate(shift)
    no_overlap(body.minkowski_sum(stroke), fixed, model + " body extraction")
    # Moving lead tip can start inside a mated connector reservation.
    no_overlap(lead.minkowski_sum(stroke), fixed, model + " lead extraction")
    # Shift the screened pack vertically to locate its first upper obstruction.
    upper = chassis + mating
    lo, hi = 0, 2.5
    if (screened.translate((0, 0, hi)) ^ upper).volume() <= TOL_MM3:
        raise ValueError(model + " increase upper search bracket")
    for _ in range(15):
        mid = (lo + hi) / 2
        if (screened.translate((0, 0, mid)) ^ upper).volume() > TOL_MM3:
            hi = mid
        else:
            lo = mid
    if lo < .499:
        raise ValueError(f"{model}: {lo:.3f} mm above screened pack")
    if step_dir is not None:
        step_dir.mkdir(parents=True, exist_ok=True)
        shape(f'future_pack("{model}");')  # render() writes the current mesh to mesh.stl
        export_step(work / "mesh.stl", pack, step_dir / f"{model}-future-pack.step")
    volume_cc = pack.volume()/1000
    return [model, round(volume_cc, 3), round(protection.volume()/1000, 3),
            target, round(1000*target/volume_cc, 1), round(lo, 3), direction*extent]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", choices=CONFIG)
    parser.add_argument("--step-dir", type=Path, help="export finished-pack maximum envelopes")
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        rows = [check(model, Path(tmp), args.step_dir) for model in ([args.model] if args.model else CONFIG)]
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(["model", "max_new_finished_volume_cm3", "protection_within_volume_cm3",
                         "target_Wh", "required_finished_Wh_per_L", "screened_upper_gap_mm",
                         "checked_exit_Z_mm"])
        writer.writerows(rows)
    print(*rows, sep="\n")
