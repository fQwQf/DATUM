# Para Bit 自研制造与 Para Line / Para Line HDMI 贴牌定制（OEM/ODM）工程验收规范

## 一、`Para Bit`（公粒）USB-IF Type-C 公对公交叉引脚规范（严禁直连）

根据 **USB Type-C Cable and Connector Specification Section 3.5.1**，公对公全功能无源/E-Marker 桥接板（[`Para_Bit_Coupler_4L`](pcb/para-bit/Para_Bit_Coupler_4L.kicad_pro)）必须执行以下高速收发交叉与单对 USB 2.0 连通规则（若误按同名引脚 `A2→A2` 直连将导致 USB 3.2 与 DP 1.4 完全不通；若同时连通 `A6/B6` 则会在反插时造成 `3.5 mm` 残桩反射）：

| 信号组 | `J_PLUG_A`（主机侧 24P 公头） | `J_PLUG_B`（拓展坞侧 24P 公头） | 板上器件 / 阻抗要求 |
| :--- | :--- | :--- | :--- |
| **SuperSpeed Lane 1** | `A2 (SSTXp1)` / `A3 (SSTXn1)` | `B11 (SSRXp1)` / `B10 (SSRXn1)` | `85–90 Ω` 差分对，组内等长误差小于 `0.15 mm` |
| **SuperSpeed Lane 1 反向** | `B11 (SSRXp1)` / `B10 (SSRXn1)` | `A2 (SSTXp1)` / `A3 (SSTXn1)` | `85–90 Ω` 差分对，参考 `In1.Cu` 完整地平面 |
| **SuperSpeed Lane 2** | `B2 (SSTXp2)` / `B3 (SSTXn2)` | `A11 (SSRXp2)` / `A10 (SSRXn2)` | 支持 4-Lane `DP 1.4 HBR3` 与正反盲插 `10/20 Gbps` |
| **SuperSpeed Lane 2 反向** | `A11 (SSRXp2)` / `A10 (SSRXn2)` | `B2 (SSTXp2)` / `B3 (SSTXn2)` | `85–90 Ω` 差分对 |
| **USB 2.0 High-Speed** | `A6 (Dp1)` / `A7 (Dn1)`（`B6/B7` 悬空） | `A6 (Dp1)` / `A7 (Dn1)`（`B6/B7` 悬空） | `90 Ω` 差分对，遵循标准线缆单对 D+/D- 规范 |
| **DP Alt-Mode 辅助通道** | `A8 (SBU1)` / `B8 (SBU2)` | `B8 (SBU2)` / `A8 (SBU1)` | 交叉互连（`SBU1 ↔ SBU2`），确保 DP `AUX±` 极性正确 |
| **配置与 E-Marker** | `A5 (CC)` 直通 `J_PLUG_B.A5`；`B5 (VCONN1)` | `A5 (CC)`；`B5 (VCONN2)` | 接入 `HUSB332A`（`U_EMARK`）+ `1.0 kΩ Ra` + `PESD5V0S1BL` |
| **100W 电力与屏蔽地** | `A4, A9, B4, B9 (VBUS)`；`A1, A12, B1, B12, SH` | `A4, A9, B4, B9 (VBUS)`；`A1, A12, B1, B12, SH` | 额定 `20V / 5A (100W)` 温升小于 `12°C`，全盾壳 360° 接地 |

### 嘉立创 4 层 `0.80 mm` 贴片与 CNC 铝中环总装工艺

1. **PCB 制板参数**：板厚 **`0.80 mm ± 0.08 mm`**（匹配夹板式 24P Type-C 公头 `0.80 mm` 舌槽间距），4 层沉金（`ENIG 1U"`），推荐叠层 `JLC04081H-3313`，V-Cut 拼板（`5 × 4 = 20 pcs/panel`）后洗板去毛刺。
2. **中环装配与低压注胶**：将贴片并烧录 `100W 5A / USB4 Gen2 20Gbps` VDO 的 PCBA 穿入同槽 `#23262A` 阳极氧化 `6061-T6` 铝中环（[`Para_Bit_Collar_CNC_6061T6.stl`](cad/stl/Para_Bit_Collar_CNC_6061T6.stl)，`12.40 × 5.24 × 5.00 mm`），从内腔点涂黑色结构环氧胶固化，拔插保持力大于 `35 N`。

## 二、`Para Line`（120 mm 扁平 FPC 短线）OEM 采购与来料检验（IQC）清单

无需自投高频自动激光焊线机与 TPE 包胶模具，直接向珠三角成熟 USB4 FPC 线束厂（东莞/深圳）下达以下定制包壳规格书：

