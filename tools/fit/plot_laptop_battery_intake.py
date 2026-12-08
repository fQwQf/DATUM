"""Generate a two-page A3, true-scale incoming-inspection overlay (assembly mm)."""
import argparse
import ast
from pathlib import Path
from subprocess import run
from tempfile import TemporaryDirectory

import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Rectangle

ROOT=Path(__file__).resolve().parents[2]
FONT=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
GRAY="#52606a"
GREEN="#247963"
BLUE="#166a89"
ORANGE="#a44e21"


def export(dest):
    if FONT.is_file():
        font_manager.fontManager.addfont(str(FONT))
    plt.rcParams.update({"font.family":["Noto Sans CJK JP","DejaVu Sans"],"axes.unicode_minus":False})
    with PdfPages(dest) as pdf, TemporaryDirectory() as tmp:
        for lite in (True, False):
            fig=plt.figure(figsize=(420/25.4,297/25.4))
            ax=fig.add_axes([0,0,1,1],xlim=(0,420),ylim=(0,297),aspect="equal")
            ax.axis("off")
            x0, y0 = (86,84) if lite else (63,84)
            w,d=(248.031,99.695) if lite else (295.021,101.981)
            ax.text(20,275,"A14   /   CS-THM240HB.2" if lite else "P15   /   CS-MSZ160NB",size=22,weight="bold")
            ax.text(20,264,"原线束与板端位置核对     ·     A3 横向，按 100% 打印；先量横、纵校尺。",size=12)
            def rect(x,y,width,height,ec,style="-",fill="none"):
                ax.add_patch(Rectangle((x,y),width,height,ec=ec,fc=fill,linestyle=style,lw=1))
            rect(x0,y0,w,d,GRAY,"--")
            ax.text(x0,y0-7,"前缘基准（朝使用者）",color=GRAY)
            model_x,model_y=((308-w)/2,3.2) if lite else ((348-w)/2,4)
            def m(x,y):
                return x0+x-model_x,y0+y-model_y
            if lite:
                def photo(x,y):
                    return x0+(x-54)*248/1485,y0+(1128-y)*248/1485
                poly=[(800,532),(813,501),(833,480),(949,449),(1090,430),(1274,410),(1315,399),(1344,385)]
                px,py=photo(1286,385)
                rect(px,py,112*248/1485,28*248/1485,ORANGE)
                source=Path(tmp)/"lead.scad"
                source.write_text(f'use <{ROOT/"A14/cad/A14-lemur-fit.scad"}>\necho(lead_path(pack_y("forward")+pack_d(),0));')
                log=run(["openscad","-o",str(Path(tmp)/"lead.csg"),str(source)],capture_output=True,text=True,check=True)
                path=ast.literal_eval(next(line[6:] for line in log.stderr.splitlines() if line.startswith("ECHO: ")))
                ax.plot(*zip(*(m(x,y) for x,y in path)),lw=3.1,color=GREEN)
                rect(*m(143.5,137),21,5,GREEN)
                socket=(142.5,142,23,6)
                ax.text(x0+15,y0+39,"目录整包包络    248.03 × 99.70 mm",size=13,color=GRAY)
                lines=["长边出线。对照来样记录包根到插头入线端的自由长度、线束宽厚、允许弯曲半径及拔出方向。",
                       "核对九个触点和防呆特征。照片中的线色仅供来料比对，端子编号和功能须由配对资料确认。",
                       "原键盘下 14.4 mm 区域与触控板补强区另用 A14 分区高度检验图；本页只用于平面定位。"]
            else:
                def photo(x,y):
                    return x0+(x-38)*294.894/1522,y0+(1039-y)*294.894/1522
                px,py=photo(38,999)
                rect(px,py,w,430*294.894/1522,ORANGE,":")
                poly=[(796,569),(798,551),(885,543),(962,540),(1016,524)]
                px,py=photo(961,524)
                rect(px,py,111*294.894/1522,36*294.894/1522,ORANGE)
                for x,y in [(122,540),(1477,540),(82,1022),(111,1022),(1483,1022),(1515,1022)]:
                    sx,sy=photo(x,y)
                    ax.plot(sx,sy,marker="+",ms=7,color=ORANGE)
                for x in (37.5,299.0): rect(*m(x,106.7),13,1,GREEN,fill=GREEN)
                socket=(203.5,109,25,8)
                rect(*m(231,114),22,26,GRAY,":")
                ax.text(*m(232,142),"右 SSD",size=9,color=GRAY)
                ax.text(x0+65,y0+48,"目录整包包络    295.02 × 101.98 mm",size=13,color=GRAY)
                lines=["橙色十字是照片可辨的六个孔位；用于比对和记录偏差。样件未验证前请勿据图钻孔。",
                       "记录四个支耳的厚度、孔和包边的真实位置，量插头宽厚、插入深度及线束是否可以无拉力入座。",
                       "实测触控板补强和受压挠度，含寿命预算后仍需保留至少 0.50 mm 电池净空。"]
            ax.plot(*zip(*(photo(x,y) for x,y in poly)),color=ORANGE,lw=1.7,ls="--")
            sx,sy=m(*socket[:2]);rect(sx,sy,*socket[2:],BLUE,fill="#dcecf0")
            ax.text(sx+socket[2]/2,sy+socket[3]+2,"板端预留",ha="center",size=9,color=BLUE)
            ax.text(20,248,"灰虚线为保守包络，橙色按商品正面照与目录宽度估算，蓝框为 CAD 母座预留。" + (" 绿色为 A14 改排线束。" if lite else " 绿色为 P15 后止挡。"),size=11)
            for j,line in enumerate(lines): ax.text(20,66-j*7,line,size=10)
            ax.text(20,36,"来料标签及批次 ___________________    日期 ______________    实测结论 __________________________________",size=11)
            ax.plot([24,124],[19,19],color="black",lw=1)
            ax.vlines([24,124],17,21,colors="black",lw=1)
            ax.text(74,21,"100 mm",ha="center",size=9)
            ax.plot([398,398],[85,185],color="black",lw=1)
            ax.hlines([85,185],396,400,colors="black",lw=1)
            ax.text(400,135,"100 mm",rotation=90,va="center",size=9)
            pdf.savefig(fig);plt.close(fig)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    export(parser.parse_args().output)
