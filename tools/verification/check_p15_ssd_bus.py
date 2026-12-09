"""DC screen of both populated SSD power branches using the native KiCad copper."""
import argparse
import csv
import math
from pathlib import Path

import numpy as np
import pcbnew as k
from matplotlib.path import Path as Polygon
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.sparse.linalg import spsolve

from cube_spinup_budget import ROOT, copper_resistivity

HOST = ROOT / "P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb"

POWER = "2 4 12 14 16 18 70 72 74".split()
GROUND = "1 3 9 15 21 27 33 39 45 51 57 71 73 75".split()


def polygon_mask(contour, holes, xs, ys, canvas):
    def coordinates(ring):
        return np.array([(p.x/1e6,p.y/1e6) for p in ring.CPoints()])
    outer = coordinates(contour)
    lo,hi = outer.min(axis=0),outer.max(axis=0)
    cols = slice(xs.searchsorted(lo[0]),xs.searchsorted(hi[0],side="right"))
    rows = slice(ys.searchsorted(lo[1]),ys.searchsorted(hi[1],side="right"))
    xx,yy = np.meshgrid(xs[cols],ys[rows])
    points = np.column_stack((xx.ravel(),yy.ravel()))
    inside = Polygon(outer).contains_points(points)
    for hole in holes:
        inside &= ~Polygon(coordinates(hole)).contains_points(points)
    canvas[rows,cols] |= inside.reshape(xx.shape)


def mesh(board, net, pitch):
    xs = np.arange(54.033,220,pitch)
    ys = np.arange(23.039,56,pitch)
    assert xs[-1] > 219 and ys[-1] > 54.6
    tracks = [t for t in board.GetTracks() if t.GetNetname() == net]
    pads = [p for fp in board.GetFootprints() for p in fp.Pads() if p.GetNetname() == net]
    ids = {}
    count = 0
    edge_a,edge_b,conductance = [],[],[]
    rho = copper_resistivity(70)/1000  # ohm mm
    inner_feed = k.In2_Cu if board.GetCopperLayerCount() == 4 else k.In8_Cu
    layers = (k.F_Cu, k.In1_Cu, inner_feed, k.B_Cu)
    for layer,thickness in zip(layers,(.030,.015,.015,.030)):
        mask = np.zeros((len(ys),len(xs)),dtype=bool)
        shapes = [z.GetFilledPolysList(layer) for z in board.Zones()
                  if z.GetNetname()==net and z.GetLayer()==layer and not z.GetIsRuleArea()]
        for item in [*tracks,*pads]:
            if not item.IsOnLayer(layer):
                continue
            poly = k.SHAPE_POLY_SET()
            item.TransformShapeToPolygon(poly,layer,0,1000,k.ERROR_INSIDE)
            shapes.append(poly)
        for poly in shapes:
            for i in range(poly.OutlineCount()):
                polygon_mask(poly.COutline(i),[poly.CHole(i,j) for j in range(poly.HoleCount(i))],xs,ys,mask)
        layer_ids = np.full(mask.shape,-1,dtype=np.int32)
        layer_ids[mask] = np.arange(count,count+mask.sum())
        count += mask.sum()
        ids[layer] = layer_ids
        for left,right in [(layer_ids[:-1,:],layer_ids[1:,:]),(layer_ids[:,:-1],layer_ids[:,1:])]:
            both = (left>=0) & (right>=0)
            edge_a.append(left[both])
            edge_b.append(right[both])
            conductance.append(np.full(both.sum(),thickness/rho))
    def index(layer, pos):
        col = round((pos.x/1e6-xs[0])/pitch)
        row = round((pos.y/1e6-ys[0])/pitch)
        return ids[layer][row,col]
    for via in tracks:
        if not isinstance(via,k.PCB_VIA):
            continue
        # Barrel area based on 20 um plating and the finished hole diameter.
        area = math.pi*(k.ToMM(via.GetDrillValue())+.020)*.020
        nodes = [(z,index(layer,via.GetPosition())) for layer,z in zip(layers,(0,.12,1.08,1.2))]
        nodes = [(z,n) for z,n in nodes if n >= 0]
        for (lo,a),(hi,b) in zip(nodes,nodes[1:]):
            edge_a.append([a]);edge_b.append([b]);conductance.append([area/(rho*(hi-lo))])
    a,b,g = map(np.concatenate,(edge_a,edge_b,conductance))
    matrix = coo_matrix((np.r_[g,g,-g,-g],(np.r_[a,b,a,b],np.r_[a,b,b,a])),shape=(count,count)).tocsr()
    def port(ref,pin):
        pad = board.FindFootprintByReference(ref).FindPadByNumber(str(pin))
        assert pad.GetNetname()==net
        node = index(pad.GetLayer(),pad.GetPosition()) if pad.GetLayer() in (k.F_Cu,k.B_Cu) else -1
        # Pad.GetLayer() on some KiCad versions returns the default layer for mirrored pads.
        if pad.IsOnLayer(k.B_Cu) and not pad.IsOnLayer(k.F_Cu):
            node = index(k.B_Cu,pad.GetPosition())
        assert node >= 0, (ref,pin,pitch)
        return node
    return matrix,port


