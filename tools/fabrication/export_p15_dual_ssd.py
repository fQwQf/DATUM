"""Extract the routed P15 SSD power domain from the host and verify four-layer pilot CAM."""

import argparse
import csv
import json
import math
import re
from pathlib import Path
from shutil import copy2
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k

from export_fit_boards import ROOT, drill_hits
from export_p15_ssd_power import GROUND, POWER, flashes, run_kicad

HOST = ROOT / "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"
UNIT = HOST.parent / "ssd-power/P15-2280-power.kicad_pcb"
INPUT = "SSD_3V3_IN"
LAYERS = "F.Cu,In1.Cu,In2.Cu,B.Cu,F.Paste,B.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts"
OUTLINE = [(55,24),(219,24),(219,114),(191,114),(191,58),(83,58),(83,114),(55,114)]
SOURCE_NETS = {"GND": "GND", "VIN_3V3": INPUT, "SSD_3V3": "SSD{}_3V3",
               "CT": "SSD{}_CT", "EN": "SSD{}_EN"}


def point(x,y):
    return k.VECTOR2I(round(x*1e6),round(y*1e6))


def nets(board, ref):
    return {p.GetNumber(): p.GetNetname() for p in board.FindFootprintByReference(ref).Pads() if p.GetNumber()}


def extract(host, unit):
    board = k.BOARD()
    board.SetCopperLayerCount(4)
    board.GetDesignSettings().SetBoardThickness(host.GetDesignSettings().GetBoardThickness())
    net_items = {}
    for bay in (1,2):
        for target in SOURCE_NETS.values():
            name = target.format(bay)
            if name not in net_items:
                item = k.NETINFO_ITEM(board,name)
                board.Add(item)
                net_items[name] = item

    def footprint(ref):
        original = host.FindFootprintByReference(ref)
        fp = original.Duplicate()
        fp.SetParent(board)
        board.Add(fp)
        for pad in fp.Pads():
            name = original.FindPadByNumber(pad.GetNumber()).GetNetname() if pad.GetNumber() else ""
            if name in net_items:
                pad.SetNet(net_items[name])
            else:
                pad.SetNetCode(0)
        return fp

    sources = {"TP301": INPUT, "TP302": "GND"}
    for ref, name in sources.items():
        fp = footprint(ref)
        assert fp.FindPadByNumber("1").GetNetname() == name
    for bay in (1,2):
        connector = f"J_NVME{bay}"
        for ref in [connector, f"H_SSD{bay}"]:
            footprint(ref)
        for part in ("U1","C1","C2","C3","R1","TP1","TP2","TP3","TP4","TP5"):
            ref = f"{part[:-1]}{bay}0{part[-1]}"
            footprint(ref)
            expected = {pin: SOURCE_NETS[n].format(bay) for pin,n in nets(unit,part).items()}
            assert nets(board,ref) == expected, ref
        contacts = [p for p in board.FindFootprintByReference(connector).Pads() if p.GetNumber()]
        assert len(contacts) == 69
        assert {p.GetNumber() for p in contacts if p.GetNetname() == f"SSD{bay}_3V3"} == POWER
        assert {p.GetNumber() for p in contacts if p.GetNetname() == "GND"} == GROUND
        assert sum(not p.GetNetname() for p in contacts) == 44

    # Only the two local power stages and the bus belong on this pilot. Bound the
    # GND selection to those bays so later host work cannot import unrelated returns.
    for item in host.GetTracks():
        name = item.GetNetname()
        if name not in net_items:
            continue
        if name == "GND":
            p = item.GetStart()
            if not (55 <= k.ToMM(p.x) <= 219 and 24 <= k.ToMM(p.y) <= 52):
                continue
        t = item.Duplicate()
        t.SetParent(board)
        t.SetNet(net_items[name])
        board.Add(t)
    selected = {"SSD pair return", "SSD source return", "SSD pair feed", "SSD source feed"}
    selected.update(f"SSD{bay} {part}" for bay in (1, 2)
                    for part in ("switch input", "switch output", "socket feed"))
    selected.update(f"SSD{bay}_GND_{layer}" for bay in (1,2) for layer in ("F.Cu","B.Cu"))
    for area in host.Zones():
        if area.GetZoneName() not in selected:
            continue
        z = area.Duplicate()
        z.SetParent(board)
        z.SetNet(net_items[area.GetNetname()])
        if area.GetLayer() == k.In8_Cu:
            z.SetLayer(k.In2_Cu)
        board.Add(z)
    assert {z.GetZoneName() for z in board.Zones()} == selected
    for start,end in zip(OUTLINE, OUTLINE[1:]+OUTLINE[:1]):
        edge = k.PCB_SHAPE(board)
        edge.SetShape(k.SHAPE_T_SEGMENT)
        edge.SetLayer(k.Edge_Cuts)
        edge.SetStart(point(*start))
        edge.SetEnd(point(*end))
        edge.SetWidth(k.FromMM(.1))
        board.Add(edge)
    for text,x,y in [("SSD 1",69,72),("SSD 2",205,72),("P15   /   3V3 POWER",139,29)]:
        label = k.PCB_TEXT(board)
        label.SetText(text)
        label.SetTextSize(point(1.1,1.1))
        label.SetTextThickness(k.FromMM(.18))
        label.SetPosition(point(x,y))
        label.SetLayer(k.F_SilkS)
        board.Add(label)
    for item in host.GetDrawings():
        if isinstance(item,k.PCB_TEXT) and item.GetText() in ("SSD VIN 3V3","GND","SSD1 EN","SSD2 EN"):
            board.Add(item.Duplicate())
    return board


