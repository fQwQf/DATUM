"""Audit the Box Q38 boot-sheet contacts and compare the service layout with native CAD."""
import argparse
import json
import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np
import pcbnew

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools" / "fit"))
from check_internals import render

PROJECT = ROOT / "Box/pcb/q38/Box-Q38-carrier"
SCAD = ROOT / "Box/cad/rear-io-fit.scad"


def check_electrical(out):
    sch, board = PROJECT.with_suffix(".kicad_sch"), PROJECT.with_suffix(".kicad_pcb")
    for command, dest, file in [
        (["sch","export","netlist","--format","kicadxml"],"net.xml",sch),
        (["sch","erc","--format","json"],"erc.json",sch),
        (["pcb","drc","--schematic-parity","--format","json"],"drc.json",board),
    ]:
        subprocess.run(["kicad-cli",*command,"-o",str(out/dest),str(file)],check=True,
                       stdout=subprocess.DEVNULL)
    nets = {}
    open_pins = set()
    for n in ET.parse(out/"net.xml").findall(".//nets/net"):
        pins = {(p.get("ref"),p.get("pin")) for p in n.findall("node")}
        if n.get("name").startswith("unconnected"):
            assert len(pins) == 1
            (item,) = pins
            assert item[0] == "U1"
            open_pins.add(item[1])
        else:
            nets[n.get("name").lstrip("/")] = pins
    ground = {("U1",f"J1_{p}") for p in (2,27,54,55,76,77,99)}
    ground.update(("U1",f"J2_{p}") for p in (10,11,12,13,14,15,16,17,22,32,43,46,57,68,69))
    supplies = {("U1",f"J2_{p}") for p in range(1,10)}
    expect = {
        "SOM_5V": supplies | {("TP1","1"),("TP9","1")},
        "GND": ground | {("SW1","2"),("TP2","1"),("TP5","1"),("TP10","1")},
        "UART0_RX":{("U1","J1_3"),("R1","1")}, "DBG_RX":{("R1","2"),("TP3","1")},
        "UART0_TX":{("U1","J1_5"),("R2","1")}, "DBG_TX":{("R2","2"),("TP4","1")},
        "PWRON_L":{("U1","J2_19"),("SW1","1"),("TP8","1")},
        "VDC_EXT":{("U1","J2_23"),("TP6","1")}, "RESET_L":{("U1","J2_29"),("TP7","1")},
    }
    expect["GND"].update({("J1","5"),("J1","6"),("R3","2"),("R4","2")})
    expect.update({
        "USB_VBUS_RAW": {("J1","1"),("J1","2"),("TP11","1")},
        "USB_CC1": {("J1","3"),("R3","1")},
        "USB_CC2": {("J1","4"),("R4","1")},
    })
    supply = "Core supply/"
    expect["GND"].update({(f"C{i}", "2") for i in range(1, 6)})
    expect["GND"].update({("TP13","1"), ("TP15","1"), ("U2","1"), ("R6","2")})
    expect["SOM_5V"].add(("R7","2"))
    expect.update({
        supply+"VSYS_1S": {("C1","1"),("C2","1"),("L1","1"),("TP12","1"),
                            ("U2","5"),("U2","6"),("U2","7")},
        supply+"BOOST_SW": {("L1","2"),("U2","2")},
        supply+"BOOST_FB": {("C6","2"),("R5","2"),("R6","1"),("U2","4")},
        supply+"BOOST_5V": {("C3","1"),("C4","1"),("C5","1"),("C6","1"),("R5","1"),
                             ("R7","1"),("TP14","1"),("U2","3")},
    })
    assert nets == expect
    all_pins = {f"J{j}_{n}" for j in (1,2) for n in range(1,101)}
    connected = {p for pins in nets.values() for ref,p in pins if ref=="U1"}
    assert open_pins == all_pins - connected and len(connected)==36
    assert {"J1_41","J1_44"} <= open_pins
    erc = [v for sh in json.loads((out/"erc.json").read_text())["sheets"] for v in sh["violations"]]
    for v in erc:
        assert v["type"]=="pin_not_connected"
        assert all(any(f"Pin {p} [" in i["description"] for p in open_pins) for i in v["items"])
    drc = json.loads((out/"drc.json").read_text())
    assert not drc["violations"] and not drc["unconnected_items"]
    [issue] = drc["schematic_parity"]
    assert issue["type"]=="missing_footprint" and "U1 " in issue["description"]
    pcb = pcbnew.LoadBoard(str(board))
    assert pcb.FindFootprintByReference("R1").IsDNP()
    assert not pcb.FindFootprintByReference("R2").IsDNP()
    for ref in ("R7","C6"):
        assert pcb.FindFootprintByReference(ref).IsDNP(), ref
    print(f"{len(connected)}/200 defined contacts; {len(open_pins)} open; {len(erc)} open-pin ERC findings")
    return pcb


def xy(point):
    return 4+pcbnew.ToMM(point.x), 78-pcbnew.ToMM(point.y)


