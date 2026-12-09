"""Build the six-design, four-model pilot RFQ set from current sources using KiCad 9."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle

import export_box_terminal
import export_cube_bay_power
from export_fit_boards import BOARDS, ROOT, drill_hits, mesh_bounds, export as export_fit

# Order quantities are the actual build need; suppliers quote their own MOQ separately.
MODULES = [
    ("Cube", "Cube-SATA-bay-Gerber.zip", 1.60, 2, "双层外层1 oz；U1六个0.20 mm导热孔，树脂填孔、平坦化和盖铜；分列钢网和贴装"),
    ("Box", "Box-seven-field-Gerber.zip", 1.00, 1, "双面贴件；以位号和装配面为准；七针逐线通断"),
]
NOTES = {
    "A14": "平底短板右前局部延伸 12 mm；无器件。用电池假块检查板边和取出行程。",
    "P15": "两处 2280 插座，各 69 个焊盘。可选装两只 TE 1-2199119-6，试装卡夹和假卡。",
    "Cube": "仅检查主板支承与内部堆叠。风扇和磁盘供电须单独验证。",
    "Box": "后侧低位双网口让位；前侧七位端子切口 24.70 × 7.90 mm，内角 R1。",
}


def package_plots(path):
    with ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError(f"Bad archive: {path}")
        def layer(ext):
            name, = [n for n in z.namelist() if n.endswith(ext)]
            return z.read(name).decode()
        specs = json.loads(layer(".gbrjob"))["GeneralSpecs"]
        return specs, layer(".gm1"), layer("-NPTH.drl"), layer(".gtl")


def inspection_sheet(pdf, model, thickness, contours, drills, copper):
    # A single mm-coordinate axis spans the full A3 page; do not crop the PDF.
    fig = plt.figure(figsize=(420/25.4, 297/25.4))
    ax = fig.add_axes((0, 0, 1, 1), xlim=(0,420), ylim=(297,0), aspect="equal")
    ax.set_axis_off()
    ax.text(19, 21, f"{model}  |  全尺寸试装板", size=23, weight="bold")
    ax.text(19, 33, NOTES[model], size=12)
    edges = []
    previous = None
    for x,y,op in re.findall(r"^X(-?\d+)Y(-?\d+)D(01|02)\*$", contours, re.M):
        point = (int(x)/1e6, -int(y)/1e6)
        if op == "01":
            if previous is None:
                raise ValueError("Profile starts without a move command")
            edges.append((previous, point))
        previous = point
    xs, ys = zip(*(p for edge in edges for p in edge))
    w, h = max(xs)-min(xs), max(ys)-min(ys)
    ox, oy = (420-w)/2-min(xs), 150-h/2-min(ys)
    ax.text(19, 46, f"板框中心线 {w:g} × {h:g} mm    板厚 {thickness:.2f} mm    正面俯视", size=11)
    for (x,y),(u,v) in edges:
        ax.plot((ox+x,ox+u),(oy+y,oy+v),lw=.7,color="#243c48")
    hits = list(drill_hits(drills))
    for x,y,d in hits:
        ax.add_patch(Circle((ox+x,oy+y),d/2,ec="#006c6b",fill=False,lw=.6))
    for x,y in re.findall(r"^X(-?\d+)Y(-?\d+)D03\*$", copper, re.M):
        ax.plot(ox+int(x)/1e6, oy-int(y)/1e6, ".", color="#a15d32", markersize=1.0)
    ax.text(19, 259, f"{len(hits)} 个非金属化孔；孔径以钻孔文件为准。图中小棕点表示贴装焊盘中心。", size=10)
    ax.plot([19,119],[274,274],color="black",lw=.7)
    for x in (19,119):
        ax.plot([x,x],[272,276],color="black",lw=.7)
    ax.text(126, 275, "100 mm 校尺  ·  A3 原尺寸打印",size=11)
    pdf.savefig(fig)
    plt.close(fig)


def build(work, target):
    fab = work / "Gerber"
    fab.mkdir()
    records = work / "装配与检验"
    supplier_rows = []
    plt.rcParams["font.family"] = "Noto Sans CJK JP"
    with PdfPages(work/"试装板检验图-A3.pdf") as pdf:
        for model in BOARDS:
            export_fit(model, fab, records/model)
            path = fab/f"{model}-fit-only.zip"
            specs, outline, drill, pads = package_plots(path)
            thickness = specs["BoardThickness"]
            if specs["LayerNumber"] != 2:
                raise ValueError(f"{model}: fit board layer count")
            inspection_sheet(pdf, model, thickness, outline, drill, pads)
            supplier_rows.append((model, path.name, thickness, 1, NOTES[model]))
    prints = work/"打印件"
    prints.mkdir()
    for filename, source, selection in (
        ("A14-power-bay-gauge.stl", "A14/cad/internal-assembly.scad", 'VIEW="power_bay_gauge"'),
        ("P15-2280-clip.stl", "P15/cad/DATUM_P15_v44_CD8180.scad", 'SERVICE_PART="storage_clip"'),
    ):
        subprocess.run(["openscad","--hardwarnings","--export-format","binstl","-o",
                        prints/filename,"-D",selection,ROOT/source],check=True,capture_output=True)
        bounds = mesh_bounds(prints/filename)
        if abs(bounds[2][0]) > .001:
            raise ValueError(f"Print-bed datum does not match exported mesh: {filename}")
    with TemporaryDirectory() as temp:
        out = Path(temp)/"Cube"
        export_cube_bay_power.export(out)
        box = Path(temp)/"Box"
        export_box_terminal.export(box, positions=7, include_bench=False)
        for model, name, thickness, per_machine, note in MODULES:
            module = Path(temp)/model
            source = module/name
            with ZipFile(source) as z:
                job, = [n for n in z.namelist() if n.endswith(".gbrjob")]
                specs = json.loads(z.read(job))["GeneralSpecs"]
                if (z.testzip() or specs["LayerNumber"] != 2
                        or abs(specs["BoardThickness"]-thickness) > .001):
                    raise ValueError(name + ": CAM layer count/thickness")
            shutil.copy2(source, fab/name)
            supplier_rows.append((model, name, thickness, per_machine, note))
        for name in ("sourcing.csv","placement.csv","assembly-top.svg","schematic.pdf","DRC.rpt","ERC.rpt","disk-voltage.csv"):
            shutil.copy2(out/name, records/"Cube"/name)
        for name in ("carrier-SMT.csv","Box-seven-carrier.pdf","seven-continuity.csv","carrier-drc.rpt","carrier-erc.rpt"):
            shutil.copy2(box/name, records/"Box"/name)
    with (work/"逐板询价.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["机型","单独上传的文件","层数","FR4板厚_mm","一台净用板","五台净用板","工艺及用途",
                         "供应商MOQ","首批实购数量","首批裸板含税_元","钢网及贴装_元","特殊工艺_元","运费_元","交期","报价编号"])
        for model,name,t,n,note in supplier_rows:
            writer.writerow([model,name,2,f"{t:.2f}",n,5*n,note]+[""]*8)
    with (records/"连接器用料.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer = csv.writer(f,lineterminator="\n")
        writer.writerow(["机型","用途","位号","厂家料号","每机净用量","五台净用量"])
        writer.writerows([
            ["P15","可选试装","J_NVME1 J_NVME2","1-2199119-6",2,10],
            ["Box","七位载板","J1","1778816",1,5],["Box","七位载板","J2","SM07B-SRSS-TB(LF)(SN)",1,5],
            ["Box","现场插头","","1778887",1,5],["Box","线束胶壳","","SHR-07V-S-B",2,10],
            ["Box","预压线","","ASSHSSH28K51",7,35]])
    shutil.copy2(ROOT/"docs/engineering/pcb-pilot-set.md",work/"先读.md")
    revision = subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip()
    changes = subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,text=True).strip()
    (work/"构建版本.txt").write_text(revision + (" (有工作区更改)" if changes else "") + "\n")
    files = sorted(p for p in work.rglob("*") if p.is_file())
    (work/"SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(work)}\n" for p in files))
    target.parent.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=target.parent) as stage:
        pack = Path(stage)/"delivery.zip"
        with ZipFile(pack,"w",ZIP_DEFLATED) as archive:
            for p in files+[work/"SHA256SUMS"]:
                archive.write(p,p.relative_to(work))
        with ZipFile(pack) as archive:
            if archive.testzip():
                raise ValueError("Pilot package CRC mismatch")
        pack.replace(target)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as tmp:
        build(Path(tmp), args.output.resolve())
