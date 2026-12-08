"""Rebuild the A14 battery bay, validate its split gauge, and evaluate measured regional maxima."""
import argparse
import csv
import json
import math
import os
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import manifold3d as mf
import numpy as np

from check_lemur import ENTRY, render

GAUGE = ENTRY.with_name("A14-pack-gauge.scad")
WITNESS = {"K":(124,92,5.55), "T":(124,42,6.85)}
FIELDS = ["region", "xmin_mm", "ymin_mm", "xmax_mm", "ymax_mm", "sample_id",
          "whole_region_scanned", "max_height_mm", "upper_error_mm", "registration_error_mm", "scan_reference"]


def load_sample(path, regions):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.DictReader(handle))
    by_id = {row["region"]: row for row in rows}
    if len(rows) != len(regions) or set(by_id) != {r[0] for r in regions}:
        raise ValueError("One unique measurement row is required for every region")
    sample_ids = {r["sample_id"].strip() for r in rows}
    if len(sample_ids) != 1 or not all(sample_ids):
        raise ValueError("All rows must identify the same physical sample")
    measurements = {}
    for name,x0,y0,x1,y1,_ in regions:
        r = by_id[name]
        if [float(r[k]) for k in FIELDS[1:5]] != [x0,y0,x1,y1]:
            raise ValueError(f"{name}: region limits differ from this CAD revision")
        if r["whole_region_scanned"].strip().lower() != "yes":
            raise ValueError(f"{name}: incomplete coverage cannot bound the region maximum")
        registration = float(r["registration_error_mm"])
        reference = r["scan_reference"].strip()
        if not math.isfinite(registration) or not 0 < registration <= .10 or not reference:
            raise ValueError(f"{name}: provide scan reference and XY registration error up to 0.10 mm")
        height, error = float(r["max_height_mm"]),float(r["upper_error_mm"])
        if not all(math.isfinite(n) and n > 0 for n in (height,error)):
            raise ValueError(f"{name}: expected a positive height and positive uncertainty")
        measurements[name] = dict(max_height_mm=height,upper_error_mm=error,
                                  registration_error_mm=registration,scan_reference=reference)
    return sample_ids.pop(),measurements


def inspection_sheet(regions,w,d):
    # SVG viewBox and physical page share the same mm units. The outline is shown at 1:1.
    palette = {"K":"#ebc3ae","R":"#d9bd72","T":"#bddbd3","P":"#e8eae2"}
    elements = ['<svg xmlns="http://www.w3.org/2000/svg" width="297mm" height="210mm" viewBox="0 0 297 210">',
                '<title>A14 电池样品 · 全幅分区高度记录</title>',
                '<rect width="297" height="210" fill="white"/>',
                '<g font-family="Noto Sans CJK SC,Noto Sans CJK JP,sans-serif" fill="#253b3b">']

    def text(x,y,content,size=3.2,bold=False):
        weight='bold' if bold else 'normal'
        elements.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}">{content}</text>')

    text(24,15,"A14 平底版 · 电池样品高度记录",6.3,True)
    text(24,23,"CS-THM240HB.2　原键盘／触控板居中　单位 mm　按共同安装支承面测最高点")
    text(24,35,"出线长边朝主板 ↑",3.4,True)
    text(168,35,"色块为来料检验分区，数值为新包允许上限",3)
    left,front=24,142
    for name,x0,y0,x1,y1,limit in regions:
        elements.append(f'<rect x="{left+x0}" y="{front-y1}" width="{x1-x0}" height="{y1-y0}" '
                        f'fill="{palette[name[0]]}" stroke="#4f6866" stroke-width=".11"/>')
        if name[0] != "R":
            tx=left+(x0+x1)/2-(39 if name in WITNESS else 12)
            text(tx,front-(y0+y1)/2,f"{name}　≤ {limit:.2f}",3.7,True)
    for name,(x,y,_) in WITNESS.items():
        cx,cy=left+x,front-y
        elements.append(f'<path d="M{cx-1.5} {cy}h3 M{cx} {cy-1.5}v3" '
                        'stroke="#243936" stroke-width=".22" fill="none"/>')
        text(cx+2,cy-1.4,name+"1",2.8)
    text(24,149,"(0,0) 设计包络左前角　X 向右，Y 向主板。包体、台阶和凸起均以同一安装姿态扫描。",3)
    text(24,157,"金色窄边限高 5.15 mm。RL / RR 为左、右边，RF / RB 为前、后边；每条分别取整区最高值。",3.1,True)
    text(24,165,"键盘检验带自 Y=85.0 至后缘，含平面误差。扫描区末端超出样品外缘的部分为空。")
    text(24,173,"新包高度上界 = 全区最高读数 + Z 测量误差上界。分区尺寸见随附 CSV；遮挡或漏扫记为未完成。")
    text(24,182,"样品批次 ____________________　支承／出线方向 ______________　测量设备及误差 ______________")
    text(24,191,"以实际大小打印，先验 100 mm 标尺。纸张用于定位；高度零位取实际安装支承面。",3)
    elements.append('<path d="M24 195v5 M24 197.5h100 M124 195v5" stroke="#334d48" stroke-width=".45"/>')
    text(129,199,"100.00 mm",3.2,True)
    return "\n".join(elements+["</g></svg>",""])


