# Para Link — 模块化高速互连、4K60 视频短尾与硬件串口体系

`Para Link` 为全系五款主机与 `Para Hub` 提供同槽 180# 喷砂 **`#23262A` 曜石黑阳极氧化（左上左对齐 `1 : 0.618` `Mark #1` 原铝激光徽标）** 的模块化刚柔连接件。遵循「高附加值公对公桥接板自研贴片、高频协议转换/多芯扁平线束复用珠三角成熟内模 + 定制同槽 CNC 铝壳包壳（零注塑模具费）」的最优供应链分工：

![Para Hub 与 Para Link 互连家族 1:1 光追渲染图](../docs/renders/Para_Hub_and_Link_Matrix_Cycles_Render.png)

1. **Para Bit（`40 Gbps / 240W` 零间隙刚性直连桥，`5.00 mm` 净间距）**：
   - 自研 `0-DRC` 4 层 `0.80 mm` 沉金板：[`pcb/para-bit/Para_Bit_Coupler_4L.kicad_pro`](pcb/para-bit/Para_Bit_Coupler_4L.kicad_pro)（严格执行 USB-IF `SSTX↔SSRX` & `SBU1↔SBU2` 交叉并内置 `HUSB332A` E-Marker），CAD：[`cad/Para_Bit_Assembly.scad`](cad/Para_Bit_Assembly.scad)，`100u` **¥11.50** → `1k` **`¥4.80`**。
2. **Para Line（`120.0 mm` 超柔扁平 `20 Gbps / DP 1.4 / 100W 5A` Coaxial-FPC 延长短线）**：
   - 定制同槽 `#23262A` CNC 铝头（`12.40 × 5.24 × 13.50 mm`）+ 珠三角成熟 24 芯 4 层屏蔽扁平 FPC 内芯 OEM 包壳，CAD：[`cad/Para_Line_FPC_Assembly.scad`](cad/Para_Line_FPC_Assembly.scad)（[`STL`](cad/stl/Para_Line_Plug_Heads_CNC_6061T6.stl)），`100u` **¥18.50** → `1k` **`¥12.50`**。
3. **Para Line HDMI（`146.5 mm` 定制同槽铝壳 `USB-C DP Alt-Mode → HDMI 2.0b 4K@60Hz HDR` 口袋转接短尾）**：
   - 为配合 **[`Para Card`](../Card/README.md)** 方案 A 取消侧边 `Mini-HDMI`、统一由尾端 `C3` 输出 `DP Alt-Mode 4K@60Hz` 而推出的官方同色系视频转接件，同时 **100% 跨机型通用于 `Para Book Lite`、`Para Book`、`Para Cube` 及市面任意 MacBook / iPad / 手机 Type-C 全功能口**。
   - **为什么选择「`146.5 mm` `USB-C 公 → HDMI-A 母` 口袋短尾」而非 1.5 m 定长公对公线**：会议室投影仪、电视与显示器墙插几乎都已预埋标准长 HDMI 线，口袋短尾随 `Para Card` 一并塞入卡包仅重 `~16 g`，既能直接插上现场既有任意长度（`0.5 m – 15 m` 光纤）HDMI 线，又避免定长公头线长度不合或弯折报废整根主动芯片线。
   - **定制铝壳 OEM 架构（零开模费、`100` 条起订）**：上行 `USB-C` 公头 **100% 复用 `Para Line` 同一套 `12.40 × 5.24 × 13.50 mm` CNC 铝套管夹具**，中段采用同款 `10.80 × 2.05 mm` 哑光雾黑屏蔽扁平 FPC 带，下行端采用定制 `#23262A` `6061-T6` CNC 一体式薄型 `HDMI-A` 母座铝壳（`21.60 × 9.20 × 28.00 mm`，顶面精雕 `7.60 / 4.70 mm` `Mark #1` 双横杠），内部直接套入东莞/深圳成熟量产 **`ASL CS5265AN` / `Gscoolink GSV2201D` / `Realtek RTD2172U`** `4K@60Hz HDR10`（`< 300 mW` 免外接供电）标准内模 PCBA。
   - 机械总装 CAD 与 `$fn=120` 水密 STL：[`cad/Para_Line_HDMI_Assembly.scad`](cad/Para_Line_HDMI_Assembly.scad) · [`上行公头铝壳 STL`](cad/stl/Para_Line_HDMI_Heads_CNC_6061T6.stl) · [`扁平 FPC 带 STL`](cad/stl/Para_Line_HDMI_FPC_Ribbon.stl) · [`下行 HDMI 铝壳 STL`](cad/stl/Para_Line_HDMI_Shells.stl)，`100u` **¥21.50** → `1k` **`¥13.80`**。
4. **Para Console Tail（`C1` 口供电直通 + `1.5 Mbps` 硬件 `UART2` 救砖尾线）**：
   - 自研 `0-DRC` 2 层沉金板：[`pcb/para-console-tail/Para_Console_Tail_2L.kicad_pro`](pcb/para-console-tail/Para_Console_Tail_2L.kicad_pro)，CAD：[`cad/Para_Smart_Tails_Assembly.scad`](cad/Para_Smart_Tails_Assembly.scad)（[`STL`](cad/stl/Para_Console_Tail_CNC_6061T6.stl)）。采用 **`Mark #1` 徽标朝上对位** + `CH343P` 免晶振串口桥 + `5V VBUS` 直通，`1k` BOM **`¥7.80`**。
5. **完整制造、OEM 外发包壳与 IQC 电测验收规范**：
   - 详见 [`OEM_and_Manufacturing_Spec.md`](OEM_and_Manufacturing_Spec.md)。
