"""Verify both ends of the detachable Box input against their native KiCad projects."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
REAR = ROOT / "Box/pcb/rear-power/Box-rear-power"
HOST = ROOT / "Box/pcb/q38/Box-Q38-carrier"
PINOUT = ("USB_VBUS_RAW", "USB_VBUS_RAW", "USB_CC1", "USB_CC2", "GND", "GND")


def export(source, command, output):
    subprocess.run(["kicad-cli", *command, "-o", str(output), str(source)], check=True,
                   stdout=subprocess.DEVNULL)


def contacts(project, temp):
    data = temp / (project.name + ".xml")
    export(project.with_suffix(".kicad_sch"), ["sch", "export", "netlist", "--format", "kicadxml"], data)
    return {(n.get("ref"), n.get("pin")): net.get("name").lstrip("/")
            for net in ET.parse(data).findall(".//nets/net") for n in net.findall("node")}


def main(temp):
    rear = contacts(REAR, temp)
    host = contacts(HOST, temp)
    assert set(rear.values()) - set(PINOUT) == {
        rear["J1", n] for n in ("A6", "A7", "A8", "B6", "B7", "B8")
    }
    for n in ("A6", "A7", "A8", "B6", "B7", "B8"):
        assert rear["J1", n].startswith("unconnected-")
    for i, expected in enumerate(PINOUT, 1):
        assert rear[f"W{i}", "1"] == host["J1", str(i)] == expected
    for pin in ("A4", "A9", "B4", "B9"):
        assert rear["J1", pin] == host["TP11", "1"] == "USB_VBUS_RAW"
    for pin in ("A1", "A12", "B1", "B12", "S1"):
        assert rear["J1", pin] == "GND"
    for pin, resistor, net in (("A5", "R3", "USB_CC1"), ("B5", "R4", "USB_CC2")):
        assert rear["J1", pin] == host[resistor, "1"] == net
        assert host[resistor, "2"] == "GND"
    assert host["TP1", "1"] == "SOM_5V"
    sch, pcb = REAR.with_suffix(".kicad_sch"), REAR.with_suffix(".kicad_pcb")
    export(sch, ["sch", "erc", "--format", "json"], temp/"erc.json")
    assert not any(s["violations"] for s in json.loads((temp/"erc.json").read_text())["sheets"])
    export(pcb, ["pcb", "drc", "--schematic-parity", "--format", "json"], temp/"drc.json")
    drc = json.loads((temp/"drc.json").read_text())
    assert all(not drc[k] for k in ("violations", "unconnected_items", "schematic_parity"))
    board = pcbnew.LoadBoard(str(pcb))
    assert board.GetCopperLayerCount() == 2
    assert board.GetDesignSettings().GetBoardThickness() == pcbnew.FromMM(1.6)
    usb_a = board.FindFootprintByReference("J2")
    assert usb_a.IsDNP() and all(not p.GetNetCode() for p in usb_a.Pads())
    locations = {"J1": (103.1, 78.325), "J2": (87.6, 73.67),
                 "H1": (80.8, 61.0), "H2": (106, 61.8), "H3": (110, 70.5),
                 "H4": (96.1, 65.8), "H5": (108.9, 65.8)}
    locations.update({f"W{i}": (109.7 - 2.1*i, 68) for i in range(1, 7)})
    for ref, (x, y) in locations.items():
        p = board.FindFootprintByReference(ref).GetPosition()
        assert abs(pcbnew.ToMM(p.x) + 4 - x) < .001 and abs(78 - pcbnew.ToMM(p.y) - y) < .001, ref
    print("Both VBUS feeds, both returns and independent CC1/CC2 map end-to-end.")
    print("Rear PCB: ERC, DRC, schematic parity and unrouted counts all zero.")


if __name__ == "__main__":
    with TemporaryDirectory() as directory:
        main(Path(directory))
