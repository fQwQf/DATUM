"""Export the Box's passive LAN fit board and notched mainboard placement study."""
import argparse
import math
from pathlib import Path
import subprocess
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

import pcbnew as k

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT/"Box/pcb/dual-lan"
CARD = DIRECTORY/"Box-dual-LAN-fit.kicad_pcb"
MAIN = DIRECTORY.parent/"Para_Box_v1.2_RK3572_Mainboard.kicad_pcb"


def point(x,y):
    return k.VECTOR2I(k.FromMM(x),k.FromMM(y))


def export_placement(output, front_terminal=False, terminal_positions=6):
    board=k.LoadBoard(str(MAIN))
    for item in list(board.GetDrawings()):
        if item.GetLayer()==k.Edge_Cuts:
            board.Delete(item)
    outline=[(0,0),(7,0),(7,21.1),(57,21.1),(57,0),(110,0),(110,74),(0,74)]
    if front_terminal:
        # The six-way fixture has a rectangular opening. The current seven-way insert uses routed corners.
        if terminal_positions not in (6, 7):
            raise ValueError("Supported front carriers have six or seven positions")
        if terminal_positions == 7:
            # Match the seven-way CAD's R1 corners to 0.003 mm chord deviation.
            cut = [(35.35, 74)]
            for cx, start in ((34.35, 0), (11.65, -90)):
                for i in range(13):
                    angle = math.radians(start - i * 7.5)
                    cut.append((cx + math.cos(angle), 67.10 + math.sin(angle)))
            cut.append((10.65, 74))
        else:
            cut = [(33.8,74),(33.8,66.4),(12.2,66.4),(12.2,74)]
        outline[-1:-1] = cut
    for a,b in zip(outline,outline[1:]+outline[:1]):
        edge=k.PCB_SHAPE(board)
        edge.SetShape(k.SHAPE_T_SEGMENT)
        edge.SetStart(point(*a))
        edge.SetEnd(point(*b))
        edge.SetWidth(k.FromMM(.15))
        edge.SetLayer(k.Edge_Cuts)
        board.Add(edge)
    for fp in list(board.GetFootprints()):
        if fp.GetReference() in ("J_LAN1","J_LAN2") or (front_terminal and fp.GetReference()=="J_ISO"):
            board.Delete(fp)
        elif fp.GetReference()=="U1":
            fp.SetPosition(point(56,33.5))
    name="Hirose_DF40HC-40DS-3.0"
    mate=k.FootprintLoad(str(DIRECTORY/"Para_LAN.pretty"),name)
    mate.SetFPID(k.LIB_ID("Para_LAN",name))
    mate.SetReference("J_LAN_LINK")
    mate.SetValue("DF40HC(3.0)-40DS-0.4V(51)")
    mate.SetPosition(point(64.5,9.0))
    # Both mating faces look inward. Flip around the long connector axis;
    # this preserves column order and exchanges the two local contact rows.
    board.Add(mate)
    mate.Flip(mate.GetPosition(),k.FLIP_DIRECTION_TOP_BOTTOM)
    title=board.GetTitleBlock()
    title.SetTitle("Para Box | LAN and field cutouts | placement only" if front_terminal else "Para Box | LAN cutout study | placement only")
    board.SetTitleBlock(title)
    k.SaveBoard(str(output),board)


def main(dest):
    dest.mkdir(parents=True,exist_ok=True)
    export_placement(dest/"Box-main-LAN-placement.kicad_pcb")
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        subprocess.run(["kicad-cli","pcb","drc","--exit-code-violations","-o",str(work/"drc.rpt"),str(CARD)],check=True)
        subprocess.run(["kicad-cli","pcb","export","gerbers","-l","F.Cu,B.Cu,F.Mask,B.Mask,F.Paste,F.Silkscreen,B.Silkscreen,Edge.Cuts","-o",str(work),str(CARD)],check=True)
        subprocess.run(["kicad-cli","pcb","export","drill","--excellon-separate-th","--excellon-units","mm","-o",str(work),str(CARD)],check=True)
        drills=list(work.glob("*.drl"))
        assert len(drills)==2 and (work/(CARD.stem+"-F_Paste.gtp")).is_file()
        # Verify that the plots contain both ports, their alignment pegs and all three M2 holes.
        for path in drills:
            hits=[line for line in path.read_text().splitlines() if line.startswith("X")]
            assert len(hits)==(7 if path.name.endswith("-NPTH.drl") else 38),(path,hits)
        archive=dest/"Box-LAN-unpowered-fit-Gerber.zip"
        with ZipFile(archive,"w",ZIP_DEFLATED) as z:
            for path in sorted(work.iterdir()):
                if path.suffix!=".rpt":
                    z.write(path,path.name)
        with ZipFile(archive) as z:
            assert z.testzip() is None
        print(f"{archive.name}: 38 PTH, 7 NPTH; no signal traces")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    main(parser.parse_args().output)