def check_fit(pcb, work):
    pol = pcbnew.SHAPE_POLY_SET()
    assert pcb.GetBoardPolygonOutlines(pol) and pol.OutlineCount()==1
    pcb_outline = np.array([xy(p) for p in pol.Outline(0).CPoints()])
    outline = mf.CrossSection([pcb_outline], mf.FillRule.EvenOdd)
    host = render(work,SCAD,'PART="main"')
    ring = max(host.project().to_polygons(),key=lambda q: abs(np.dot(q[:,0],np.roll(q[:,1],1))
                                                             -np.dot(q[:,1],np.roll(q[:,0],1))))
    expected = mf.CrossSection([ring],mf.FillRule.EvenOdd)
    delta = (outline-expected).area()+(expected-outline).area()
    assert delta < .01, delta
    assert pcb.GetCopperLayerCount()==6 and pcb.GetDesignSettings().GetBoardThickness()==pcbnew.FromMM(1.2)
    parts = [render(work,SCAD,f'PART="{p}"','SSD_LENGTH=60') for p in
             ("module","socket","ssd","service","radio","io","bridge","heads","port0","port1","port2")]
    field = SCAD.with_name("field-terminal.scad")
    hood = [render(work,field,f'PART="{p}"',"POSITIONS=7") for p in
            ("hood","carrier","header","internal_header","leads","strap","screws")]
    for f in pcb.GetFootprints():
        ref=f.GetReference()
        x,y=xy(f.GetPosition())
        if ref.startswith("H"):
            drill=mf.Manifold.cylinder(1.2,1.08,1.08,48).translate((x,y,7.1))
            assert (drill^host).volume()<.001
            continue
        if ref == "J1":
            assert np.allclose((x,y),(99.1,54.65))
            assert abs(f.GetOrientationDegrees()) == 180
            # The CAD bridge already includes the manufacturer's mated envelope.
            continue
        if ref.startswith("TP"):
            body=mf.Manifold.cylinder(.05,.6,.6,36).translate((x,y,8.3))
            probe=mf.Manifold.cylinder(16,.5,.5,36).translate((x,y,8.35))
            assert all((probe^p).volume()<.001 for p in parts), ref
        else:
            bounds = {
                "SW1": (5.4,3.6,2.7), "U2": (2.1,2.1,1.0), "L1": (6.0,5.5,3.0),
                "R7": (3.3,1.7,.7), **{f"C{i}": (1.45,2.1,1.5) for i in range(1,6)},
            }
            w,d,h=bounds.get(ref, (2.4,1.3,.7))
            body=mf.Manifold.cube((w,d,h)).translate((x-w/2,y-d/2,8.3))
        assert all((body^p).volume()<.001 for p in parts+hood),ref
    return pcb_outline


def draw(pcb,ring,path):
    import matplotlib.pyplot as plt
    from matplotlib.patches import Circle, Rectangle
    fig,(left,right)=plt.subplots(1,2,figsize=(12,4.6),width_ratios=[1,1.35])
    colors={"/SOM_5V":"#c66b46","/GND":"#365e65","/PWRON_L":"#a38336"}
    for ax in (left,right):
        ax.fill(*ring.T,color="#e6eee9",ec="#688779")
        for tr in pcb.GetTracks():
            a,b=xy(tr.GetStart()),xy(tr.GetEnd())
            ax.plot([a[0],b[0]],[a[1],b[1]],color=colors.get(tr.GetNetname(),"#71648b"),
                    linewidth=1.6)
        for fp in pcb.GetFootprints():
            x,y=xy(fp.GetPosition())
            for pad in fp.Pads():
                a,b=xy(pad.GetPosition())
                rad=pcbnew.ToMM(pad.GetSize().x)/2
                ax.add_patch(Circle((a,b),rad,fc="white" if fp.GetReference().startswith("H") else "#a6894b",
                                    ec="#554e40",lw=.45))
            ref=fp.GetReference()
            if ax == right and 39 < x < 78 and 43 < y < 68 and not ref.startswith("H"):
                dy=-1.7 if ref in ("R1","R2","TP5","TP7","TP10") else 1.5
                ax.text(x,y+dy,ref,ha="center",fontsize=7)
        ax.set_aspect("equal");ax.set_xlabel("X (mm)")
        ax.add_patch(Rectangle((76,13),38,38,facecolor="#a3aabd",alpha=.65))
    left.text(95,32,"Q38\nreserved",ha="center",va="center",fontsize=9)
    left.set(xlim=(0,118),ylim=(0,84),ylabel="Y (mm)",title="Box host outline")
    right.set(xlim=(39,78),ylim=(43,68),title="Service copper and probe pads")
    fig.tight_layout();fig.savefig(path,dpi=160);plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--drawing",type=Path)
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    board=check_electrical(args.output)
    with TemporaryDirectory() as tmp:
        contour=check_fit(board,Path(tmp))
    if args.drawing:
        draw(board,contour,args.drawing)