def solve(board,net,grid,source,loads):
    mat,port = mesh(board,net,grid)
    fixed = [port(ref,pin) for ref,pin in source]
    ports = [[port(ref,pin) for ref,pin in group] for group in loads]
    _,island = connected_components(mat,directed=False)
    live = island == island[fixed[0]]
    assert all(live[n] for n in fixed) and all(live[n] for group in ports for n in group), (net,grid)
    live[fixed] = False
    current = np.zeros(mat.shape[0])
    for group in ports:
        np.add.at(current,group,1/len(group))  # each loaded slot draws 1 A
    volts = np.zeros_like(current)
    volts[live] = spsolve(mat[live,:][:,live],current[live])
    return [1000*max(volts[group]) for group in ports]  # mV per A, or mOhm


def screen(board,pitch):
    bays = (1,2)
    feed = solve(board,"SSD_3V3_IN",pitch,[("TP301",1)],
                 [[(f"U{n}01",p) for p in (1,2)] for n in bays])
    gnd = solve(board,"GND",pitch,[("TP302",1)],
                [[(f"J_NVME{n}",p) for p in GROUND] for n in bays])
    output = [solve(board,f"SSD{n}_3V3",pitch,[(f"U{n}01",p) for p in (7,8)],
                    [[(f"J_NVME{n}",p) for p in POWER]])[0] for n in bays]
    return zip(bays,feed,output,gnd)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv",type=Path)
    parser.add_argument("--board",type=Path,default=HOST)
    parser.add_argument("--require-3a",action="store_true",help="fail when the documented dual 3 A voltage budget is missed")
    parser.add_argument("--grids",nargs="+",type=float,default=[.125,.100,.080])
    args = parser.parse_args()
    board = k.LoadBoard(str(args.board.resolve()))
    lowest_margin = math.inf
    with args.csv.open("w",newline="") as f:
        w = csv.writer(f,lineterminator="\n")
        w.writerow(["grid_mm","slot","input_copper_mOhm","switched_copper_mOhm","ground_copper_mOhm","copper_loop_mOhm",
                    "screened_at_3A_V","margin_over_3p135_mV"])
        for grid in args.grids:
            for bay,feed,out,gnd in screen(board,grid):
                copper = feed+out+gnd
                # Same source, contacts, switch and transient allowances as the previous layout.
                drive = 3.34 - .030 - 3*(copper+30+10)/1000
                margin = (drive-3.135)*1000
                lowest_margin = min(lowest_margin,margin)
                row = [grid,bay,*[round(float(r),3) for r in (feed,out,gnd,copper)],
                       round(float(drive),5), round(float(margin),2)]
                print(row,flush=True)
                w.writerow(row)
    if args.require_3a and lowest_margin < 0:
        parser.exit(1, f"Dual-slot voltage budget missed by {-lowest_margin:.2f} mV\n")
