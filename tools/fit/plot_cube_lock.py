"""Plot the actual Cube keeper and cam at the locked and released angles."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory

from matplotlib import pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.path import Path as PlotPath
from matplotlib.patches import PathPatch
import numpy as np

from check_internals import ROOT, render


def section(ax, body, color):
    loops = body.rotate([90,0,0]).slice(6.15).to_polygons()
    polygons = [PlotPath(np.concatenate([loop,loop[:1]]),
                         [PlotPath.MOVETO]+[PlotPath.LINETO]*(len(loop)-1)+[PlotPath.CLOSEPOLY])
                for loop in loops]
    if polygons:
        ax.add_patch(PathPatch(PlotPath.make_compound_path(*polygons),
                               facecolor=color,edgecolor="#39444a",lw=.55))


def plot(dest):
    font = FontProperties(family="Noto Sans CJK JP")
    entry = ROOT/"Cube/cad/Para_Cube_Base.scad"
    with TemporaryDirectory() as directory:
        work = Path(directory)
        fixed = render(work,entry,'PART="keepers"')+render(work,entry,'PART="shell"')
        pivot = render(work,entry,'PART="sled"').translate([40.6-72.15/2,.2,14.95])
        axle = render(work,entry,'PART="axles"')
        fig,axes = plt.subplots(1,2,figsize=(8.8,4.2),layout="constrained")
        for ax,angle,title in zip(axes,(0,90),("锁止 · 锁钩进入承座","退出 · 旋至止挡后向前拉")):
            rotor = render(work,entry,'PART="locks"',f'LOCK_ANGLE={angle}')
            # The y=6.15 cross-section maps (x,z) to (x,-z).
            for body,color in [(fixed,"#a5b7bc"),(pivot,"#7d8d93"),(rotor,"#d89551"),(axle,"#69787c")]:
                section(ax,body,color)
            ax.set_xlim(21.3,59.9)
            ax.set_ylim(-5.8,-32.8)
            ax.set_aspect("equal")
            ax.set_title(title,fontproperties=font)
            ax.set_xlabel("X / mm")
            ax.set_yticks([-10,-15,-20,-25,-30],labels=["10","15","20","25","30"])
            ax.set_ylabel("Z / mm")
            ax.grid(alpha=.13)
        fig.suptitle("Cube 双 SATA 抽屉  |  前端锁扣 CAD 剖面",fontproperties=font,fontsize=15)
        fig.savefig(dest,dpi=155)
        plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output",type=Path)
    plot(parser.parse_args().output)
