"""Verify the optional A14 bench feed against KiCad schematic and plotted copper."""
import argparse
from pathlib import Path
from xml.etree import ElementTree

from check_a14_power_key import PROJECT, SUPPLY, flashes, run

FORCE = "/Memory power/BENCH_4V_FORCE"
GROUND = "/GND"
# Front Gerber positions in millionths of a mm. Probe diameters are in mm.
PROBES = {
    "TP27": ((85000000, 45705000), FORCE, 4.0),
    "TP28": ((90600000, 45705000), GROUND, 4.0),
    "TP29": ((90575000, 53030000), SUPPLY, 1.0),
    "TP30": ((90575000, 55570000), GROUND, 1.0),
}


def main(output):
    output.mkdir(parents=True, exist_ok=True)
    xml = output / "netlist.xml"
    run("sch", "export", "netlist", "--format", "kicadxml", "-o", xml,
        PROJECT.with_suffix(".kicad_sch"))
    root = ElementTree.parse(xml)
    nets = {net.get("name"): {(p.get("ref"), p.get("pin")) for p in net.findall("node")}
            for net in root.findall("nets/net")}
    if nets.get(FORCE) != {("TP27", "1"), ("R206", "1")}:
        raise ValueError("Force pad must be isolated by the optional shunt")
    for ref, (_, net, _) in PROBES.items():
        if (ref, "1") not in nets[net]:
            raise ValueError(f"Wrong rail for {ref}")
    rail = {("U20", pin) for pin in ("21", "33", "34", "44", "52", "53")}
    if not rail.union({("R206", "2")}) <= nets[SUPPLY]:
        raise ValueError("Missing shunt-to-PMIC input connection")
    shunt = root.find("components/comp[@ref='R206']")
    if (shunt is None or shunt.find("property[@name='dnp']") is None
            or shunt.findtext("fields/field[@name='MPN']") != "WSL25125L000FEA18"):
        raise ValueError("Unexpected shunt population or MPN")

    board = PROJECT.with_suffix(".kicad_pcb")
    run("pcb", "export", "gerbers", "-o", output, "-l", "F.Cu,F.Mask,F.Paste", board)
    refs = set(PROBES) | {"R206"}
    copper, mask, paste = [flashes(output / (PROJECT.name + suffix), refs)
                           for suffix in ("-F_Cu.gtl", "-F_Mask.gts", "-F_Paste.gtp")]
    for ref, (xy, net, diameter) in PROBES.items():
        key = (ref, xy)
        opening = mask.get(key)
        if (copper.get(key) != ("1", net, diameter) or not opening or opening[2] is None
                or opening[2] < diameter or key in paste):
            raise ValueError(f"Wrong probe pad, mask opening or paste at {ref}")
    for pin, y, net in [("1", 49605000, FORCE), ("2", 54895000, SUPPLY)]:
        key = ("R206", (85000000, y))
        if copper.get(key, ())[:2] != (pin, net) or key not in mask or key not in paste:
            raise ValueError(f"Check copper, mask, paste and net at R206.{pin}")
    print("Verified optional R206 and four probe contacts in netlist and front Gerbers.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    main(parser.parse_args().output.resolve())
