"""Check the actual KiCad connectivity against Bel Rev K and RTL8211F Table 1."""
import csv
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET

HERE = Path(__file__).resolve().parents[2] / "Box/pcb/dual-lan"
STEM = HERE / "Box-LAN-interface"

# Each conductor lists its Bel solder pin, PHY pin and cable contact.
MDI = {
    "TRD1+": (11, 1, 1), "TRD1-": (10, 2, 2),
    "TRD2+": (4, 4, 3), "TRD2-": (5, 5, 6),
    "TRD3+": (3, 6, 4), "TRD3-": (2, 7, 5),
    "TRD4+": (8, 9, 7), "TRD4-": (9, 10, 8),
}
OTHER = {"TRCT1": 12, "TRCT2": 6, "TRCT3": 1, "TRCT4": 7,
         "YELLOW_K": 13, "YELLOW_A": 14, "ORANGE_K": 15, "BI_COLOR_A": 16, "GREEN_K": 17}


def verify(work):
    sch = str(STEM.with_suffix(".kicad_sch"))
    subprocess.run(["kicad-cli","sch","erc","--exit-code-violations","-o",str(work/"erc.rpt"),sch],check=True)
    subprocess.run(["kicad-cli","sch","export","netlist","--format","kicadxml","-o",str(work/"nets.xml"),sch],check=True)
    nets = {n.get("name").removeprefix("/"): {(e.get("ref"), e.get("pin")) for e in n}
            for n in ET.parse(work/"nets.xml").findall(".//nets/net")}
    expected = {"CHASSIS": {("J1","SH"), ("J2","SH")}, "SIGNAL_GND": set()}
    with (HERE/"interface-proposal.csv").open() as handle:
        rows = list(csv.reader(handle))[1:]
    assert len(rows) == 40
    assert {r[0] for r in rows} == {f"{row}{i:02}" for row in "AB" for i in range(1,21)}
    for contact, port, pad, signal, _, mate, phy, cable in rows:
        assert contact[0] == {"J1":"A","J2":"B"}[port]
        assert mate == ("B" if contact[0]=="A" else "A") + contact[1:]
        if signal == "SIGNAL_GND":
            assert not pad and not phy and not cable
            expected[signal].add(("J3", contact))
        else:
            if signal in MDI:
                assert (int(pad), int(phy), int(cable)) == MDI[signal]
            else:
                assert int(pad) == OTHER[signal] and not phy and not cable
            expected[port+"_"+signal] = {(port,pad), ("J3",contact)}
    assert len(expected) == 36 and len(expected["SIGNAL_GND"]) == 6
    assert nets == expected, "Schematic and checked pin matrix differ"
    subprocess.run(["kicad-cli","pcb","drc","--schematic-parity","--format","json","-o",
                    str(work/"pcb.json"),str(STEM.with_suffix(".kicad_pcb"))],check=True)
    report = json.loads((work/"pcb.json").read_text())
    assert not report["schematic_parity"] and not report["violations"], report
    print(f"36 nets match; 40 plug contacts; 8 MDI pairs. Copper connections still open: {len(report['unconnected_items'])}.")


if __name__ == "__main__":
    with TemporaryDirectory() as temp:
        verify(Path(temp))