def verify_inner_plane(gerber, net, area):
    # The RFQ has one positive copper region per inner layer. Compare its
    # outer bounds with the real filled zone, including edge clearance.
    regions = re.findall(r"%TO\.N,([^*]+)\*%\s*G36\*(.*?)G37\*", gerber, re.S)
    assert len(regions) == 1 and regions[0][0] == net
    vertices = [(int(x), -int(y)) for x, y in re.findall(
        r"^X(-?\d+)Y(-?\d+)D0[12]\*", regions[0][1], re.M)]
    assert vertices
    xs, ys = zip(*vertices)
    bounds = area.GetFilledPolysList(area.GetLayer()).BBox()
    expected = (bounds.GetLeft(), bounds.GetTop(), bounds.GetRight(), bounds.GetBottom())
    assert all(abs(a-b) < 10000 for a,b in zip((min(xs),min(ys),max(xs),max(ys)),expected))


def drill_to_lands(board):
    # Bounding boxes enclose the SMD lands and separate paste apertures.
    # Using the full boxes is conservative for chamfered and round lands.
    lands = [p.GetBoundingBox() for fp in board.GetFootprints() for p in fp.Pads()
             if p.GetAttribute() != k.PAD_ATTRIB_NPTH and
             (p.IsOnLayer(k.F_Paste) or p.IsOnLayer(k.B_Paste))]
    gaps = []
    for via in board.GetTracks():
        if not isinstance(via, k.PCB_VIA):
            continue
        x, y = via.GetPosition()
        for land in lands:
            dx = max(land.GetLeft()-x, x-land.GetRight(), 0)
            dy = max(land.GetTop()-y, y-land.GetBottom(), 0)
            gaps.append((math.hypot(dx,dy) - via.GetDrillValue()/2)/1e6)
    return min(gaps)


