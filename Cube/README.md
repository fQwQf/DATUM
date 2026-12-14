# Para Cube（工程目录 `Cube/`）

静音全闪（4× M.2 2280 NVMe）+ 双 2.5" SATA3 桌面混合 NAS 与个人开发节点，与 **Para Book** 共享 **此芯 P1（CD8180）** 与标准 UEFI 固件生态。

## 一、定型架构与尺寸（`128 × 128 × 64 mm` 正交零线束铝型材烟囱版）

- **结构与快拆**：贴合 `120×120 mm` Nano-ITX 与 `12015` 静音大扇，桌面占地较早期 `156×156 mm` 方案缩减 **33%**（体积缩减 37%）；顶部磁吸悬浮铝盖 1 秒免工具掀开更换 4 条 M.2 NVMe；下层左置双层 HP MJF PA12 免工具 2.5" 抽屉，右置垂直正交背板与冷风旁路直吹风道（另备 `H = 75.0 mm` 参数化高桶 STL 兼容 15 mm 厚企业级 HDD）。
  - CAD 与图纸：[`cad/Para_Cube_Modular.scad`](cad/Para_Cube_Modular.scad) · [`1:1 烟囱与顶盖 DXF`](cad/Para_Cube_128x128_Chimney_and_Lid_1to1.dxf) · [`水密 STL`](cad/stl)
- **7 板合 2 正交双板架构拓扑（全程免 10L 大主板、免 VIPPO 塞孔）**：
  - 4 层免 VIPPO 六合一正交背板（`112.0 × 54.0 × 1.60 mm`，整合 100 W PD、5V/12V 降压、双仓 `TPS25940L` eFuse、板载 `ASM1166` SATA3、13 mm 层距双 `XUTS-2218` 母座与可拔插 `SG2002` 开源 BMC 槽）：[`pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro`](pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro)
  - 4 层 Nano-ITX 计算与四路 M.2 扩展层（`120.0 × 120.0 × 1.60 mm`，实验期直接承载无壳 `Orion O6N`，量产期换插共享核心卡 [`Para-Core-P1`](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)）：[`pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro`](pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro)
  - 电源树与目标 BOM：[`BOM_PowerTree.md`](BOM_PowerTree.md) · [`全家族四梯度主 BOM Excel`](../docs/engineering/Para_Family_Master_BOM_and_CPL.xlsx)

## 二、可立即外发打样的真实引脚级分立试板（EVT-0 台架级）

- **单仓低阻 eFuse 保护与 1 kΩ 关断泄放板（已完布 0-DRC）**：[`pcb/sata-bay/Cube-SATA-bay.kicad_pro`](pcb/sata-bay/Cube-SATA-bay.kicad_pro)（详见[`cube-bay-power.md`](../docs/engineering/cube-bay-power.md)）
- **双盘 5 V 独立限流供电台架板**：[`pcb/sata-power/Cube-SATA-5V.kicad_pro`](pcb/sata-power/Cube-SATA-5V.kicad_pro)（详见[`cube-sata-power.md`](../docs/engineering/cube-sata-power.md)）
- **20 V 转 5.08 V 双盘起转上游共轨原理图**：[`pcb/5v-buck/Cube-5V-buck.kicad_pro`](pcb/5v-buck/Cube-5V-buck.kicad_pro)（详见[`cube-spinup.md`](../docs/engineering/cube-spinup.md)）
- **国产 22 针 SATA 背板母座机械配合试板**：[`pcb/sata-fit/Cube-SATA-fit.kicad_pro`](pcb/sata-fit/Cube-SATA-fit.kicad_pro)（详见[`cube-sata.md`](../docs/engineering/cube-sata.md)）

## 三、低批量可组装运行实机包（EVT-1 Turnkey Production，100% 真实芯片焊盘 0-DRC）

针对 1–25 台低批量直接发厂生产、收到即可组装开机的需求，已完成基于现货 **`Radxa Orion O6N`（32GB Nano-ITX，精确提取瑞莎官方 `v1.11` DXF 五颗非对称 M3 孔位）** + 全真实引脚 4 层正交背板的完整交付工程：
- **总装与上电 SOP**：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md) · [专项总装手册 PDF](../docs/Para_Box_and_Cube_Manufacturing_and_Assembly_Manual.pdf) · [采购与立创 SMT BOM 表](../docs/engineering/Para_Box_and_Cube_Production_BOM_and_Procurement.xlsx)
- **100W PD + 12.06V/5.081V + 双错峰 eFuse 双 22P SATA 正交背板（`112×58×1.6 mm` 4L 免 VIPPO，73 颗真实元件 / 324 焊盘全连通 0-DRC）**：[`pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro`](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro) · [嘉立创直传 Gerber 包](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L_JLCPCB_Direct_Upload.zip)
- **对齐 Orion O6N 官方五孔与 15mm 厚企业盘的精密外壳/PA12 抽屉**：[`cad/Para_Cube_O6N_Assembly.scad`](cad/Para_Cube_O6N_Assembly.scad) · [`1:1 顶底板 DXF`](cad/Para_Cube_O6N_Plates_1to1.dxf) · [`水密 STL`](cad/stl)
