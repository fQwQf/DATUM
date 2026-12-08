# DATUM P15 / A14 EVT-1 硬件工程包（CAD & PCB）

本压缩包包含 DATUM 系列工具型笔记本（以全能版 DATUM P15 为基准，OpenSCAD 支持一键切换至轻薄版 DATUM A14）的 EVT 阶段外壳 CAD 模型、2D 工程蓝图及 KiCad PCB 架构源文件。

## 目录结构

- `cad/DATUM_P15_Enclosure.scad` — 参数化 OpenSCAD 3D 源码（支持切换 `MODEL = "P15"` / `"A14"`，含 CNC 物理隐私拨片槽位、外露倒角转轴、6× Torx T5 螺丝柱与全端口开孔）。
- `cad/DATUM_P15_Bottom_Chassis.stl` — DATUM P15 CNC 底座与 C 面框架 3D 二进制网格（单位: mm，可直接导入 FreeCAD / Fusion 360 / Blender / 切片软件）。
- `cad/DATUM_P15_Top_Lid_Hinge.stl` — DATUM P15 无 Logo 顶盖与外露倒角金属转轴 3D 网格。
- `cad/DATUM_P15_Mechanical_Drawing.dxf` — AutoCAD R12 2D 工程图（C 面俯视、D 面快拆视图、左右接口剖面图），兼容 AutoCAD / LibreCAD / FreeCAD。
- `pcb/DATUM_P15_Mainboard.kicad_pcb` — KiCad 7/8 兼容的 10 层 HDI 主板布局源文件（268.0 × 112.0 mm，含 SoC、8 相 VRM、LPCAMM2、双 M.2 2280、Wi-Fi 7、硬件隐私断电接口、双风扇避让区与关键总线规划）。
- `pcb/DATUM_P15_IO_Left_Daughterboard.kicad_pcb` — 左侧可替换 IO 子板（2× USB4 + HDMI 2.1 + USB-A，6 层）。
- `pcb/DATUM_P15_IO_Right_Daughterboard.kicad_pcb` — 右侧可替换 IO 子板（1× USB4 + USB-A + SD UHS-II + 3.5mm，6 层）。
- `drawings/DATUM_P15_CAD_Orthographic_Blueprint.png` — 300 DPI 外壳正交三视图与 3D 等轴测工程蓝图。
- `drawings/DATUM_P15_PCB_Layout_Stackup.png` — 300 DPI 主板/IO 子板平面架构与 10 层 PCB 叠层图。

## 工程阶段说明

本套图纸为 **EVT 架构与机械/电气定位基准（Floorplan & Envelope）**。进入 DVT/量产前，需结合所选芯片平台（Intel/AMD/ARM）的 NDA 参考原理图完成完整细粒度原理图展开、SI/PI 高速差分仿真与模具 DFM 拔模评审。