1. **成品线芯基线**：端到端全长 **`120.0 ± 1.5 mm`**，采用 4 层银浆/铜箔屏蔽高频 FPC 或 24 芯同轴扁平带（扁带截面 `10.8 ± 0.3 mm × 2.05 ± 0.15 mm`，哑光雾黑亲肤硅胶/TPE 外被，通过 `±60° / 300 g` 负载 **10,000 次摇摆寿命测试**）。
2. **定制 CNC 铝合金外壳套管**：由我方提供 [`Para_Line_Plug_Heads_CNC_6061T6.stl`](cad/stl/Para_Line_Plug_Heads_CNC_6061T6.stl)（`12.40 × 5.24 × 13.50 mm`），与 `Para Card` / `Para Hub` **同厂同槽 180# 喷砂 `#23262A` 阳极氧化**，并在正面左上角光纤激光退氧雕出左对齐 `1 : 0.618` **`Mark #1` 双横杠（`5.60 mm / 3.46 mm`）** 后交线束厂套壳压合。
3. **100% 出厂电测红线**：
   - **E-Marker 读取**：USB-IF 认证 `HUSB332A` / `IP2163` / `EJ903`，广播 `5A / 20V (100W)` + `20Gbps (USB 3.2 Gen2x2 / USB4 Gen2)`；
   - **直流压降**：`5.0 A` 满载下 `VBUS` 与 `GND` 回路电阻均小于 `125 mΩ`；
   - **眼图与直通联调**：接入 [`Para Card`](../Card/README.md) + [`Para Hub`](../Hub/README.md) 连续跑满 `4K60 HDR + 2.5GbE iperf3 (2.35 Gbps) + NVMe 5/10Gbps` 30 分钟零误码重连。

## 三、`Para Line HDMI`（146.5 mm 定制铝壳 `USB-C → HDMI 2.0b 4K@60Hz` 口袋转接短尾）OEM 规范

### 1. 为什么采用「成熟协议内模 + 自有同槽 CNC 铝壳 OEM」而非自建焊线产线

USB-C 转 HDMI 主动转接线内部需要将 **16–19 芯极细同轴线（AWG 32/34）高频激光剥皮焊接**至 `0.4 mm` 间距芯片小板并进行 PE 内模低压注塑——若自行从零画板找小厂手工焊线，不仅高频阻抗跳变极易在 `4K@60Hz (5.94 Gbps/ch TMDS)` 下黑屏闪屏，还需承担 `¥35,000+` 线束包胶模具费。反之，东莞/深圳主流 Type-C 视频线源头厂均已备有年出货百万级的 **公版 `19.2 × 7.4 × 24.5 mm` 标准内模 PCBA**，完全支持 **「客供/代工定制 CNC 铝合金外衣套管（Custom CNC Shell OEM）」**，`100` 条即可起订、**零注塑模具 NRE**，且外观质感与 `Para Card` / `Para Book` 100% 浑然一体。

### 2. 指定准入主控方案、机械结构与阶梯成本分解

