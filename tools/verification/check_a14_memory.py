"""Check RK3588 memory pin mapping, native DRC, and the routes added since v33."""
import argparse
import csv
import json
import math
import re
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
from xml.etree import ElementTree

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "A14/pcb/DATUM-A14-RK3588"
BASELINE = ROOT / "A14/verification/A14-33-memory-connections.csv"


def write_csv(path, header, rows):
    with path.open("w", newline="") as output:
        writer = csv.writer(output, lineterminator="\n")
        writer.writerow(header)
        writer.writerows(rows)


def read_drc(board_path, output):
    subprocess.run(["kicad-cli", "pcb", "drc", "--schematic-parity", "--format",
                    "json", "-o", str(output), str(board_path)], check=True)
    report = json.loads(output.read_text())
    if report["violations"] or report["schematic_parity"]:
        raise ValueError("DRC or schematic parity issue; inspect " + str(output))
    opens = []
    for issue in report["unconnected_items"]:
        names = {re.search(r"\[([^\]]+)\]", item["description"])[1]
                 for item in issue["items"]}
        if len(names) != 1:
            raise ValueError(issue)
        opens.append(names.pop())
    if len(set(opens)) != len(opens):
        raise ValueError("Multiple open connections on the same net")
    return set(opens)


def stack_depths(path):
    stack = path.read_text().split("(stackup", 1)[1].split("(copper_finish", 1)[0]
    depths = {}
    height = 0
    for name, thickness in re.findall(
        r'\(layer "([^"]+)"\s+\(type "[^"]+"\)\s+\(thickness ([\d.]+)\)', stack
    ):
        thickness = float(thickness)
        if name.endswith(".Cu"):
            depths[name] = height + thickness / 2
        height += thickness
    return depths


def point(vector):
    return vector.x, vector.y


def measure(board, net, endpoints, depths, ground_vias):
    # Each new route is a single chain of segments with exactly two contacts per via.
    tracks = [item for item in board.GetTracks() if item.GetNetname() == net]
    vias = [item for item in tracks if isinstance(item, pcbnew.PCB_VIA)]
    links = defaultdict(set)
    planar = vertical = flight = max_return = 0
    for track in tracks:
        if isinstance(track, pcbnew.PCB_VIA):
            continue
        layer = board.GetLayerName(track.GetLayer())
        a, b = [(point(endpoint), layer) for endpoint in (track.GetStart(), track.GetEnd())]
        links[a].add(b)
        links[b].add(a)
        length = pcbnew.ToMM(track.GetLength())
        planar += length
        flight += length * (5.89109 if layer == "B.Cu" else 6.50236)
    for via in vias:
        xy = point(via.GetPosition())
        a, b = [key for key in links if key[0] == xy and via.IsOnLayer(board.GetLayerID(key[1]))]
        links[a].add(b)
        links[b].add(a)
        vertical += abs(depths[a[1]] - depths[b[1]])
        nearest = min(math.dist(xy, point(g.GetPosition())) / 1e6 for g in ground_vias
                      if all(g.IsOnLayer(board.GetLayerID(key[1])) for key in (a, b)))
        max_return = max(max_return, nearest)
    if any(len(neighbors) != (1 if node in endpoints else 2) for node, neighbors in links.items()):
        raise ValueError("Branch or broken chain on " + net)
    visited = set()
    current = endpoints[0]
    while current not in visited:
        visited.add(current)
        remaining = links[current] - visited
        if not remaining:
            break
        current = remaining.pop()
    if current != endpoints[1] or visited != set(links):
        raise ValueError("Copper does not join both balls on " + net)
    return [round(planar, 4), len(vias), round(vertical, 4),
            round(flight + vertical * 6.50236, 2), round(max_return, 3)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    options = parser.parse_args()
    output = options.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    board_path = PROJECT.with_suffix(".kicad_pcb")
    board = pcbnew.LoadBoard(str(board_path))
    opens = read_drc(board_path, output / "drc.json")
    with tempfile.TemporaryDirectory() as tmp:
        xml = Path(tmp) / "netlist.xml"
        subprocess.run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml",
                        "-o", str(xml), str(PROJECT.with_suffix(".kicad_sch"))], check=True)
        nodes = {net.get("name"): {(p.get("ref"), p.get("pin")) for p in net.findall("node")}
                 for net in ElementTree.parse(xml).findall("nets/net")}
    with BASELINE.open() as source:
        baseline = list(csv.DictReader(source))
    names = {row["native_net"] for row in baseline}
    if len(names) != len(baseline) or len(names) != 148 or opens - names:
        raise ValueError("Unexpected open net or changed baseline inventory")
    accepted = ROOT / "A14/verification/memory-routing/connections.csv"
    with accepted.open() as source:
        previous = {row["net"]: row["state"] for row in csv.DictReader(source)}
    if set(previous) != names or set(previous.values()) - {"routed", "open"}:
        raise ValueError("Invalid accepted routing inventory")
    reopened = sorted(net for net in opens if previous[net] == "routed")
    if reopened:
        raise ValueError("Accepted memory routes reopened: " + ", ".join(reopened))
    ground_vias = [t for t in board.GetTracks()
                   if isinstance(t, pcbnew.PCB_VIA) and t.GetNetname() == "/GND"]
    depths = stack_depths(board_path)
    connections, paths = [], []
    for row in baseline:
        net = row["native_net"]
        balls = [("U1", row["RK3588_ball"]), (row["memory_ref"], row["memory_ball"])]
        if nodes[net] != set(balls):
            raise ValueError("Schematic pin mismatch on " + net)
        endpoints = []
        for ref, pin in balls:
            pad = board.FindFootprintByReference(ref).FindPadByNumber(pin)
            if pad.GetNetname() != net or not pad.IsOnLayer(pcbnew.B_Cu):
                raise ValueError("PCB pin mismatch on " + net)
            endpoints.append((point(pad.GetPosition()), "B.Cu"))
        status = "open" if net in opens else "routed"
        record = [net, ".".join(balls[0]), ".".join(balls[1])]
        connections.append([*record, status])
        if row["native_DRC_state"] == "routed" and status == "open":
            raise ValueError("Previously routed net reopened: " + net)
        if row["native_DRC_state"] == "open" and status == "routed":
            paths.append([*record, *measure(board, net, endpoints, depths, ground_vias)])
    write_csv(output / "connections.csv", ["net", "cpu_ball", "dram_ball", "state"], connections)
    write_csv(output / "paths.csv", ["net", "cpu_ball", "dram_ball", "planar_mm", "vias",
              "vertical_mm", "nominal_board_delay_ps", "max_nearest_ground_via_mm"], paths)
    print(f"{len(names)-len(opens)}/{len(names)} routed; {len(paths)} new since v33")


if __name__ == "__main__":
    main()
