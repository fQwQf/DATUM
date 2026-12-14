# Para Box（工程目录 `Box/`）

面向口袋携行与工业现场的超薄纯平无鳍 Linux 边缘工程盒，锁定 **Rockchip RK3572**（1 W 典型 / 3.5 W 峰值）、双原生千兆、2.5 kV 隔离三协议现场总线（RS-485 / 原生 `CAN0_FD` / UART）与 15.02 Wh 零毫秒 UPS。

## 一、定型架构与尺寸（`105 × 76 × 15.5 mm` 导轨铝型材抽屉版）

- **结构与快拆**：采用 6063-T5 一体挤压导轨袖套（`L = 71.0 mm`）+ 前后 `2.5 mm` 6061-T6 CNC 端盖，较早期 `118×82×18 mm` 方案缩减 **29% 体积**；拧下后端盖 2 颗 `Torx T5` 螺钉即可抽屉式滑出主板与底部独立锂电舱。
  - CAD 与图纸：[`cad/Para_Box_Modular.scad`](cad/Para_Box_Modular.scad) · [`1:1 端盖公差 DXF`](cad/Para_Box_CNC_EndCaps_1to1_Toleranced.dxf) · [`水密 STL`](cad/stl)
- **4 板合 2 模块化架构拓扑（0-DRC 板框与接口定义）**：
  - 一体 6 层沉金主板（`98.0 × 68.0 × 1.20 mm`，跨入嘉立创 `≤100×100 mm` 特价档，采用 `M.2 2242` NVMe 与双沉板短体千兆 RJ45）：[`pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro`](pcb/unified-host/Para_Box_Unified_Host_6L.kicad_pro)
  - 前置可插拔 2.5 kV 隔离总线卡（`62.0 × 18.0 × 1.20 mm`，物理强制 `7.0 mm` 全层无铜隔离沟槽，直插 12P 母座零飞线）：[`pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro`](pcb/field-cartridge/Para_Box_Field_Cartridge_2L.kicad_pro)
  - 电源树与目标 BOM：[`BOM_PowerTree.md`](BOM_PowerTree.md) · [`全家族四梯度主 BOM Excel`](../docs/engineering/Para_Family_Master_BOM_and_CPL.xlsx)

## 二、可立即外发打样的真实引脚级分立试板（EVT-0 台架级）

以下分立工程均采用真实元器件 Datasheet 焊盘，可直接用于首轮带电测试，验证通过后合入上方 `98×68 mm` 一体板框即可闭壳装机：
- **Q38 核心板首启与 5 V 升压假负载试板**：[`pcb/q38/Box-Q38-carrier.kicad_pro`](pcb/q38/Box-Q38-carrier.kicad_pro)（详见[`box-q38-boot.md`](../docs/engineering/box-q38-boot.md)、[`box-core-supply.md`](../docs/engineering/box-core-supply.md)）
- **后置 USB-C 供电输入小板**：[`pcb/rear-power/Box-rear-power.kicad_pro`](pcb/rear-power/Box-rear-power.kicad_pro)（详见[`box-rear-power.md`](../docs/engineering/box-rear-power.md)）
- **7 位凤凰端子板与隔离 RS-485 有源台架**：[`pcb/field-io/Box-field-seven.kicad_pro`](pcb/field-io/Box-field-seven.kicad_pro)（详见[`box-seven-field.md`](../docs/engineering/box-seven-field.md)、[`box-field-terminal.md`](../docs/engineering/box-field-terminal.md)）
- **双千兆网口试装与电气工程**：[`pcb/dual-lan/Box-LAN-interface.kicad_pro`](pcb/dual-lan/Box-LAN-interface.kicad_pro)（详见[`box-dual-lan.md`](../docs/engineering/box-dual-lan.md)）

## 三、低批量可组装运行实机包（EVT-1 Turnkey Production，100% 真实芯片焊盘 0-DRC）

针对 1–25 台低批量直接发厂生产、收到即可组装开机的需求，已完成基于现货 **`Firefly R3572A`**（`95×67 mm`）+ 两块全真实引脚嘉立创 PCBA 的完整交付工程：
- **总装与上电 SOP**：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md) · [专项总装手册 PDF](../docs/Para_Box_and_Cube_Manufacturing_and_Assembly_Manual.pdf) · [采购与立创 SMT BOM 表](../docs/engineering/Para_Box_and_Cube_Production_BOM_and_Procurement.xlsx)
- **0ms 锂电 UPS 与 12V 电源板（`95×34×1.2 mm` 4L，29 脚 `BQ25798RQMR` + `CH224K` + `TPS61089`，0-DRC）**：[`pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pro`](pcb/ups-power/Para_Box_UPS_Power_4L.kicad_pro) · [嘉立创直传 Gerber 包](pcb/ups-power/Para_Box_UPS_Power_4L_JLCPCB_Direct_Upload.zip)
- **7.00 mm 无铜沟槽三协议隔离板（`88×42×1.2 mm` 2L，`TXS0108E` + `MCP2518FD` + `CA-IS3092W` + `ADM3053` + `CA-IS3742HW` + `Phoenix 1778816`，0-DRC）**：[`pcb/isofield/Para_Box_IsoField_2L.kicad_pro`](pcb/isofield/Para_Box_IsoField_2L.kicad_pro) · [嘉立创直传 Gerber 包](pcb/isofield/Para_Box_IsoField_2L_JLCPCB_Direct_Upload.zip)
- **对齐 R3572A 原厂孔位的精密外壳与固件**：[`cad/Para_Box_R3572A_Assembly.scad`](cad/Para_Box_R3572A_Assembly.scad) · [`1:1 端盖 DXF`](cad/Para_Box_R3572A_EndCaps_1to1.dxf) · [`水密 STL`](cad/stl) · [`设备树插件`](firmware/para-box-r3572a.dts) · [`UPS 守护脚本`](firmware/para-ups-monitor.py)