def rebuild(work, out, sample=None, extent=None):
    meta = work/"dimensions.echo"
    subprocess.run(["openscad","--hardwarnings","-o",meta,"-D",'PART="metadata"',GAUGE],check=True)
    w,d,x,y,seat,growth,stack,goal,xy,regions = json.loads(meta.read_text().removeprefix("ECHO: "))
    regions_xy = [mf.CrossSection.square([x1-x0,y1-y0]).translate([x0,y0])
                  for _,x0,y0,x1,y1,_ in regions]
    footprint = mf.CrossSection.square([w,d])
    union = mf.CrossSection.batch_boolean(regions_xy,mf.OpType.Add)
    assert (footprint-union).area()+(union-footprint).area()<1e-4
    assert abs(sum(r.area() for r in regions_xy)-w*d)<1e-4
    sample_id = None
    heights = [r[-1] for r in regions]
    if sample:
        if not extent or not all(math.isfinite(n) and 0 < n <= bound for n,bound in zip(extent,(w,d))):
            raise ValueError("Expected measured upper bounds within the CAD footprint (X,Y)")
        sample_id,measurements = load_sample(sample,regions)
        heights = [m["max_height_mm"]+m["upper_error_mm"] for m in measurements.values()]
    ceilings = []
    for angle in (0,105):
        probe = work/"roof.scad"
        probe.write_text(f'use <{ENTRY}>\n$fn=36; union() {{ trial_shell("forward",{angle}); '
                         'trial_part("forward","keyboard"); trial_part("forward","backer"); }\n')
        roof = render(work,probe)
        # A single high reading can rule out this sample only on a proven flat limiting face.
        # The full XY uncertainty box must encounter that face in both lid poses.
        for sx,sy,z in WITNESS.values():
            window = mf.CrossSection.square([2*xy,2*xy]).translate([x+sx-xy,y+sy-xy])
            assert (window-roof.slice(z+.001)).area()<1e-6
            column = window.extrude(z-seat).translate([0,0,seat+.005])
            assert abs((column ^ roof).bounding_box()[2]-z)<.001
        values = []
        for name,x0,y0,x1,y1,_ in regions:
            # Expand each entire measured rectangle along both axes, including registration error.
            column = mf.Manifold.cube([x1-x0+2*xy,y1-y0+2*xy,8.3-seat-.005])
            obstruction = (column.translate([x+x0-xy,y+y0-xy,seat+.005]) ^ roof)
            if obstruction.is_empty():
                raise ValueError(f"{name}: no ceiling found")
            values.append(round(obstruction.bounding_box()[2],5))
        ceilings.append(values)
    assert np.allclose(ceilings[0],ceilings[1],atol=.0001)
    result = []
    for row, ceiling, observed in zip(regions,ceilings[0],heights):
        name, *_, limit = row
        derived = math.floor(100*(ceiling-seat-stack-goal)/growth+1e-6)/100
        if abs(derived-limit)>.00001:
            raise ValueError(f"{name}: geometry gives {derived:.2f}, drawing states {limit:.2f}")
        gap = ceiling-seat-growth*observed-stack
        result.append(dict(region=name,ceiling_z_mm=ceiling,limit_mm=limit,
                           input_upper_mm=round(observed,5),vertical_gap_mm=round(gap,5),
                           within_limit=observed<=limit+1e-9))
    out.mkdir(parents=True,exist_ok=True)
    if sample:
        report = dict(sample=sample_id,extent_upper_mm=extent,regions=result,
                      measurements=measurements,
                      status="within_model_limits" if all(r["within_limit"] for r in result)
                      else "localize_high_point_and_review")
        (out/"sample-result.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n")
        probe = work/"sample.scad"
        probe.write_text(f'use <{GAUGE}>\n' + 'envelope('+json.dumps(heights)+',true);\n')
        render(work,probe)
        shutil.copy2(work/"mesh.stl",out/"sample-upper-screened.stl")
        trial = Path(os.path.relpath(ENTRY,out)).as_posix()
        (out/"sample-assembly.scad").write_text(
            f'use <{trial}>\nANGLE=105; // [0,105]\n'
            f'module scanned() {{ translate([{x},{y},{seat}]) import("sample-upper-screened.stl"); }}\n'
            'module roof() { trial_shell("forward",ANGLE); trial_part("forward","keyboard"); '
            'trial_part("forward","backer"); }\n'
            '%roof(); color("#488b81") scanned(); color("red") intersection(){ scanned(); roof(); }\n')
        print(f"{sample_id}: {report['status']}; open {out/'sample-assembly.scad'}")
    else:
        with (out/"sample-template.csv").open("w",newline="") as handle:
            writer=csv.writer(handle,lineterminator="\n")
            writer.writerow(FIELDS)
            for r in regions:
                writer.writerow(r[:5]+[""]*(len(FIELDS)-5))
        (out/"a14-battery-inspection.svg").write_text(inspection_sheet(regions,w,d))
        print_sizes=[]
        parts=[]
        for side in ("left","right"):
            part=render(work,GAUGE,f'PART="{side}"')
            bounds=part.bounding_box()
            assert len(part.decompose())==1 and bounds[2]==0
            print_sizes.append([round(bounds[i+3]-bounds[i],3) for i in range(3)])
            shutil.copy2(work/"mesh.stl",out/f"A14-inert-gauge-{side}.stl")
            parts.append(part.translate([w/2 if side=="right" else 0,0,0]))
        assert (parts[0]^parts[1]).volume()<.001
        probe = work/"whole.scad"
        probe.write_text(f'use <{GAUGE}>\n'+ 'envelope('+json.dumps(heights)+',true);\n')
        whole = render(work,probe)
        joined = parts[0]+parts[1]
        assert (joined-whole).volume()<.01 and (whole-joined).volume()/whole.volume()<.002
        probe.write_text(f'use <{ENTRY}>\n$fn=36; for(n=["speakers","guides","service","cables","other"]) '
                         'trial_part("forward",n);')
        fixed = render(work,probe)
        for dx in (-xy,0,xy):
            for dy in (-xy,0,xy):
                assert (whole.translate([x+dx,y+dy,seat]) ^ fixed).volume()<.01
        spots = {name+"1": dict(x_mm=sx,y_mm=sy,
                                new_height_for_target_mm=(z-seat-stack-goal)/growth,
                                new_height_for_contact_mm=z-seat)
                 for name,(sx,sy,z) in WITNESS.items()}
        report = dict(status="design_limit_dummy",scale="mm",regions=result,witness_spots=spots,
                      solid_volume_cm3=round(joined.volume()/1000,3),
                      print_sizes_mm=print_sizes)
        (out/"design-limits.json").write_text(json.dumps(report,indent=2)+"\n")
    for r in result:
        print(f"{r['region']:3} ceiling {r['ceiling_z_mm']:.2f} mm, "
              f"limit {r['limit_mm']:.2f}, remaining Z {r['vertical_gap_mm']:.3f}")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    parser.add_argument("--sample",type=Path)
    parser.add_argument("--extent",type=float,nargs=2,metavar=("X_MAX_MM","Y_MAX_MM"))
    args=parser.parse_args()
    if bool(args.sample)!=bool(args.extent):
        parser.error("--sample and --extent must be supplied together")
    with TemporaryDirectory() as directory:
        rebuild(Path(directory),args.output,args.sample,args.extent)