| 检验维度 | 工程锁死规格 | 供应链对标与优势说明 |
| :--- | :--- | :--- |
| **机械总包络与三件套 STL** | 总长 **`146.5 ± 1.5 mm`**（净重 `~16 g`）：<br>① 上行 `USB-C` 公头铝套管 [`Para_Line_HDMI_Heads_CNC_6061T6.stl`](cad/stl/Para_Line_HDMI_Heads_CNC_6061T6.stl)（`12.40 × 5.24 × 13.50 mm`，**100% 共用 `Para Line` CNC 夹具**）；<br>② 中段扁平屏蔽 FPC [`Para_Line_HDMI_FPC_Ribbon.stl`](cad/stl/Para_Line_HDMI_FPC_Ribbon.stl)（`10.80 × 2.05 mm`，净跨距 `98.50 mm`）；<br>③ 下行 `HDMI-A` 母座 CNC `6061-T6` 铝壳 [`Para_Line_HDMI_Shells.stl`](cad/stl/Para_Line_HDMI_Shells.stl)（`21.60 × 9.20 × 28.00 mm`，左上精雕 `7.60 / 4.70 mm` `Mark #1` 徽标） | 完整的 OpenSCAD 参数化源码见 [`cad/Para_Line_HDMI_Assembly.scad`](cad/Para_Line_HDMI_Assembly.scad)；全部铝件与主机同槽 `#23262A` 阳极氧化，杜绝第三方塑料转接头色差与廉价感 |
| **准入主动协议转换 IC（三选一，严禁降级 4K30 芯片）** | ① **安格 `ASL CS5265AN` / `CS5366`**（高性价比首选）；<br>② **基石酷联 `Gscoolink GSV2201D`**（`QFN-48`，内置 RISC-V MCU + PD 3.0 VDM + Flash）；<br>③ **瑞昱 `Realtek RTD2172U`** | 均原生支持 **VESA DP Alt-Mode `SVID 0xFF01` Pin Assignment `C/E`（4-Lane `HBR2 5.4 Gbps`）→ `HDMI 2.0b 18 Gbps`（真 `3840×2160@60Hz 4:4:4` / `HDR10` + `HDCP 2.2` + `8ch 192 kHz` LPCM 音频）**；整机工作功耗 **`< 280 mW`（`5V / 55 mA`）**，铝壳满载表面温升小于 `6 °C` |
| **阶梯单条 OEM 落地成本（含同槽 CNC 铝壳 + 电测包装）** | **`100 pcs` 试产：`¥21.50 / 条`**（内模 PCBA+FPC 焊线 `¥11.80` + 上下双 CNC 阳极镭雕铝壳 `¥7.20` + 压合与 4K60 老化电测 `¥2.50`）<br>**`1,000 pcs` 量产：`¥13.80 / 条`**（内模+FPC `¥8.40` + 双铝壳 `¥3.80` + 组装电测 `¥1.60`） | **零模具费（`¥0 NRE`）**；单独零售定价 `¥49–¥59` 毛利充沛，与 [`Para Card`](../Card/README.md) 同盒套装成本仅增加 `¥13.80` |

### 3. `Para Line HDMI` 出厂 100% IQC 电测红线

1. **正反盲插 VDM 握手时间**：正插 `0°` 与反插 `180°` 接入 [`Para Card`](../Card/README.md) `C3` 口及 [`Para Book Lite`](../A14/README.md)，从 `VBUS` 上电至 `SVID 0xFF01 Enter Mode ACK` 耗时小于 **`150 ms`**，严禁单面只出 `1080p` 或无信号。
2. **真 `4K@60Hz RGB 4:4:4` 满带宽烤机**：接 `18 Gbps` 误码仪或 `4K60` 采集卡连续输出 `3840×2160@60Hz 8-bit RGB 4:4:4` 棋盘格 + `48 kHz` 立体声正弦波 15 分钟，**零闪屏、零雪花噪点、静态待机电流小于 `15 mA`**。

## 四、`Para Console Tail`（`C1 SBU` 供电直通串口线）引脚与电路规范

在整机减法工程将工业隔离 `CAN-FD / RS-485` 统一归口至 `2.5 kV` 隔离 **[`Para Hub Iso`](../Hub/README.md)** 后，[`Para_Console_Tail_2L`](pcb/para-console-tail/Para_Console_Tail_2L.kicad_pro) 作为全系底层串口调试标准件，采用 **`Mark #1` 徽标朝上对位 + 免晶振 `WCH CH343P` + `5V VBUS` 供电直通** 架构：

| USB-C 公头引脚（插 `Para Card` `C1`） | `Para Console Tail` 内部连接 | 主机端（`Para_Core_RK3572_6L` `C1`）硬件响应 |
| :--- | :--- | :--- |
| **`A8 (SBU1)`** | 经 `33 Ω` 接尾头内 `CH343P` `RXD`（接收 `RK3572 UART2_TX 1.5Mbps`） | 经板上 `33 Ω` 阻尼与 `USBLC6-2SC6` TVS 防护直连 `UART2_TX_M0`，上电 `t = 0 ms` 即输出 BootROM 首行日志 |
| **`B8 (SBU2)`** | 经 `33 Ω` 接尾头内 `CH343P` `TXD`（驱动 `RK3572 UART2_RX 1.5Mbps`） | 经 `33 Ω` 与 `USBLC6-2SC6` 直连 `UART2_RX_M0`，支持 `ParaBoot` 菜单打断与 `A20OS / Linux` 交互 Shell |
| **`A5 / B5 (CC1 / CC2)`** | `A5 = 5.1 kΩ`、`B5 = 2.2 kΩ`（保留兼容历史签名） | 保持供电角色识别确定性 |
| **`A4/B4/A9/B9 (VBUS)`** | 尾端 Type-C 母口 `5V VBUS` 直通馈入 `C1`（同时为 `CH343P` 供电） | **单根 C-to-C 线接笔记本即可边给 `Para Card` 供电、边在电脑打开 `/dev/ttyACM0` 读全流程启动日志** |
