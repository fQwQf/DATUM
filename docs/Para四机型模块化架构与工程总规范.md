# Para 开源硬件家族 — 四机型纯粹主机 + `Para Hub` 模块化拓展坞总规范

**更新日期**：2026-12-15　**配套总规范 PDF**：[Para_Family_Engineering_and_Manufacturing_Spec.pdf](Para_Family_Engineering_and_Manufacturing_Spec.pdf)　**主 BOM 与共享零件池（CPL）**：[Para_Family_Master_BOM_and_CPL.xlsx](engineering/Para_Family_Master_BOM_and_CPL.xlsx)

## 一、统一产品命名与核心工业设计原则

1. **四款纯粹主机 + `Para Hub` 拓展坞系列**：品牌统一为 **Para**；四款核心主机正式名称严格统一为 **Para Box**（`Box/`）、**Para Book Lite**（`A14/`）、**Para Cube**（`Cube/`）与 **Para Book**（`P15/`）；低频专业工业隔离端子与带外救援 KVM 统一独立为跨全系通用的 **[Para Hub](../Hub/README.md)**（`Hub/`，含首发已完布的 **Para Hub Iso** 与规划中的 **Para Hub KVM**）。
2. **极简正面、防落灰纯平顶盖与全后置 `±0.15 mm` 阶梯止口接口**：
   - `Para Box` 与 `Para Cube` 正面、左右侧面 100% 零外露线缆；`Para Cube` 采用 `70.0 mm` 全高四面无缝一体铝筒 + 齐平内嵌磁吸防尘顶盖 + 底部 `5.0 mm` 暗影进风 + 仅背部 `360°` 闭合顶框下 28 孔内沉竖向格栅（内置 `45°` 遮光百叶）+ 齐平磁吸前盘仓门。
   - 剥离内置 7 位凤凰端子后，`Para Box` 实机缩减 **31.1% 体积**至 **`102.0 × 92.0 × 23.5 mm`**（`36W USB-C PD` 居中垂直对齐于 `HDMI 2.1` 正下方）；剥离内置第三网口 `NanoKVM` 后，`Para Cube` 回归紧凑的 **`128.0 × 128.0 × 70.0 mm`**（背面下排仅保留垂直对齐于 `DP 1.4` 正下方的单颗 `100W USB-C PD` 口，彻底打通右侧垂直冷风烟囱）。
3. **双核四壳、制程分级隔离与零胶水快修**：仅 `Para Cube` 与 `Para Book` 共用的 `70×52×1.2 mm` **[Para-Core-P1](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)** 核心卡使用 10 层 1 阶 HDI 工艺；其余主板、电源背板与 `Para Hub Iso` 全部采用常规 2L / 4L / 6L 标准通孔工艺（零树脂塞孔 VIPPO）。

![Para 四机型成本阶梯与NRE回本点](images/family_4model_cost_chart.png)

## 二、全家族 12 块 `0 ERC / 0 DRC` 核心 PCB 工程索引

### A. 100% 真实芯片焊盘实机投产级 PCBA（可直接上传嘉立创打样 + SMT 贴片）

| 产品 / 模块 | KiCad 9 工程入口 | 紧凑板框与制程 | ERC / DRC / 未连 | 嘉立创直传 Gerber 包 |
| :--- | :--- | :--- | :---: | :--- |
| **Para Box 紧凑 0ms UPS 电源板** | [Para_Box_UPS_Power_4L](../Box/pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pro) | `90×27×1.2 mm` 4L（缩减 29%） | `0 / 0 / 0` | [Gerber ZIP](../Box/pcb/ups-power/Para_Box_UPS_Power_4L_JLCPCB_Direct_Upload.zip) |
| **Para Cube 紧凑 100W PD 双盘背板** | [Para_Cube_Power_SATA_Backplane_4L](../Cube/pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro) | `104×50×1.6 mm` 4L 免 VIPPO（缩减 20%） | `0 / 0 / 0` | [Gerber ZIP](../Cube/pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L_JLCPCB_Direct_Upload.zip) |
| **Para Hub Iso 2.5kV 隔离三总线坞** | [Para_Hub_Iso_2L](../Hub/pcb/hub-iso/Para_Hub_Iso_2L.kicad_pro) | `52.4×28.6×1.0 mm` 双面 2L（强制 7.0mm 无铜沟槽） | `0 / 0 / 0` | [Gerber ZIP](../Hub/pcb/hub-iso/Para_Hub_Iso_2L_JLCPCB_Direct_Upload.zip) |

### B. 千台量产（MP）模块化架构与板框拓扑基准板（9 块，`0 ERC / 0 DRC`）

