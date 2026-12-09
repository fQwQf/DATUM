"""Verify the A14 PMIC key circuit in a fresh netlist and bottom-layer CAM export."""
import argparse
import re
import subprocess
from pathlib import Path
from xml.etree import ElementTree

PROJECT = Path(__file__).resolve().parents[2] / "A14/pcb/DATUM-A14-RK3588"
KEY = "/Memory power/PWRON_L"
MODE = "/Memory power/VDC_KEY_MODE"


def run(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True)


def flashes(path):
    # KiCad X2, precision 6. Keep component, pad and net attributes until %TD.
    result = {}
    component = pin = net = tool = None
    apertures = {}
    for line in path.read_text().splitlines():
        if match := re.fullmatch(r"%ADD(\d+)C,([.\d]+)\*%", line):
            apertures[match[1]] = float(match[2])
        elif match := re.fullmatch(r"D(\d+)\*", line):
            tool = match[1]
        elif line.startswith("%TO.P,"):
            component, pin, *_ = line[6:-2].split(",")
        elif line.startswith("%TO.C,"):
            component = line[6:-2]
        elif line.startswith("%TO.N,"):
            net = line[6:-2]
        elif line == "%TD*%":
            component = pin = net = None
        elif match := re.fullmatch(r"X(-?\d+)Y(-?\d+)D03\*", line):
            if component in {"TP25", "TP26"}:
                result[component] = (int(match[1]), -int(match[2]), pin, net,
                                     apertures.get(tool))
    return result


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    xml = output / "netlist.xml"
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", xml,
        PROJECT.with_suffix(".kicad_sch"))
    expected = {KEY: {("U20", "4"), ("C216", "1"), ("TP25", "1")},
                MODE: {("U20", "32"), ("R205", "1")}}
    root = ElementTree.parse(xml)
    nets = {n.get("name"): {(p.get("ref"), p.get("pin")) for p in n.findall("node")}
            for n in root.findall("nets/net")}
    for name, pins in expected.items():
        if nets.get(name) != pins:
            raise ValueError(f"{name}: expected {pins}, got {nets.get(name)}")
    if not {("U20", "69"), ("R205", "2"), ("C216", "2"), ("TP26", "1")} <= nets["/GND"]:
        raise ValueError("Missing ground connection")
    for ref, mpn in [("R205", "RC0402JR-070RL"), ("C216", "C0402C102J5GACTU")]:
        if root.findtext(f"components/comp[@ref='{ref}']/fields/field[@name='MPN']") != mpn:
            raise ValueError("Check population and purchasing data for " + ref)
    run("pcb", "export", "gerbers", "-o", output, "-l", "B.Cu,B.Mask,B.Paste",
        PROJECT.with_suffix(".kicad_pcb"))
    copper, mask, paste = [flashes(output / (PROJECT.name + suffix))
                           for suffix in ["-B_Cu.gbl", "-B_Mask.gbs", "-B_Paste.gbp"]]
    for ref, x, net in [("TP25", 87850000, KEY), ("TP26", 85310000, "/GND")]:
        xy = (x, 62240000)
        if copper.get(ref) != (*xy, "1", net, 1.0):
            raise ValueError("Unexpected probe copper at " + ref)
        pad = mask.get(ref)
        if not pad or pad[:2] != xy or pad[4] is None or pad[4] < 1.0 or ref in paste:
            raise ValueError("Check mask opening and paste exclusion at " + ref)
    print("PMIC key nets and sourcing fields verified; both 1 mm contacts exposed, no paste.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    main(parser.parse_args().output.resolve())
