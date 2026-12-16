# Para Box（工程目录 `Box/`）

面向桌面与随身携行的极简双千兆 Linux 边缘节点 / 软路由工具盒，锁定 **Rockchip RK3572**（1 W 典型 / 3.5 W 峰值纯被动散热）、双原生千兆 RJ45、M.2 2280 NVMe 与内置 **15.02 Wh 零毫秒硬件级锂电 UPS**。原内置 7 位工业凤凰端子已外置为全系通用的 **[`Para Hub Iso`](../Hub/README.md)**，同时仓库完整提供**「单台现货核心板立即可装实机包」**与**「与 [`Para Card`](../Card/README.md) 100% 共享自研计算核心的超薄载板量产包」**双轨工程资产。

![Para Box 17.5mm 自研超薄版与 23.5mm 现货版 1:1 CAD 光追渲染图](../docs/renders/Para_Box_DualSKU_Cycles_Render.png)
> *Para Box 双形态 1:1 渲染：左侧为 17.5mm 自研超薄版（102 × 88 × 17.5 mm，正面电源键与双状态灯 + 顶面左上 Mark #1 徽标），中部为 23.5mm 现货实机版后置纯单排接口（双千兆 RJ45 + HDMI 2.1 + 双 USB 3.2 + 36W USB-C PD IN），右侧为自研 4L 载板 Para_Box_Carrier_4L 与共享核心板 Para_Core_RK3572_6L*

## 一、自研主板架构（共享 `Para_Core_RK3572_6L` + 自研 4 层单排接口载板 `Para_Box_Carrier_4L`）

为彻底摆脱第三方开发板（`¥569` 零售溢价与双层接口堆高限制），自研版 `Para Box` 采用**「共享 6 层小核心 + 低成本 4 层大载板」**架构，将整机厚度从 `23.5 mm` 进一步压缩至 **`17.5 mm`**（**`102.0 × 88.0 × 17.5 mm` = `157.1 cm³`**，较初代 `320 cm³` 体积减半，1k 量产目标 BOM 压至 **¥315**）：

1. **计算核心（与 [`Para Card`](../Card/README.md) 100% 共板）**：[`../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro`](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro)（`82.00 × 50.60 × 1.00 mm` 6L，`0 ERC / 0 DRC`），在 `Para Box` SKU 上贴装背面两排 `1.27 mm` 高速扩展针座 `J_EXP_HS / J_EXP_IO`，顶面 SoC 直贴铝袖套顶壁被动散热，与 `Para Card` 合计 **58 台**即可摊平全部 BGA NRE。
2. **自研 4 层全集成单排后置接口载板（`98.00 × 83.60 × 1.60 mm` 4L，`0 ERC / 0 DRC`）**：
   - KiCad 9 工程：[`pcb/carrier-mainboard/Para_Box_Carrier_4L.kicad_pro`](pcb/carrier-mainboard/Para_Box_Carrier_4L.kicad_pro) · [原理图 PDF](pcb/carrier-mainboard/Para_Box_Carrier_4L_Schematic.pdf)
   - 嘉立创直传包：[Gerber+钻孔 ZIP](pcb/carrier-mainboard/Para_Box_Carrier_4L_JLCPCB_Direct_Upload.zip) · [SMT BOM](pcb/carrier-mainboard/BOM_JLCPCB_SMT.csv) · [坐标 CPL](pcb/carrier-mainboard/CPL_PickAndPlace_mm.csv)
   - 超薄总装 CAD、`1:1` 端盖 DXF 与 `$fn=120` 水密 STL：[`cad/Para_Box_SelfDev_Assembly.scad`](cad/Para_Box_SelfDev_Assembly.scad) · [`cad/Para_Box_SelfDev_EndCaps_1to1.dxf`](cad/Para_Box_SelfDev_EndCaps_1to1.dxf) · [`袖套 STL`](cad/stl/Para_Box_SelfDev_Sleeve_6063T5.stl) · [`前端盖 STL`](cad/stl/Para_Box_SelfDev_Front_EndCap_CNC_6061T6.stl) · [`后端盖 STL`](cad/stl/Para_Box_SelfDev_Rear_EndCap_CNC_6061T6.stl)
   - **工业设计精修定型（零破口 / 盲孔电源键 / 盲槽锁孔）**：载板采用沉板定位（`CAR_TOP_Y = -2.80 mm`），使后置双千兆 `RJ45` 严格垂直居中于 `Y = 0.00 mm`（开口高 `10.80 mm`），上下对称保留 **`3.35 mm` 完整实心铝桥**，彻底消除顶梁破口，4 颗黑化沉头 `M2 Torx T6` 螺钉内移至 `(±47.60, ±5.10 mm)` 保护外圆角并升级嘉立创免加价哑光黑阻焊内板；前面板电源键改为**阶梯盲孔沉槽**配齐平 `Ø6.50 mm` 阳极铝键帽（`0.15 mm` 微缝，杜绝直通黑洞）；底壳双 `60.0 mm` 十字壁挂锁孔增设内部 `1.65 mm` 实心凸台形成 **`1.20 mm` 封闭实心铝底盲槽**，100% 物理隔离内部锂电仓。
   - **单板高度集成**：在免 HDI 附加费的 4 层通孔载板上一次性合入 `CH224K + BQ25798RQMR + TPS56837` 零毫秒 1S 锂电 UPS、`2× RTL8211F` 原生双千兆、`HDMI 2.1`、`VL817` 双口 `USB 3.0 Type-A` 及 `M.2 2280 NVMe`，**后置 6 颗接口全部排成整齐划一的单水平线**，内部零跨板排线。

