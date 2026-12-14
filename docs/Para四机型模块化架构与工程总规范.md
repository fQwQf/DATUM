# Para 开源硬件家族 — 四机型模块化架构、制程分级与工程成熟度总规范

**更新日期**：2026-12-14　**配套总规范 PDF**：[Para_Family_Engineering_and_Manufacturing_Spec.pdf](Para_Family_Engineering_and_Manufacturing_Spec.pdf)　**主 BOM 与共享零件池（CPL）**：[Para_Family_Master_BOM_and_CPL.xlsx](engineering/Para_Family_Master_BOM_and_CPL.xlsx)

## 一、统一产品命名与核心工程原则

1. **统一品牌与四款产品名**：品牌统一为 **Para**；四款产品正式名称严格统一为 **Para Box**（`Box/`）、**Para Book Lite**（`A14/`）、**Para Cube**（`Cube/`）与 **Para Book**（`P15/`）。
2. **双核四壳与制程分级隔离**：高能效端采用 `RK3572 / RK3588`，工作站/桌面端采用 `CIX P1 CD8180`。仅 `Para Cube` 与 `Para Book` 共用的 `70×52×1.2 mm` **[Para-Core-P1](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)** 核心卡（`36.4 cm²`）使用 10 层 1 阶 HDI 沉金工艺（砍掉 `Para Book` 原主板 **88.3%** 的 10L 盲埋孔面积并取代高价稀缺的 `LPCAMM2`）；其余 8 块主板与子卡一律采用普通 2L / 4L / 6L 标准通孔工艺（零树脂塞孔 VIPPO）。
3. **单工具 3 分钟零胶水快修**：全系外壳防丢螺钉统一为 **Torx T5**，内腔紧固件统一为 **M2×4 mm**；全系电池采用机械螺钉耳或独立抽拉底舱固定（严禁结构胶粘死）；**Para Book Lite** 与 **Para Book** 左右共 4 处高频插拔 Type-C 口统一采用 ¥12 独立快拆小板 **[Para-USBC-Service](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)**。

![Para 四机型成本阶梯与NRE回本点](images/family_4model_cost_chart.png)

## 二、全家族 9 块模块化架构 PCB 索引（0 ERC / 0 DRC 拓扑与板框基准）

> **工程颗粒度声明**：下表 9 块板卡采用**总线归并代表封装（Bus-Abstracted Architectural Footprints）**通过 KiCad 9 `0 ERC / 0 DRC` 校验，用于锁定四机分板板框、安装孔位、铣空避让窗、隔离沟槽与跨板连接器拓扑。**首轮台架带电验证请先投产各机型目录下已完成的 7 款真实芯片焊盘级分立试板**；闭壳整机投板前需将真实芯片全引脚焊盘合入下表板框。

