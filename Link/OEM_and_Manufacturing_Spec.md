# Para Bit 自研制造与 Para Line 贴牌定制（OEM/ODM）工程验收规范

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
2. **中环装配与低压注胶**：将贴片并烧录 `100W 5A / USB4 Gen2 20Gbps` VDO 的 PCBA 穿入同槽 `#23262A` 阳极氧化 `6061-T6` 铝中环（[`Para_Bit_Collar_CNC_6061T6.stl`](cad/stl/Para_Bit_Collar_CNC_6061T6.stl)，`12.40 × 5.24 × 5.00 mm`），从内腔点涂黑色结构环氧胶（`Loctite EA E-30CL` 或黑胶低压灌封）固化，拔插保持力大于 `35 N`。

## 二、`Para Line`（120 mm 扁平 FPC 短线）OEM 采购与来料检验（IQC）清单

无需自投高频自动激光焊线机与 TPE 包胶模具，直接向珠三角成熟 USB4 FPC 线束厂（东莞/深圳）下达以下定制包壳规格书：

1. **成品线芯基线**：端到端全长 **`120.0 ± 1.5 mm`**，采用 4 层银浆/铜箔屏蔽高频 FPC 或 24 芯同轴扁平带（扁带截面 `10.8 ± 0.3 mm × 2.05 ± 0.15 mm`，哑光雾黑亲肤硅胶/TPE 外被，通过 `±60° / 300 g` 负载 **10,000 次摇摆寿命测试**）。
2. **定制 CNC 铝合金外壳套管**：由我方提供 [`Para_Line_Plug_Heads_CNC_6061T6.stl`](cad/stl/Para_Line_Plug_Heads_CNC_6061T6.stl)（`12.40 × 5.24 × 13.50 mm`），与 `Para Card` / `Para Hub` **同厂同槽 180# 喷砂 `#23262A` 阳极氧化**，并在正面左上角光纤激光退氧雕出左对齐 `1 : 0.618` **`Mark #1` 双横杠（`5.60 mm / 3.46 mm`）** 后交线束厂套壳压合。
3. **100% 出厂电测红线**：
   - **E-Marker 读取**：USB-IF 认证 `HUSB332A` / `IP2163` / `EJ903`，广播 `5A / 20V (100W)` + `20Gbps (USB 3.2 Gen2x2 / USB4 Gen2)`；
   - **直流压降**：`5.0 A` 满载下 `VBUS` 回路电阻小于 `125 mΩ`、`GND` 回路电阻小于 `125 mΩ`（整线压降小于 `125 mV`）；
   - **眼图与直通联调**：接入 [`Para Card`](../Card/README.md) + [`Para Hub`](../Hub/README.md) 连续跑满 `4K60 HDR + 2.5GbE iperf3 (2.35 Gbps) + NVMe 10Gbps` 30 分钟零误码重连。


## 四、`Para Console Tail`（`C1 SBU` 串口线）与 `Para CAN-FD Tail`（`C2 SBU` 总线线）引脚与电路规范

为配合五口版 [`Para Card`](../Card/README.md) 板载 `TPD2S300`（`24V` 过压保护）+ `TLV7032`（双 `CC` 窗口与极性比较器）+ `TMUX136`（`0° / 180°` 正反盲插自动交叉模拟开关），两款专用调试/工控尾线采用统一的 **非对称电阻极性签名**：

| USB-C 公头引脚 | `Para Console Tail`（插 `C1` 口） | `Para CAN-FD Tail`（插 `C2` 口，头内贴 `TCAN1044V-Q1`） | 主机端硬件自动响应 |
| :--- | :--- | :--- | :--- |
| **`A5 (CC1)`** | 精密 `Rd1 = 5.1 kΩ ±1%` 下拉至 `GND` | 精密 `Rd1 = 5.1 kΩ ±1%` 下拉至 `GND` | 与 `B5` 共同使能 `SBU_DAM_EN = 1`，且正插时 `V(CC1) > V(CC2)` 令 `POL = 0`（反插自动翻转 `POL = 1` 交叉 TX/RX！） |
| **`B5 (CC2)`** | 精密 `Rd2 = 2.2 kΩ ±1%` 下拉至 `GND` | 精密 `Rd2 = 2.2 kΩ ±1%` 下拉至 `GND` | 区分普通单 `CC` 数据线/充电线（普通线保持 `SBU` 高阻隔离） |
| **`A8 (SBU1)`** | 接远端串口接收脚 `HOST_RX`（接收 `RK3572 UART2_TX 1.5Mbps`） | 接尾头内 `TCAN1044V` `Pin 1 (TXD)`（接收 `RK3572 CAN0_TX 8Mbps`） | 经 `33 Ω` 阻尼与 `TPD2S300` `24V` OVP 保护 |
| **`B8 (SBU2)`** | 接远端串口发送脚 `HOST_TX`（驱动 `RK3572 UART2_RX 1.5Mbps`） | 接尾头内 `TCAN1044V` `Pin 4 (RXD)`（驱动 `RK3572 CAN0_RX 8Mbps`） | 反插 `180°` 时由主机 `TMUX136` 自动将 `A8/B8` 交叉还原，无需人工认面 |
| **`A4/B4/A9/B9 (VBUS)`** | 可同时向 `C1` 馈入 `5V` 供电（边供电边看冷启动第 0 字节 U-Boot 日志） | 从 `C2` `SY6280` 取 `5V / 70mA` 为 `TCAN1044V` 收发器供电（配 `100nF + 4.7uF` 退耦） | 尾端输出：`CAN_H`、`CAN_L`、`GND`（带拨码可选 `120 Ω` 终端电阻） |
