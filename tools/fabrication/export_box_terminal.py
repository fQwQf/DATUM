"""Export the passive Box carrier and the separate RS-485 bench board with KiCad 9."""
import argparse
import csv
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k

from export_box_lan import ROOT, export_placement

FIELD = ROOT / "Box/pcb/field-io"
CARD = FIELD / "Box-field-terminal-fit.kicad_pcb"
SEVEN = FIELD / "Box-field-seven.kicad_pcb"
BENCH = FIELD / "rs485/Box-RS485-bench.kicad_sch"


PLOT_LAYERS = "F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts"


def run(*args):
    subprocess.run(["kicad-cli", *map(str, args)], check=True)


def check_circuit(netlist):
    expected = {
        "U1": "HOST_3V3 HOST_GND HOST_RX TX_ENABLE TX_ENABLE HOST_TX NC HOST_GND "
              "FIELD_COM FIELD_COM NC BUS_A BUS_B NC FIELD_COM ISO_3V3",
        "J1": "HOST_3V3 HOST_GND HOST_TX HOST_RX TX_ENABLE", "J2": "FIELD_COM BUS_A BUS_B",
        "J3": "FIELD_COM BUS_A BUS_B CAN_H CAN_L UART_TX UART_RX",
        "J4": "FIELD_COM CAN_H CAN_L UART_TX UART_RX",
        "JP1": "BUS_A TERM_LINK", "R1": "TX_ENABLE HOST_GND", "R2": "HOST_TX HOST_3V3",
        "R3": "TERM_LINK BUS_B", "C1": "HOST_3V3 HOST_GND", "C2": "HOST_3V3 HOST_GND",
        "C3": "ISO_3V3 FIELD_COM", "C4": "ISO_3V3 FIELD_COM",
    }
    actual = {}
    for net in ET.parse(netlist).findall(".//nets/net"):
        nodes = net.findall("node")
        name = net.get("name")
        if name.startswith("unconnected-"):
            assert len(nodes) == 1 and nodes[0].get("pintype") == "no_connect"
            name = "NC"
        for node in nodes:
            actual[node.get("ref"), int(node.get("pin"))] = name
    assert actual == {(ref, i): net for ref, pins in expected.items()
                      for i, net in enumerate(pins.split(), 1)}, actual


def check_plots(plots):
    # Gerber 4.6 mm and Excellon decimal mm; positions viewed from the component side.
    pads = {(10750000 + 2500000*i, -10400000) for i in range(6)}
    tabs = {(7500000, -14600000), (26500000, -14600000)}
    probes = {(x, -4500000) for x, _ in pads}
    for suffix, expected in [("gtp", pads | tabs), ("gtl", pads | tabs | probes)]:
        data = next(plots.glob("*." + suffix)).read_text()
        assert "%FSLAX46Y46*%" in data and "%MOMM*%" in data
        assert "R,1.200000X3.200000*" in data and "R,2.200000X5.600000*" in data
        hits = re.findall(r"^X(-?\d+)Y(-?\d+)D03\*", data, re.M)
        assert len(hits) == len(expected) and {(int(x), int(y)) for x, y in hits} == expected
    copper = next(plots.glob("*.gtl")).read_text()
    for i in range(1, 7):
        x = 10750000 + (i-1)*2500000
        for ref, pin, y in [("J1", i, -10400000), (f"TP{i}", 1, -4500000)]:
            assert f"%TO.P,{ref},{pin}*%\n%TO.N,P{i}*%\nX{x}Y{y}D03*" in copper
    holes = {}
    drills = next(plots.glob("*-NPTH.drl")).read_text()
    diameters = dict(re.findall(r"^(T\d+)C([.\d]+)$", drills, re.M))
    for line in drills.splitlines():
        if line in diameters:
            diameter = float(diameters[line])
        elif line.startswith("X"):
            x, y = line[1:].split("Y")
            holes[float(x), float(y)] = diameter
    assert holes == {(9.65, -15.75): 1.1, (24.35, -15.75): 1.1,
                     (3.5, -4.2): 2.3, (30.5, -4.2): 2.3}
    assert not re.search("^X", next(plots.glob("*-PTH.drl")).read_text(), re.M)


