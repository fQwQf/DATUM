# Para Link — 模块化高速互连与硬件串口尾线体系

`Para Link` 为全系主机与 `Para Hub` 提供同色阳极氧化 `#23262A`（`Mark #1` 徽标）高速直连桥与单线供电调试工具。根据整机减法工程，非隔离 `Para CAN-FD Tail` 已退役并将工业 `CAN-FD / RS-485` 统一归口至 `2.5 kV` 光电隔离的 **[`Para Hub Iso`](../Hub/README.md)**，使 `Para Card` 主板省去 5 颗昂贵 `SBU` 翻转芯片（立降 `¥8.60/台`）：

![Para Hub 与 Para Link 互连家族 1:1 光追渲染图](../docs/renders/Para_Hub_and_Link_Matrix_Cycles_Render.png)

1. **Para Bit（`40 Gbps / 240W` 零间隙刚性直连桥，`8.60 mm` 净间距）**：
   - `0-DRC` 4 层沉金板：[`pcb/para-bit/Para_Bit_Coupler_4L.kicad_pro`](pcb/para-bit/Para_Bit_Coupler_4L.kicad_pro)（内置 `HUSB332A` E-Marker），CAD：[`cad/Para_Bit_Assembly.scad`](cad/Para_Bit_Assembly.scad)，`1k` BOM **`¥4.80`**。
2. **Para Line（`120 mm` 超柔扁平 `20 Gbps / 100W` Coaxial-FPC 延长带）**：
   - 机械包络与端壳 CAD：[`cad/Para_Line_FPC_Assembly.scad`](cad/Para_Line_FPC_Assembly.scad)，`1k` BOM **`¥12.50`**。
3. **Para Console Tail（`C1` 口供电直通 + `1.5 Mbps` 硬件 `UART2` 救砖尾线）**：
   - `0-DRC` 2 层沉金板：[`pcb/para-console-tail/Para_Console_Tail_2L.kicad_pro`](pcb/para-console-tail/Para_Console_Tail_2L.kicad_pro)，CAD：[`cad/Para_Smart_Tails_Assembly.scad`](cad/Para_Smart_Tails_Assembly.scad)（[`STL`](cad/stl/Para_Console_Tail_CNC_6061T6.stl)）。
   - 采用 **`Mark #1` 徽标朝上防呆对位** + `A5=5.1k / B5=2.2k` 调试签名 + `CH343P` 免晶振串口桥 + `5V VBUS` 直通：一根普通 C-to-C 线同时为 `Para Card` 供电并读取 BootROM/U-Boot/Kernel 底层串口控制台，`1k` BOM **`¥7.80`**。
4. **OEM 贴牌 / 准自研配套线材规范（Mini-HDMI 2.1 视频线、双头 PD 线、`2.5GbE` 网卡尾线）**：
   - 详见 [`OEM_and_Manufacturing_Spec.md`](OEM_and_Manufacturing_Spec.md)。
