# Para 家族跨机型共享硬件与参数化结构库（`shared/`）

本目录集中管理四款机型（**Para Book Lite**、**Para Book**、**Para Cube**、**Para Box**）共用的硬件板卡与 OpenSCAD 机械基准库：

## 1. 跨机型共享板卡（`shared/pcb/`）
- **[`pcb/para-core-p1/`](pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) — `Para-Core-P1` 计算核心卡（`70 × 52 × 1.2 mm`）**：**Para Cube** 与 **Para Book** 100% 通用的 `CD8180 + LPDDR5-6000 + 8 相 VRM + UEFI NOR` 10 层 1 阶 HDI 核心卡架构工程（注：当前为总线归并级 0-DRC 板框与接口定义，量产投板前需导入此芯原厂 NDA 完整球位图完成高速 SI 等长扇出）。
- **[`pcb/quickswap-usbc/`](pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro) — `Para-USBC-Service` 快拆接口板（`28 × 16 × 1.2 mm`）**：**Para Book Lite** 与 **Para Book** 左右两侧共 4 处通用的 2 层快拆 USB4 / 100 W PD 接口小板。

## 2. 跨机型共享三维 CAD 参数库（`shared/cad/`）
- [`cad/Para_common.scad`](cad/Para_common.scad)：`#23262A` 外观圆角、微楔形底壳切角与 `Mark #1` 黄金比例双线基准槽公共模块（保持原文件名以兼容全部自动化几何回归脚本）。
- [`cad/cover-fasteners.scad`](cad/cover-fasteners.scad) & [`cad/laptop-mounts.scad`](cad/laptop-mounts.scad)：6 颗防丢 `Torx T5` 底盖紧固与 `M2` 支座剖面库。
- [`cad/board-mounts.scad`](cad/board-mounts.scad) & [`cad/board-fit-stand.scad`](cad/board-fit-stand.scad)：四机型主板安装孔坐标与无电试装四脚工装。
- [`cad/laptop-panel-fit.scad`](cad/laptop-panel-fit.scad) & [`cad/future-battery.scad`](cad/future-battery.scad)：笔记本屏仓公差与未来定制矩形电池包预留空间库。
