"""Estimate simultaneous spin-up voltage from the native KiCad positive copper paths."""

import argparse
import csv
import math
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
from heapq import heappop, heappush
from pathlib import Path
from subprocess import run

import pcbnew

ROOT = Path(__file__).resolve().parents[2]
PCB = ROOT / "Cube/pcb/sata-power/Cube-SATA-5V.kicad_pcb"
START_A = 1.2


def copper_resistivity(temp_c):
    return 0.01724 * (1 + 0.00393 * (temp_c - 20))  # ohm mm²/m


def point(vector):
    return vector.x, vector.y  # native integer nanometres


def route(board, net, first, last):
    """Find a continuous front trace between pad centres, weighted by squares."""
    graph = defaultdict(list)
    for track in board.GetTracks():
        if isinstance(track, pcbnew.PCB_VIA) or track.GetLayer() != pcbnew.F_Cu or track.GetNetname() != net:
            continue
        a, b = point(track.GetStart()), point(track.GetEnd())
        width = track.GetWidth()
        squares = math.dist(a, b) / width
        edge = (min(a, b), max(a, b), width)
        graph[a].append((b, squares, edge))
        graph[b].append((a, squares, edge))

    def endpoint(ref_pin):
        ref, pin = ref_pin
        pad = board.FindFootprintByReference(ref).FindPadByNumber(pin)
        if pad.GetNetname() != net:
            raise ValueError(f"{ref}.{pin} does not carry {net}")
        return point(pad.GetPosition())

    source, target = endpoint(first), endpoint(last)
    queue = [(0.0, source)]
    distance, previous = {source: 0}, {}
    while queue:
        cost, here = heappop(queue)
        if here == target:
            path = []
            while here != source:
                here, edge = previous[here]
                path.append(edge)
            return path[::-1]
        if cost > distance[here]:
            continue
        for neighbor, squares, edge in graph[here]:
            candidate = cost + squares
            if candidate < distance.get(neighbor, math.inf):
                distance[neighbor] = candidate
                previous[neighbor] = (here, edge)
                heappush(queue, (candidate, neighbor))
    raise ValueError(f"No continuous front copper path from {first} to {last}")


def divider_volts(vref, top_factor, bottom_factor, injection_factor, extra_bottom=0):
    return vref * (1 + (75_000 * top_factor + 49.9 * injection_factor) / (10_000 * bottom_factor + extra_bottom))


def verify_converter(output):
    project = ROOT / "Cube/pcb/5v-buck"
    schematic = project / "Cube-5V-buck.kicad_sch"
    run(["kicad-cli", "sch", "erc", "--exit-code-violations", "-o", output / "buck-ERC.rpt", schematic], check=True)
    run(["kicad-cli", "sch", "export", "pdf", "-o", output / "buck-schematic.pdf", schematic], check=True)
    netlist = output / "buck-netlist.xml"
    run(["kicad-cli", "sch", "export", "netlist", "--format", "kicadxml", "-o", netlist, schematic], check=True)
    tree = ET.parse(netlist)
    pins = {
        (n.get("ref"), n.get("pin")): net.get("name")
        for net in tree.findall(".//nets/net")
        for n in net.findall("node")
    }
    # Datasheet table 4-1 and EVM figure 6-1, with the added lower feedback leg.
    connections = {
        "U1": ["EN", "FB", "AGND", "PG_MON", "SS", "SW", "BOOT", "VIN_20V", "PGND", "MODE"],
        "J1": ["VIN_20V", "PGND"],
        "J2": ["VOUT_5V08", "PGND"],
        "J3": ["EN", "AGND"],
        "R1": ["VIN_20V", "EN"],
        "R2": ["EN", "AGND"],
        "D1": ["EN", "AGND"],
        "R3": ["MODE", "AGND"],
        "R4": ["BOOT", "BST_CAP"],
        "C4": ["BST_CAP", "SW"],
        "L1": ["SW", "VOUT_5V08"],
        "R5": ["VOUT_5V08", "SENSE"],
        "R6": ["SENSE", "FB"],
        "R7": ["FB", "FB_RET"],
        "R10": ["FB_RET", "AGND"],
        "R8": ["SENSE", "FF_CAP"],
        "C10": ["FF_CAP", "FB"],
        "R9": ["VOUT_5V08", "PG_MON"],
        "TP1": ["PG_MON"],
        "C11": ["SS", "AGND"],
        "NT1": ["AGND", "PGND"],
    }
    for ref in ("C1", "C2", "C3"):
        connections[ref] = ["VIN_20V", "PGND"]
    for ref in ("C5", "C6"):
        connections[ref] = ["VOUT_5V08", "PGND"]
    expected = {(ref, str(pin)): net for ref, nets in connections.items() for pin, net in enumerate(nets, 1)}
    if pins != expected:
        raise ValueError("Converter pin map differs from the reviewed integration schematic")
    parts = {
        c.get("ref"): c.findtext('./fields/field[@name="MPN"]')
        for c in tree.findall("./components/comp")
        if c.find('./fields/field[@name="MPN"]') is not None
    }
    with (project / "sourcing.csv").open() as handle:
        ordered = {ref: row["料号"] for row in csv.DictReader(handle) for ref in row["位号"].split()}
    if parts != ordered:
        raise ValueError("Converter BOM does not match the schematic")
    feedback = {
        "R5": "RT0603DRE0749R9L",
        "R6": "RG1608P-753-B-T5",
        "R7": "RG1608P-103-B-T5",
        "R10": "RT0603DRE0749R9L",
    }
    if any(parts[ref] != mpn for ref, mpn in feedback.items()):
        raise ValueError("Update divider model for the selected feedback parts")