def check_seven_plots(plots):
    # KiCad plots are in native board coordinates, including the bottom-side SH footprint.
    front = {(9500000+i*2500000, -10400000) for i in range(7)}
    back = {(14000000+i*1000000, -6200000) for i in range(7)}
    for suffix, expected in [("gtp", front | {(6250000,-14600000),(27750000,-14600000)}),
                             ("gbp", back | {(12700000,-2325000),(21300000,-2325000)})]:
        plot = next(plots.glob("*."+suffix)).read_text()
        flashes = re.findall(r"^X(-?\d+)Y(-?\d+)D03\*", plot, re.M)
        assert len(flashes) == len(expected) and {(int(x),int(y)) for x,y in flashes} == expected
    nets = ["FIELD_COM", "RS485_A", "RS485_B", "CAN_H", "CAN_L", "UART_TX", "UART_RX"]
    for ref, extension, points in [("J1","gtl",front), ("J2","gbl",back)]:
        copper = next(plots.glob("*."+extension)).read_text()
        for pin,(net,(x,y)) in enumerate(zip(nets,sorted(points)),1):
            assert f"%TO.P,{ref},{pin}*%\n%TO.N,{net}*%\nX{x}Y{y}D03*" in copper
    for kind, expected in [
        ("NPTH",{(8.4,-15.75):1.1,(25.6,-15.75):1.1,(3.5,-4.2):2.3,(30.5,-4.2):2.3}),
        ("PTH",{(9.5+2.5*i,-12.8):.3 for i in range(7)})]:
        data = next(plots.glob(f"*-{kind}.drl")).read_text()
        sizes = dict(re.findall(r"^(T\d+)C([.\d]+)$",data,re.M))
        holes = {}
        for line in data.splitlines():
            if line in sizes:
                diameter = float(sizes[line])
            elif line.startswith("X"):
                x,y = line[1:].split("Y")
                holes[float(x),float(y)] = diameter
        assert holes == expected
    return nets


def check_harness_plots(plots):
    copper = next(plots.glob("*.gtl")).read_text()
    paste = next(plots.glob("*.gtp")).read_text()
    mask = next(plots.glob("*.gts")).read_text()
    nets = ["FIELD_COM", "BUS_A", "BUS_B", "CAN_H", "CAN_L", "UART_TX", "UART_RX"]
    for pin, net in enumerate(nets, 1):
        flash = f"X50600000Y{-10000000 + pin * 1000000}D03*"
        assert f"%TO.P,J3,{pin}*%\n%TO.N,{net}*%\n{flash}" in copper
        assert flash in paste and flash in mask
    anchors = ["X54475000Y-10300000D03*", "X54475000Y-1700000D03*"]
    assert "%TO.P,J3,MP*%\n%TO.N,N/C*%\n" + "\n".join(anchors) in copper
    assert all(flash in paste and flash in mask for flash in anchors)
    for pin, net in enumerate([nets[0], *nets[3:]], 1):
        flash = f"X{35000000 + (pin - 1) * 2540000}Y-2800000D03*"
        assert f"%TO.P,J4,{pin}*%\n%TO.N,{net}*%\n{flash}" in copper
        assert flash in mask and flash not in paste


def check_bench_board(board, netlist):
    expected = {(node.get("ref"), node.get("pin")): net.get("name")
                for net in ET.parse(netlist).findall(".//nets/net") for node in net.findall("node")}
    actual = {(fp.GetReference(), pad.GetNumber()): pad.GetNetname()
              for fp in board.GetFootprints() for pad in fp.Pads()}
    assert actual.pop(("J3", "MP")) == ""
    assert actual == expected
    assert board.GetCopperLayerCount() == 2
    rules = [z for z in board.Zones() if z.GetIsRuleArea()]
    assert len(rules) == 1
    rule = rules[0]
    layers = {k.F_Cu, k.B_Cu}
    assert set(rule.GetLayerSet().Seq()) == layers and rule.GetDoNotAllowTracks()
    assert rule.GetDoNotAllowPads() and rule.GetDoNotAllowVias() and rule.GetDoNotAllowCopperPour()
    strip = rule.Outline().BBox()
    assert (strip.GetLeft(), strip.GetRight()) == (k.FromMM(24.5), k.FromMM(31.5))
    assert (strip.GetTop(), strip.GetBottom()) == (0, k.FromMM(29))

    def check_side(name, box):
        if name.startswith("HOST_") or name == "TX_ENABLE" or name.endswith("-Pad7)"):
            assert box.GetRight() <= strip.GetLeft(), (name, box)
        else:
            assert box.GetLeft() >= strip.GetRight(), (name, box)

    for fp in board.GetFootprints():
        for pad in fp.Pads():
            check_side(pad.GetNetname(), pad.GetBoundingBox())
    for track in board.GetTracks():
        check_side(track.GetNetname(), track.GetBoundingBox())
    for zone in board.Zones():
        if zone.GetIsRuleArea():
            continue
        assert zone.IsFilled() and set(zone.GetLayerSet().Seq()) == layers
        assert zone.GetNetname() in ("HOST_GND", "FIELD_COM")
        for layer in layers:
            polygon = zone.GetFilledPolysList(layer)
            assert polygon.OutlineCount() == 1
            check_side(zone.GetNetname(), polygon.BBox())
    with BENCH.with_name("sourcing.csv").open() as handle:
        sourced = {ref for row in csv.DictReader(handle) for ref in row["位号"].split()}
    assert {ref for ref, _ in expected} | {"JP1跳帽"} == sourced