| 统一产品名 / 模块 | KiCad 9 工程入口 | 板框与目标制程 | ERC / DRC / 未连 | 板框/检具 Gerber 包 |
| :--- | :--- | :--- | :---: | :--- |
| **Para Cube & Para Book 共享核** | [Para_Core_P1_CD8180_HDI](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) | `70×52×1.2 mm` 10L 1阶HDI | `0 / 0 / 0` | [Gerber ZIP](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI_JLCPCB_Direct_Upload.zip) |
| **双笔记本共享快拆 C 口板** | [Para_Shared_USBC_Service_2L](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro) | `28×16×1.2 mm` 2L 通孔 | `0 / 0 / 0` | [Gerber ZIP](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L_JLCPCB_Direct_Upload.zip) |
| **Para Box 一体主板** | [Para_Box_Unified_Host_6L](../Box/pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro) | `98×68×1.2 mm` 6L 进≤100mm特价线 | `0 / 0 / 0` | [Gerber ZIP](../Box/pcb/unified-host/Para_Box_Unified_Host_6L_JLCPCB_Direct_Upload.zip) |
| **Para Box 隔离总线插卡** | [Para_Box_Field_Cartridge_2L](../Box/pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro) | `62×18×1.2 mm` 2L 7mm无铜沟槽 | `0 / 0 / 0` | [Gerber ZIP](../Box/pcb/field-cartridge/Para_Box_Field_Cartridge_2L_JLCPCB_Direct_Upload.zip) |
| **Para Cube 六合一正交背板** | [Para_Cube_Unified_Backplane_4L](../Cube/pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro) | `112×54×1.6 mm` 4L 免VIPPO | `0 / 0 / 0` | [Gerber ZIP](../Cube/pcb/unified-backplane/Para_Cube_Unified_Backplane_4L_JLCPCB_Direct_Upload.zip) |
| **Para Cube 计算扩展载板** | [Para_Cube_Compute_Deck_4L](../Cube/pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro) | `120×120×1.6 mm` 4L Nano-ITX | `0 / 0 / 0` | [Gerber ZIP](../Cube/pcb/compute-deck/Para_Cube_Compute_Deck_4L_JLCPCB_Direct_Upload.zip) |
| **Para Book Lite 倒装计算子卡** | [Para_A14_Core_Subcard_6L](../A14/pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro) | `62×45×0.8 mm` 实铣19.05×22.85窗 | `0 / 0 / 0` | [Gerber ZIP](../A14/pcb/core-subcard/Para_A14_Core_Subcard_6L_JLCPCB_Direct_Upload.zip) |
| **Para Book Lite 4L 通孔短主板** | [Para_A14_Perimeter_Host_4L](../A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro) | `220×60×1.0 mm` 4L 通孔短板 | `0 / 0 / 0` | [Gerber ZIP](../A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L_JLCPCB_Direct_Upload.zip) |
| **Para Book T 型 6L 通孔母板** | [Para_P15_Perimeter_Host_6L](../P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro) | `240×92×1.2 mm` 6L T型标准通孔 | `0 / 0 / 0` | [Gerber ZIP](../P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L_JLCPCB_Direct_Upload.zip) |

## 三、四机型水密三维 CAD 与分板拓扑预览

### 1. Para Box（目录 `Box/`，`105 × 76 × 15.5 mm`）
- OpenSCAD 源码：[Box/cad/Para_Box_Modular.scad](../Box/cad/Para_Box_Modular.scad) · 1:1 端盖公差 DXF：[Para_Box_CNC_EndCaps_1to1_Toleranced.dxf](../Box/cad/Para_Box_CNC_EndCaps_1to1_Toleranced.dxf)
![Para Box CAD](images/box_modular_3d_overview.png)
![Para Box PCB](images/box_modular_pcb_plots.png)

### 2. Para Cube（目录 `Cube/`，`128 × 128 × 64 mm`）
- OpenSCAD 源码：[Cube/cad/Para_Cube_Modular.scad](../Cube/cad/Para_Cube_Modular.scad) · 1:1 烟囱型材 DXF：[Para_Cube_128x128_Chimney_and_Lid_1to1.dxf](../Cube/cad/Para_Cube_128x128_Chimney_and_Lid_1to1.dxf)
![Para Cube CAD](images/cube_modular_3d_overview.png)
![Para Cube PCB](images/cube_modular_pcb_plots.png)

### 3. Para Book Lite（目录 `A14/`，`308 × 218 × 11.8→10.4 mm`）
- OpenSCAD 源码：[A14/cad/Para_Book_Lite_Modular.scad](../A14/cad/Para_Book_Lite_Modular.scad) · 1:1 包络 DXF：[Para_A14_308x218_6Screw_T5_Envelope_1to1.dxf](../A14/cad/Para_A14_308x218_6Screw_T5_Envelope_1to1.dxf)
![Para Book Lite CAD](images/a14_3d_overview.png)
![Para Book Lite PCB](images/a14_pcb_plots.png)

### 4. Para Book（目录 `P15/`，`348 × 238 × 16.8 mm`）
- OpenSCAD 源码：[P15/cad/Para_Book_Modular.scad](../P15/cad/Para_Book_Modular.scad) · 1:1 防压屏顶盖 DXF：[Para_P15_348x238_NY1_0p35mm_Relief_1to1.dxf](../P15/cad/Para_P15_348x238_NY1_0p35mm_Relief_1to1.dxf)
![Para Book CAD](images/p15_3d_overview.png)
![Para Book PCB](images/p15_pcb_plots.png)