def write_budget(board_file, output):
    output.mkdir(parents=True, exist_ok=True)
    board = pcbnew.LoadBoard(str(board_file))
    lanes = {}
    for bay in (1, 2):
        lanes[bay] = route(board, "VIN_5V1", ("J1", "1"), (f"U{bay}", "4"))
        lanes[bay] += route(board, f"SATA5V_{bay}", (f"U{bay}", "5"), (f"J{bay}2", "1"))
    traffic = Counter(edge for edges in lanes.values() for edge in edges)
    with (
        (output / "positive-traces.csv").open("w", newline="") as fp,
        (output / "spinup-budget.csv").open("w", newline="") as fs,
    ):
        trace, summary = csv.writer(fp), csv.writer(fs)
        trace.writerow(
            ["bay", "from_x_mm", "from_y_mm", "to_x_mm", "to_y_mm", "width_mm", "length_mm", "simultaneous_A"]
        )
        summary.writerow(
            [
                "bay",
                "copper_um",
                "temp_C",
                "positive_board_mV",
                "feeder_pair_mV",
                "drive_pair_mV",
                "efuse_mV",
                "ground_contacts_budget_mV",
                "transient_budget_mV",
                "bench_source_low_V",
                "disk_low_V",
                "margin_mV",
                "bench_upper_screen_V",
                "final_candidate_low_V",
                "final_candidate_high_V",
            ]
        )
        for bay, edges in lanes.items():
            for a, b, width in edges:
                trace.writerow(
                    [
                        bay,
                        *(v / 1e6 for v in (*a, *b, width)),
                        round(math.dist(a, b) / 1e6, 4),
                        START_A * traffic[(a, b, width)],
                    ]
                )
            for thickness, temp in [(35, 20), (30, 70)]:
                # Worst opposing drift from 25 °C. R5 is only 49.9 ohms in series with R6.
                error = 0.001 + 25e-6 * abs(temp - 25)
                injection_error = 0.005 + 100e-6 * abs(temp - 25)
                source_low = divider_volts(0.591, 1 - error, 1 + error, 1 - injection_error)
                source_high = divider_volts(0.609, 1 + error, 1 - error, 1 + injection_error)
                lower_source = divider_volts(
                    0.591, 1 - error, 1 + error, 1 - injection_error, 49.9 * (1 + injection_error)
                )
                upper_source = divider_volts(
                    0.609, 1 + error, 1 - error, 1 + injection_error, 49.9 * (1 - injection_error)
                )
                rho = copper_resistivity(temp)
                board_mv = sum(
                    START_A * traffic[(a, b, w)] * rho * math.dist(a, b) / w / (thickness / 1000)
                    for a, b, w in edges
                )
                feeder_mv = (
                    2 * START_A * rho * (2 * 80) / 0.75
                )  # 80 mm each way, matches the 0.75 mm² input footprint
                drive_mv = START_A * rho * (2 * 100) / 0.5
                switch_mv, other_mv, transient_mv = START_A * 131, START_A * 20, 50
                low = source_low - (board_mv + feeder_mv + drive_mv + switch_mv + other_mv + transient_mv) / 1000
                summary.writerow(
                    [
                        bay,
                        thickness,
                        temp,
                        *[round(v, 3) for v in (board_mv, feeder_mv, drive_mv, switch_mv, other_mv, transient_mv)],
                        round(source_low, 5),
                        round(low, 5),
                        round(1000 * (low - 4.75), 2),
                        round(source_high + transient_mv / 1000, 5),
                        round(low + (lower_source - source_low) + START_A * (131 - 64) / 1000, 5),
                        round(upper_source + transient_mv / 1000, 5),
                    ]
                )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--pcb", type=Path, default=PCB)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    verify_converter(args.output)
    write_budget(args.pcb, args.output)