## 二、单台验证实机包（`102.0 × 92.0 × 23.5 mm`，基于现货 `Firefly R3572A` 立即可装）

针对在 `Para_Core_RK3572_6L` 完成原厂 NDA 球位 SI 投片前、仅生产 **1–10 台**快速验证闭壳散热与 0 ms UPS 体验的需求，保留完整现货主板组装方案（`220.5 cm³`，较原双板版缩减 `31.1%` 体积、单台省 `¥160`）：

- **总装与上电 SOP**：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md) · **电源树与 BOM**：[`BOM_PowerTree.md`](BOM_PowerTree.md)
- **紧凑 0ms UPS 电源板（`90.0 × 27.0 × 1.20 mm` 4L，`0 ERC / 0 DRC`）**：[`pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pro`](pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pro) · [嘉立创直传 Gerber 包](pcb/ups-power/Para_Box_UPS_Power_4L_JLCPCB_Direct_Upload.zip) · [原理图 PDF](pcb/ups-power/Para_Box_UPS_Power_4L_Schematic.pdf)
- **三维 CAD 与制造图纸**：[`cad/Para_Box_R3572A_Assembly.scad`](cad/Para_Box_R3572A_Assembly.scad) · [`1:1 端盖 CNC DXF`](cad/Para_Box_R3572A_EndCaps_1to1.dxf) · [`水密 STL`](cad/stl)
- **设备树与 UPS 守护脚本**：[`firmware/para-box-rk3572.dts`](firmware/para-box-rk3572.dts)（[`.dtb`](firmware/para-box-rk3572.dtb)）· [`firmware/para-box-r3572a.dts`](firmware/para-box-r3572a.dts)（[`.dtb`](firmware/para-box-r3572a.dtb)）· [全栈 C11/Rust 固件库 `../firmware/`](../firmware/README.md) · [`firmware/para-ups-monitor.py`](firmware/para-ups-monitor.py)

## 三、早期核心板选型与子电路台架验证归档

- 早期 Q38 SOM 一体母板拓扑基准：[`pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro`](pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro) · [`cad/Para_Box_Modular.scad`](cad/Para_Box_Modular.scad) · [`pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro`](pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro)
- EVT-0 台架验证小板：[`pcb/q38/Box-Q38-carrier.kicad_pro`](pcb/q38/Box-Q38-carrier.kicad_pro)（[`box-q38-boot.md`](../docs/engineering/box-q38-boot.md)、[`box-core-supply.md`](../docs/engineering/box-core-supply.md)）· [`pcb/rear-power/Box-rear-power.kicad_pro`](pcb/rear-power/Box-rear-power.kicad_pro)（[`box-rear-power.md`](../docs/engineering/box-rear-power.md)）· [`pcb/field-io/Box-field-seven.kicad_pro`](pcb/field-io/Box-field-seven.kicad_pro)（[`box-seven-field.md`](../docs/engineering/box-seven-field.md)、[`box-field-terminal.md`](../docs/engineering/box-field-terminal.md)）· [`pcb/dual-lan/Box-LAN-interface.kicad_pro`](pcb/dual-lan/Box-LAN-interface.kicad_pro)（[`box-dual-lan.md`](../docs/engineering/box-dual-lan.md)）