def export(output):
    output.mkdir(parents=True,exist_ok=True)
    host = k.LoadBoard(str(HOST))
    unit = k.LoadBoard(str(UNIT))
    with TemporaryDirectory() as tmp:
        work = Path(tmp)
        path = work/"P15-dual-2280-power.kicad_pcb"
        (work/"fp-lib-table").write_text((HOST.parent/"fp-lib-table").read_text().replace("${KIPRJMOD}",str(HOST.parent)))
        path.with_suffix(".kicad_pro").write_text("{}")
        design = extract(host,unit)
        k.SaveBoard(str(path),design)
        board = k.LoadBoard(str(path))
        fill = k.ZONE_FILLER(board)
        fill.Fill(board.Zones())
        k.SaveBoard(str(path),board)
        run_kicad("pcb","drc","--exit-code-violations","-o",output/"pilot-DRC.rpt",path)
        fab = work/"CAM"
        run_kicad("pcb","export","gerbers","--layers",LAYERS,"-o",fab,path)
        run_kicad("pcb","export","drill","--excellon-separate-th","--excellon-units","mm","-o",fab,path)
        placement = output/"placement-mm.csv"
        run_kicad("pcb","export","pos","--smd-only","--units","mm","--format","csv","-o",placement,path)
        with placement.open() as f:
            placed = {r["Ref"]: r["Side"] for r in csv.DictReader(f)}
        with UNIT.with_name("sourcing.csv").open() as src, (output/"sourcing.csv").open("w",newline="") as target:
            reader = csv.DictReader(src)
            writer = csv.DictWriter(target,fieldnames=["每块用量",*reader.fieldnames])
            writer.writeheader()
            for row in reader:
                base = row["位号"]
                refs = [f"J_NVME{bay}" if base == "J1" else f"{base[0]}{bay}0{base[1]}" for bay in (1,2)]
                for ref in refs:
                    assert placed.pop(ref) == ("top" if base == "J1" else "bottom")
                writer.writerow({**row,"位号":" ".join(refs),"每块用量":2})
        assert not placed
        def data(ext):
            file, = fab.glob("*."+ext)
            return file.read_text()
        specs = json.loads(data("gbrjob"))["GeneralSpecs"]
        assert specs["LayerNumber"] == 4 and abs(specs["BoardThickness"]-1.2) < .001
        for extension,name,net in [("g1","SSD pair return","GND"),("g2","SSD pair feed",INPUT)]:
            area, = [z for z in board.Zones() if z.GetZoneName() == name]
            verify_inner_plane(data(extension),net,area)
        min_gap = drill_to_lands(board)
        assert min_gap >= .45, f"Via drill to assembly land: {min_gap:.3f} mm"
        for layer,extension,count in [(k.F_Paste,"gtp",138),(k.B_Paste,"gbp",36)]:
            pads = {(p.GetPosition().x,p.GetPosition().y) for fp in board.GetFootprints()
                    for p in fp.Pads() if p.IsOnLayer(layer) and p.GetAttribute()!=k.PAD_ATTRIB_NPTH}
            assert len(pads) == count and flashes(data(extension)) == pads
        holes = set(drill_hits((fab/(path.stem+"-NPTH.drl")).read_text()))
        assert holes == {(x+dx,y,d) for dx in (0,136) for x,y,d in [(59,31.25,1.1),(79,31.25,1.6),(69,109.5,2.2)]}
        vias = {(k.ToMM(v.GetPosition().x),k.ToMM(v.GetPosition().y),k.ToMM(v.GetDrillValue()))
                for v in board.GetTracks() if isinstance(v,k.PCB_VIA)}
        assert set(drill_hits((fab/(path.stem+"-PTH.drl")).read_text())) == vias
        with ZipFile(output/"P15-dual-2280-Gerber.zip","w",ZIP_DEFLATED) as z:
            for item in sorted(fab.iterdir()):
                z.write(item,item.name)
        copy2(path,output/path.name)
        print(f"4 layers / 1.2 mm; 138 front and 36 back paste flashes, {len(vias)} plated vias, 6 peg/clip holes, 12 placements. Minimum via drill to land {min_gap:.3f} mm.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    export(parser.parse_args().output)
