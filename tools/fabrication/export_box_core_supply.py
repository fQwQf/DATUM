"""Extract the Box boost stage from its carrier for an independently loadable six-layer coupon."""

import argparse
import csv
import json
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZIP_DEFLATED, ZipFile

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "Box/pcb/q38/Box-Q38-carrier"
# KiCad coordinates, shared across plots, pick/place and the original carrier.
X0, X1, Y0, Y1 = 8.5, 45.0, 44.5, 61.5
LAYERS = (
    "F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,Edge.Cuts"
)


def run(*args):
    subprocess.run(
        ["kicad-cli", *map(str, args)], check=True, stdout=subprocess.DEVNULL
    )


def inside(pos):
    return X0 < k.ToMM(pos.x) < X1 and Y0 < k.ToMM(pos.y) < Y1


def extract(board, components):
    for item in list(board.GetFootprints()):
        if item.GetReference() not in components:
            board.Delete(item)
    footprints = {f.GetReference(): f for f in board.GetFootprints()}
    assert set(components) == set(footprints)
    assert all(inside(f.GetPosition()) for f in footprints.values())
    for track in list(board.GetTracks()):
        if (
            not inside(track.GetStart())
            or not inside(track.GetEnd())
            or track.GetNetname() == "/SOM_5V"
        ):
            board.Delete(track)
    for zone in list(board.Zones()):
        if not all(inside(p) for p in zone.Outline().Outline(0).CPoints()):
            board.Delete(zone)
    assert board.GetAreaCount() == 1
    assert (
        board.GetArea(0).GetLayer() == k.In1_Cu
        and board.GetArea(0).GetNetname() == "/GND"
    )
    for item in list(board.GetDrawings()):
        if item.GetLayer() != k.F_SilkS or not inside(item.GetPosition()):
            board.Delete(item)
    for a, b in [
        ((X0, Y0), (X1, Y0)),
        ((X1, Y0), (X1, Y1)),
        ((X1, Y1), (X0, Y1)),
        ((X0, Y1), (X0, Y0)),
    ]:
        edge = k.PCB_SHAPE(board)
        edge.SetShape(k.SHAPE_T_SEGMENT)
        edge.SetStart(k.VECTOR2I(*map(k.FromMM, a)))
        edge.SetEnd(k.VECTOR2I(*map(k.FromMM, b)))
        edge.SetWidth(k.FromMM(0.05))
        edge.SetLayer(k.Edge_Cuts)
        board.Add(edge)
    return footprints


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output) as scratch:
        work = Path(scratch)
        sch = PROJECT.with_suffix(".kicad_sch")
        original = PROJECT.with_suffix(".kicad_pcb")
        run(
            "sch",
            "export",
            "netlist",
            "--format",
            "kicadxml",
            "-o",
            work / "nets.xml",
            sch,
        )
        tree = ET.parse(work / "nets.xml")
        components = {
            c.get("ref"): c
            for c in tree.findall(".//components/comp")
            if c.find("sheetpath").get("names") == "/Core supply/"
        }
        assert len(components) == 15, sorted(components)
        board = k.LoadBoard(str(original))
        footprints = extract(board, components)
        expected = {
            (n.get("ref"), n.get("pin")): net.get("name")
            for net in tree.findall(".//nets/net")
            for n in net.findall("node")
            if n.get("ref") in components
        }
        actual = {
            (ref, p.GetNumber()): p.GetNetname()
            for ref, f in footprints.items()
            for p in f.Pads()
            if p.GetNumber()
        }
        assert expected == actual
        assert (
            board.GetCopperLayerCount() == 6
            and board.GetDesignSettings().GetBoardThickness() == k.FromMM(1.2)
        )
        coupon = work / "Box-core-supply.kicad_pcb"
        k.SaveBoard(str(coupon), board)
        board = k.LoadBoard(str(coupon))
        filler = k.ZONE_FILLER(board)
        filler.Fill(board.Zones())
        k.SaveBoard(str(coupon), board)
        run(
            "pcb",
            "drc",
            "--format",
            "json",
            "--exit-code-violations",
            "-o",
            work / "drc.json",
            coupon,
        )
        drc = json.loads((work / "drc.json").read_text())
        assert not drc["violations"] and not drc["unconnected_items"]
        run(
            "pcb",
            "export",
            "pos",
            "--exclude-dnp",
            "--smd-only",
            "--format",
            "csv",
            "--units",
            "mm",
            "-o",
            work / "placement.csv",
            coupon,
        )
        run("sch", "export", "pdf", "--pages", "2", "-o", work / "schematic.pdf", sch)
        fitted = set()
        with (work / "bom.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(["Ref", "MPN", "Value", "Footprint", "Populate"])
            for ref, c in sorted(components.items()):
                if ref.startswith("TP"):
                    continue
                mpn = c.findtext("fields/field[@name='MPN']")
                assert mpn, ref
                populate = not board.FindFootprintByReference(ref).IsDNP()
                writer.writerow(
                    [
                        ref,
                        mpn,
                        c.findtext("value"),
                        c.findtext("footprint"),
                        "YES" if populate else "DNP",
                    ]
                )
                if populate:
                    fitted.add(ref)
        with (work / "placement.csv").open() as stream:
            assert {row["Ref"] for row in csv.DictReader(stream)} == fitted
        gerber = work / "gerber"
        # Keep all DNP copper pads for rework; the pilot stencil gets no paste there.
        for f in board.GetFootprints():
            if f.IsDNP():
                for p in f.Pads():
                    layers = p.GetLayerSet()
                    layers.RemoveLayer(k.F_Paste)
                    p.SetLayerSet(layers)
        plot = work / "plot" / coupon.name
        plot.parent.mkdir()
        k.SaveBoard(str(plot), board)
        run("pcb", "export", "gerbers", "-l", LAYERS, "-o", gerber, plot)
        run(
            "pcb",
            "export",
            "drill",
            "--excellon-separate-th",
            "--excellon-units",
            "mm",
            "-o",
            gerber,
            coupon,
        )
        paste = next(gerber.glob("*-F_Paste.gtp")).read_text()
        assert "TO.C,U2" in paste and not any(
            "TO.C," + ref in paste for ref in ("C6", "R7")
        )
        assert any(gerber.glob("*-PTH.drl"))
        archive = work / "Box-core-5V-EVT.zip"
        with ZipFile(archive, "w", ZIP_DEFLATED) as z:
            for f in sorted(gerber.iterdir()):
                z.write(f, "gerber/" + f.name)
            for f in ("schematic.pdf", "placement.csv", "bom.csv", "drc.json"):
                z.write(work / f, f)
            notes = ROOT / "docs/engineering/box-core-supply.md"

            def archive_link(match):
                href = match.group(1)
                if href.startswith("https://") or href == "box-core-supply.png":
                    return match.group(0)
                source = (notes.parent / href).resolve()
                assert source.is_file(), href
                return (
                    "](https://github.com/fQwQf/DATUM/blob/main/"
                    + source.relative_to(ROOT).as_posix()
                    + ")"
                )

            z.writestr(
                "assembly.md", re.sub(r"\]\(([^)]+)\)", archive_link, notes.read_text())
            )
            z.write(
                ROOT / "docs/engineering/box-core-supply.png", "box-core-supply.png"
            )
        with ZipFile(archive) as z:
            assert z.testzip() is None
        archive = archive.replace(output / archive.name)
        print(f"{archive}: {len(fitted)} populated components, R7/C6 DNP")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    build(parser.parse_args().output)
