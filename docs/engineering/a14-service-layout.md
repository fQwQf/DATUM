# A14 平底版电池舱与底部维修布局

2026-12-09。保留 308 × 218 mm 平面轮廓、上一版平底外表面、键盘位置和原键程。把两只 19 × 76 × 4.4 mm 扬声器从前部移到短主板左右，电池独占前舱。现阶段选这条路线，是因为大容量包受限于键盘和触控板下的高度，缩小外壳平面只会减小选包与维修空间。[当前 CAD](../../A14/cad/internal-assembly.scad)

![同一外壳中扬声器前置与后置的 CAD 投影，及大容量包的两处厚度冲突](a14-service-layout.png)

## 三款现货在同一副壳中的结果

单位为 mm。键盘重叠是平面深度，包含每侧 0.10 的位置公差。两列净隙均为竖直距离，正数表示剩余，负数表示干涉。筛选用目录取整上限，再加 10% 厚度增长假设、0.20 装配预算，目标是仍余 0.50。此为工程试排，寿命末期厚度须由电池供应商确认。

| 替换包 | Wh / V | 单件参考 | 包后缘至主板 | 键盘重叠 | 触控板下筛选净隙 | 全包最小筛选净隙 |
|---|---:|---:|---:|---:|---:|---:|
| Lemur CS-THM240HB.2 | 71.61 / 7.70 | ¥409.68 | 35.105 | 14.495 | −0.132 | −1.432 |
| ThinkBook CS-LVK210NB.1 | 73.32 / 15.60 | ¥570.50 | 49.075 | 0.525 | −0.132 | −1.432 |
| ASUS CS-AUX360NB | 55.44 / 11.55 | ¥386.99 | 13.773 | 34.573 | +1.824 | +0.524 |

Lemur 继续优先核实。ThinkBook 包的目录长、深、厚为 235.20 × 85.60 × 5.33 mm，比 Lemur 少覆盖约 14 mm 键盘，单包贵约 ¥161。目录和照片只能确定整体包络。按原键程，要保留 0.50 mm 净隙，压入键盘下的条带与触控板补强件下的局部新包高度须分别不超过 **3.70 和 4.88 mm**（以实际支承面为基准）。两处高度都需要带基准的尺寸图或同款实测。ThinkBook 原机规格为 74 Wh，此处采用替换包铭牌 73.32 Wh。[ThinkBook 替换包](https://batteryclerk.com/products/lenovo-21kr000ajp-21kr000bjp-21kr000cjp-21kr000djp-21kr000ejp-21kr000fjp-21kr000gjp-21kr000hjp-21kr000jjp-21kr-laptop-and-notebook-replacement-battery) · [联想 PSREF](https://psref.lenovo.com/syspool/Sys/PDF/ThinkBook/ThinkBook_13x_G4_IMH/ThinkBook_13x_G4_IMH_Spec.pdf) · [Lemur 尺寸依据](a14-lemur-fit.md)

ASUS 后备包向前移动 12.85 mm，包后缘与主板的间距从 0.923 增至 13.773 mm。最小净隙仅比目标多 0.024 mm，足以作为首件机械试装的起点。三款包额定电压、线束和充电条件各异，选择具体料号后再落实电源接口。价格是境外单件零售参考价按 1 元兑 0.14985 美元换算，国内同版现货和含税到手价待核。[参考价及采购路径](pilot-bom.csv) · [汇率口径](china-pilot.md)

## 如何拆与如何验

从底部取下六颗 T5 底盖螺钉，先断开电池。CAD 给插头保留直线拔出行程，给电池后缘留出抓取空间。按 ASUS 筛选包络，电池能沿底部方向移出，主板、散热片和左右扬声器可留在机内。每只扬声器有独立插接空间和两颗 M2 安装螺钉，取下单侧模组时电池可留在原位。

扬声器模型包含音腔占位、安装耳与紧固件。出音密封、声压、实物尺寸仍需样件验证。电池安装耳、固定件、原厂尾线方向和触控板按压力下的挠度也待实物确认，图中拆出路径按电池包体检查。现有验证涵盖底部取件路径、主板与扬声器位置、开合盖两端和对上一版平底外壳的实体差分。[来料测点](a14-pack-inspection.md) · [检查脚本](../../tools/fit/check_a14_service_layout.py)

在仓库根目录打开 CAD，选择 PACK 为 lemur、thinkbook 或 asus。VIEW 选 layout 查看内部，service 查看去底盖总装，assembly 查看整机。可用下列命令重建试排结果和预览网格。

```sh
build/step-env/bin/python tools/fit/check_a14_service_layout.py build/evt/a14-service-layout
openscad --hardwarnings --export-format binstl -D 'PACK="asus"' -D 'VIEW="layout"' -o /tmp/A14-layout.stl A14/cad/internal-assembly.scad
```