| 统一产品名 / 模块 | KiCad 9 工程入口 | 板框与目标制程 | ERC / DRC / 未连 | 板框/检具 Gerber 包 |
| :--- | :--- | :--- | :---: | :--- |
| **Para Cube & Para Book 共享核** | [Para_Core_P1_CD8180_HDI](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) | `70×52×1.2 mm` 10L 1阶HDI | `0 / 0 / 0` | [Gerber ZIP](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI_JLCPCB_Direct_Upload.zip) |
| **双笔记本共享快拆 C 口板** | [Para_Shared_USBC_Service_2L](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro) | `28×16×1.2 mm` 2L 通孔 | `0 / 0 / 0` | [Gerber ZIP](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L_JLCPCB_Direct_Upload.zip) |
| **Para Box MP 一体主板** | [Para_Box_Unified_Host_6L](../Box/pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro) | `98×68×1.2 mm` 6L 进≤100mm特价线 | `0 / 0 / 0` | [Gerber ZIP](../Box/pcb/unified-host/Para_Box_Unified_Host_6L_JLCPCB_Direct_Upload.zip) |
| **Para Box 可选板内卡槽基准** | [Para_Box_Field_Cartridge_2L](../Box/pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro) | `62×18×1.2 mm` 2L 7mm无铜沟槽 | `0 / 0 / 0` | [Gerber ZIP](../Box/pcb/field-cartridge/Para_Box_Field_Cartridge_2L_JLCPCB_Direct_Upload.zip) |
| **Para Cube MP 正交背板基准** | [Para_Cube_Unified_Backplane_4L](../Cube/pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro) | `112×54×1.6 mm` 4L 免VIPPO | `0 / 0 / 0` | [Gerber ZIP](../Cube/pcb/unified-backplane/Para_Cube_Unified_Backplane_4L_JLCPCB_Direct_Upload.zip) |
| **Para Cube 计算扩展载板** | [Para_Cube_Compute_Deck_4L](../Cube/pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro) | `120×120×1.6 mm` 4L Nano-ITX | `0 / 0 / 0` | [Gerber ZIP](../Cube/pcb/compute-deck/Para_Cube_Compute_Deck_4L_JLCPCB_Direct_Upload.zip) |
| **Para Book Lite 倒装计算子卡** | [Para_A14_Core_Subcard_6L](../A14/pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro) | `62×45×0.8 mm` 实铣19.05×22.85窗 | `0 / 0 / 0` | [Gerber ZIP](../A14/pcb/core-subcard/Para_A14_Core_Subcard_6L_JLCPCB_Direct_Upload.zip) |
| **Para Book Lite 4L 通孔短主板** | [Para_A14_Perimeter_Host_4L](../A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro) | `220×60×1.0 mm` 4L 通孔短板 | `0 / 0 / 0` | [Gerber ZIP](../A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L_JLCPCB_Direct_Upload.zip) |
| **Para Book T 型 6L 通孔母板** | [Para_P15_Perimeter_Host_6L](../P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro) | `240×92×1.2 mm` 6L T型标准通孔 | `0 / 0 / 0` | [Gerber ZIP](../P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L_JLCPCB_Direct_Upload.zip) |

## 三、水密三维 CAD 总装入口

- **Para Box（`102 × 92 × 23.5 mm` 实机版）**：[Box/cad/Para_Box_R3572A_Assembly.scad](../Box/cad/Para_Box_R3572A_Assembly.scad) · [1:1 端盖 DXF](../Box/cad/Para_Box_R3572A_EndCaps_1to1.dxf)
- **Para Cube（`128 × 128 × 70 mm` 实机版）**：[Cube/cad/Para_Cube_O6N_Assembly.scad](../Cube/cad/Para_Cube_O6N_Assembly.scad) · [1:1 顶底板 DXF](../Cube/cad/Para_Cube_O6N_Plates_1to1.dxf)
- **Para Hub Iso（`90 × 46 × 15.5 mm` USB-C 隔离坞）**：[Hub/cad/Para_Hub_Iso_Assembly.scad](../Hub/cad/Para_Hub_Iso_Assembly.scad) · [1:1 端盖 DXF](../Hub/cad/Para_Hub_Iso_EndCaps_1to1.dxf)
- **Para Book Lite（`308 × 218 × 11.8→10.4 mm`）**：[A14/cad/Para_Book_Lite_Modular.scad](../A14/cad/Para_Book_Lite_Modular.scad)
- **Para Book（`348 × 238 × 16.8 mm`）**：[P15/cad/Para_Book_Modular.scad](../P15/cad/Para_Book_Modular.scad)
