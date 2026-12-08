"""Create keyed, independently probed boards for an unpowered DF40 mating check."""
import argparse
import csv
import json
from pathlib import Path
from shutil import copy2, copytree
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
LIB = ROOT / "Box/pcb/dual-lan"
PLUG = "Hirose_DF40C-40DP-0.4V"
SOCKET = "Hirose_DF40HC-40DS-3.0"


def pt(x, y):
    return k.VECTOR2I(round(x * 1e6), round(y * 1e6))


def add_footprint(board, nickname, name, directory, ref, x, y):
    item = k.FootprintLoad(str(directory), name)
    if not item:
        raise ValueError(f"Missing footprint {directory}/{name}")
    item.SetFPID(k.LIB_ID(nickname, name))
    item.SetReference(ref)
    item.SetValue(name)
    item.SetPosition(pt(x, y))
    item.Reference().SetVisible(False)
    item.Value().SetVisible(False)
    board.Add(item)
    return item


def legend(board, text, x, y, back=False, rotate=False):
    item = k.PCB_TEXT(board)
    item.SetText(text)
    item.SetTextSize(pt(.85, .85))
    item.SetTextThickness(k.FromMM(.15))
    item.SetLayer(k.B_SilkS if back else k.F_SilkS)
    item.SetMirrored(back)
    if rotate:
        item.SetTextAngle(k.EDA_ANGLE(90, k.DEGREES_T))
    item.SetPosition(pt(x, y))
    board.Add(item)


def make_board(directory, name, socket, standard):
    board = k.BOARD()
    corners = [(-19, -20), (19, -20), (19, 20), (-19, 20)]
    for a, b in zip(corners, corners[1:] + corners[:1]):
        edge = k.PCB_SHAPE(board)
        edge.SetShape(k.SHAPE_T_SEGMENT)
        edge.SetStart(pt(*a))
        edge.SetEnd(pt(*b))
        edge.SetLayer(k.Edge_Cuts)
        edge.SetWidth(k.FromMM(.05))
        board.Add(edge)

    # Non-centrosymmetric key for a face-to-face flip about X (Y changes sign).
    for i, (x, y) in enumerate([(-16,-8), (16,-8), (16,8)], 1):
        add_footprint(board, "MountingHole", "MountingHole_2.2mm_M2",
                      standard / "MountingHole.pretty", f"H{i}", x, -y if socket else y)
    pretty = directory / "Para_LAN.pretty"
    jack = add_footprint(board, "Para_LAN", SOCKET if socket else PLUG, pretty, "J1", 0, 0)
    probes = add_footprint(board, "Para_LAN", "DF40_Probe_Field", pretty, "TP1", 0, 0)
    for row, sign in [('A', -1), ('B', 1)]:
        for i in range(1, 21):
            contact = f"{row}{i:02}"
            net = k.NETINFO_ITEM(board, contact)
            board.Add(net)
            source = jack.FindPadByNumber(contact)
            target = probes.FindPadByNumber(contact)
            source.SetNet(net)
            target.SetNet(net)
            neck = k.VECTOR2I(source.GetPosition().x, k.FromMM(sign * 3))
            for a, b in [(source.GetPosition(), neck), (neck, target.GetPosition())]:
                trace = k.PCB_TRACK(board)
                trace.SetStart(a)
                trace.SetEnd(b)
                trace.SetLayer(k.F_Cu)
                trace.SetWidth(k.FromMM(.16))
                trace.SetNet(net)
                board.Add(trace)
            for back in (False, True):
                legend(board, contact, k.ToMM(target.GetPosition().x), sign * 18.35, back, True)
    for back in (False, True):
        legend(board, name + " / DC ONLY", 0, -8, back)
    output = directory / (name + ".kicad_pcb")
    k.SaveBoard(str(output), board)
    # Match the connector's 0.17 mm minimum space between copper lands.
    project = json.loads((LIB / "Box-dual-LAN-fit.kicad_pro").read_text())
    project["meta"]["filename"] = name + ".kicad_pro"
    output.with_suffix(".kicad_pro").write_text(json.dumps(project, indent=2) + "\n")
    return output


def fab(board):
    with TemporaryDirectory() as temp:
        work = Path(temp)
        subprocess.run(["kicad-cli","pcb","drc","--exit-code-violations","-o",
                        str(board.with_suffix(".rpt")),str(board)], check=True)
        subprocess.run(["kicad-cli","pcb","export","gerbers","-l",
                        "F.Cu,B.Cu,F.Paste,F.Mask,B.Mask,F.Silkscreen,B.Silkscreen,Edge.Cuts",
                        "-o",temp,str(board)], check=True)
        subprocess.run(["kicad-cli","pcb","export","drill","--excellon-separate-th",
                        "--excellon-units","mm","-o",temp,str(board)], check=True)
        for kind,count in [("PTH",40),("NPTH",3)]:
            drill = (work / f"{board.stem}-{kind}.drl").read_text()
            assert sum(line.startswith("X") for line in drill.splitlines()) == count
        with ZipFile(board.parent / (board.stem+"-Gerber.zip"), "w", ZIP_DEFLATED) as z:
            for path in sorted(work.iterdir()):
                z.write(path, path.name)


def main(dest, standard):
    dest.mkdir(exist_ok=True, parents=True)
    copy2(LIB / "fp-lib-table", dest / "fp-lib-table")
    copytree(LIB / "Para_LAN.pretty", dest / "Para_LAN.pretty", dirs_exist_ok=True)
    for name, socket in [("DF40-plug",False), ("DF40-socket",True)]:
        fab(make_board(dest, name, socket, standard))
    with (dest/"continuity.csv").open("w", newline="", encoding="utf-8-sig") as handle:
        writer = csv.writer(handle)
        writer.writerow(["插头测试点","预期母座测试点（按三孔对齐）","实测母座测试点","通路电阻 Ω（扣除表笔）","其余39点开路检查","备注"])
        for row, mate in [('A','B'), ('B','A')]:
            for i in range(1,21):
                writer.writerow([f"{row}{i:02}", f"{mate}{i:02}", "", "", "", ""])


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--kicad-footprints", type=Path, default=Path("/usr/share/kicad/footprints"))
    args=parser.parse_args()
    main(args.output.resolve(), args.kicad_footprints)