def export_bench(dest):
    board = BENCH.with_suffix(".kicad_pcb")
    run("pcb", "drc", "--schematic-parity", "--exit-code-violations", "-o", dest / "bench-drc.rpt", board)
    check_bench_board(k.LoadBoard(str(board)), dest / "bench.xml")
    shutil.copyfile(BENCH.with_name("sourcing.csv"), dest / "bench-sourcing.csv")
    run("pcb", "export", "pos", "--format", "csv", "--units", "mm", "--smd-only",
        "-o", dest / "bench-SMT.csv", board)
    run("pcb", "export", "svg", "--layers", "F.Fab,F.Silkscreen,Edge.Cuts", "--page-size-mode", "2",
        "--exclude-drawing-sheet", "-o", dest / "bench-assembly.svg", board)
    with tempfile.TemporaryDirectory() as folder:
        plots = Path(folder)
        run("pcb", "export", "gerbers", "-l", PLOT_LAYERS, "-o", plots, board)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", plots, board)
        check_harness_plots(plots)
        with ZipFile(dest / "Box-RS485-bench-Gerber.zip", "w", ZIP_DEFLATED) as archive:
            for path in sorted(plots.iterdir()):
                archive.write(path, path.name)
            assert archive.testzip() is None


def export(dest,positions=6,include_bench=True):
    dest.mkdir(parents=True, exist_ok=True)
    card = SEVEN if positions == 7 else CARD
    parity = []
    if positions == 7:
        sch = card.with_suffix(".kicad_sch")
        run("sch", "erc", "--exit-code-violations", "-o", dest / "carrier-erc.rpt", sch)
        run("sch", "export", "pdf", "-o", dest / "Box-seven-carrier.pdf", sch)
        run("pcb", "export", "pos", "--smd-only", "--units", "mm", "--format", "csv",
            "-o", dest / "carrier-SMT.csv", card)
        parity = ["--schematic-parity"]
    run("pcb", "drc", *parity, "--exit-code-violations", "-o", dest / "carrier-drc.rpt", card)
    export_placement(dest / "Box-main-placement-only.kicad_pcb", front_terminal=True, terminal_positions=positions)
    with tempfile.TemporaryDirectory() as folder:
        plots = Path(folder)
        layers = PLOT_LAYERS+",B.Paste" if positions == 7 else PLOT_LAYERS
        run("pcb", "export", "gerbers", "-l", layers, "-o", plots, card)
        run("pcb", "export", "drill", "--excellon-separate-th", "--excellon-units", "mm",
            "-o", plots, card)
        extra = set()
        if positions == 7:
            nets = check_seven_plots(plots)
            with (dest/"seven-continuity.csv").open("w", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["凤凰 J1", "JST J2", "网络", "通路实测Ω", "其余六点绝缘实测"])
                for pin,net in enumerate(nets,1):
                    writer.writerow([pin,pin,net,"",""])
            extra.add(".gbp")
        else:
            check_plots(plots)
        files = sorted(plots.iterdir())
        assert {p.suffix for p in files} == {
            ".gtl", ".gbl", ".gtp", ".gto", ".gbo", ".gts", ".gbs", ".gm1", ".drl", ".gbrjob"} | extra
        name = "Box-seven-field-Gerber.zip" if positions == 7 else "Box-passive-terminal-Gerber.zip"
        with ZipFile(dest / name, "w", ZIP_DEFLATED) as archive:
            for path in files:
                archive.write(path, path.name)
            assert archive.testzip() is None
    if include_bench:
        run("sch", "erc", "--exit-code-violations", "-o", dest / "bench-erc.rpt", BENCH)
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", dest / "bench.xml", BENCH)
        check_circuit(dest / "bench.xml")
        run("sch", "export", "pdf", "-o", dest / "Box-RS485-bench.pdf", BENCH)
        export_bench(dest)
        if positions == 7:
            contacts = ["J2.1 / J4.1", "J2.2", "J2.3", "J4.2", "J4.3", "J4.4", "J4.5"]
            with (dest / "seven-harness-continuity.csv").open("w", newline="") as handle:
                writer = csv.writer(handle)
                writer.writerow(["载板凤凰 J1", "线束近端 J2", "线束远端 J3", "网络",
                                 "台架测点", "实测 Ω", "记录"])
                for pin, (net, probe) in enumerate(zip(nets, contacts, strict=True), 1):
                    writer.writerow([pin, pin, pin, net, probe, "", ""])
    print(f"Verified {positions}-contact carrier.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--positions",type=int,choices=(6,7),default=6)
    args=parser.parse_args()
    export(args.output,args.positions)
