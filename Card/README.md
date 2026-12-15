# Para Card（工程目录 `Card/`）

> **产品定位**：严格遵循 **ISO/IEC 7810 ID-1 标准银行卡投影尺寸（`85.60 × 53.98 mm`）**、厚度仅 **`6.80 mm`**（整机体积 `31.4 cm³`，重约 `44 g`，比主流智能手机更薄且面积仅为其一半）、内置 **全铝微缝 Wi-Fi 6 + BT 5.4** 与 **五口全原生接口（`3× USB-C + Mini-HDMI 4K60 + MicroSD`）** 的无电池「免拓展坞真全能」随身 Linux / 4 TOPS NPU 计算卡。  
> **四大核心工程突破**：
> 1. **`6.80 mm` 零破板五口全能升级（100% 保持与 `Para Box` 共板、零新增主板 NRE）**：全部选用正面表贴高度 ≤ `3.16 mm` 的薄型连接器，在不增厚机身、不给 6 层主板铣任何破板缺口的前提下，榨干 `RK3572` 片内闲置原生通道（`HDMI 2.1 TX` + 双独立 `USB 3.0 DRD 5Gbps` + `SDMMC0` + `UART2/CAN0`）。装入 **[`Para Box`](../Box/README.md)** 时仅需将边缘外设座设为 `DNP` 免贴，两机 100% 共用同一套 **[`Para_Core_RK3572_6L`](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro)** Gerber 与钢网，守住 **58 台** 极低回本线，千台量产单卡 BOM 仅 **`¥182.80`**（较双口版仅微增 `¥6.10`）；
> 2. **免拓展坞独立通吃四大主力场景**：配合 **[`Link/`](../Link/README.md)** 极简无源微转接粒与功能短尾线，不带任何拓展坞即可独立完成 **① TF 卡/Wi-Fi 网页装系统**（详见 [`ParaBoot` 全家族装机架构](../docs/System_Boot_and_OS_Provisioning.md)）、**② `Mini-HDMI` 4K60 + 有线键鼠独立桌面**、**③ 双独立 `5 Gbps` 总线 `2.5GbE` 线速软路由 + Wi-Fi 6 AP**、**④ `C1/C2 SBU` 零延迟硬件串口 / `CAN-FD` 外场工控终端**；
> 3. **消除曲面开孔瑕疵的「`0.55 mm` 跑道形内沉直壁侧舱（Recessed Flat Stadium Escutcheon）」**：针对 `6.80 mm` 薄机身 `R2.20 mm` 圆弧侧边直接开孔易产生「月牙深浅缝、插头顶壳接触不良、口袋误触顶出 TF 卡及轴向滑入卡死」四大隐患，在左侧长边后段（`Z = +1.50 .. +32.10 mm`）由 CNC 法向内沉 `0.55 mm` 铣出一道带 `0.25 mm × 45°` 阳极倒角的跑道形精密基准平面（生成高达 **`5.31 mm` 的 100% 垂直纯平安装壁**），同时改用尾端盲孔 `M1.6` 螺纹柱让整块 PCBA 从后端顺滑推入零干涉；
> 4. **全铝同材 + 前端铝盖 `0.50 mm` 绝缘微缝谐振天线（零外露异材拼接）**：袖套（`6063-T5`）与前后端盖（`6061-T6`）100% 同槽 `#23262A` 曜石黑阳极氧化，前端 `0.50 mm` 谐振微缝独占 `-Z` 净空端，远离后半段全部有线接口宽带噪声。

![Para Card 6.80mm 五口全能版 1:1 CAD 光追渲染图](../docs/renders/Para_Card_5Port_Cycles_Render.png)
> *Para Card（85.60 × 53.98 × 6.80 mm 五口全能版）：左起为 ISO 标准银行卡、桌面共面合体态（Para Card + Para Bit + 8.40mm 10G Para Hub）、尾端 3× USB-C 与 -X 0.55mm 跑道内沉直壁侧舱特写、前端 0.50mm 微缝 Wi-Fi 6 天线端盖，前景及右侧为零破板共享主板 Para_Core_RK3572_6L 与 C1/C2 SBU 智能转接粒*

## 一、五口全原生分区拓扑与曲面侧边内沉直壁侧舱设计

### 1. 五口功能分配与四大免拓展坞工作模式

| 物理位置 | 接口标识 | 映射 `RK3572` 原生控制器 | 机械基准与关键特性 | 四大免坞场景分工 |
| :--- | :--- | :--- | :--- | :--- |
| **`+Z` 后短边左** | **`C1`** (`J_USBC_PWR`) | `5V–12V` 输入 + `USB 2.0` (`CH334R` / `FSUSB42` 刷机直通) + **`SBU` 原生 `UART2 (1.5 Mbps)`** | `X = -15.50 mm`, `Z_port = 4.18 mm` | 供电输入 + 接键鼠 + 救砖刷机 + 无源线直出 U-Boot/Linux 底层硬件串口 |
| **`+Z` 后短边中** | **`C2`** (`J_USBC_DRD0`) | **独立原生 `USB3_DRD0 (5 Gbps)`** + `USB 2.0` + **`SBU` 原生 `CAN0-FD (8 Mbps)`** | `X = -1.75 mm`, `Z_port = 4.18 mm`（与左右 C 口间距均达 **`13.75 mm`**，三根粗线同插不打架） | 软路由独立 `2.5GbE WAN` / 桌面高速外设 / 原生微秒级确定性 `SocketCAN` |
| **`+Z` 后短边右** | **`C3`** (`J_USBC_HUB`) | **独立原生 `USB3_DRD1 (5 Gbps)` + `DP 1.4 (4K60)` + `FUSB302B PD 3.0 DRP`** | **`X = +12.00 mm`, `Z_port = 4.18 mm`**（激光银白基准环，**100% 兼容 [`Para Bit`](../Link/README.md) 共面直插 [`Para Hub`](../Hub/README.md)**） | 软路由独立 `2.5GbE LAN` / 桌面第二外设口 / 一线连便携屏或桌面坞反向受电 |
| **`-X` 左长边侧舱** | **`Mini-HDMI`** (`J_MHDMI`) | **独立原生 `HDMI 2.1 TX (4K@60fps)`**（免除任何 DP 转 HDMI 芯片！） | `Z = +25.45 mm`，表贴高 `3.10 mm` 免破板；沉台壁厚 `0.90 mm` 确保插头 `4.66 mm` 满行程锁扣 | 纯铜无源转接粒/线直连任意显示器或电视，彻底释放 `C2 + C3` 双口 |
| **`-X` 左长边侧舱** | **`MicroSD` + `MaskRom`** | **原生 `SDMMC0` (`UHS-I` 第一启动源)** + 硬件 `MaskRom / Recovery` 针孔键 | `Z = +12.65 mm`（卡槽高 `1.45 mm`）与 `Z = +3.45 mm`（`0.90 mm` 针孔）；插卡后低于外包络 `0.55 mm` 防口袋误触弹出 | 免电脑/免坞插 TF 卡一键重装系统至 `64GB eMMC`，或配 `16MB SPI NOR（< ¥15）` `ParaBoot` 恢复 |

### 2. 侧面圆弧外观风险的机械解法：`0.55 mm` 跑道形内沉直壁侧舱

`Para Card` 总厚 `6.80 mm`、上下边角圆弧半径 `R = 2.20 mm`，原始外侧面垂直平直段仅 `2.40 mm` 高（`Y ∈ [-1.20, +1.20 mm]`）。若直接在圆弧面上掏出 `3.35 mm` 高的 `Mini-HDMI` 孔，上下边缘会切入圆弧形成难看的**月牙形壁厚阶差**，且 `1.45 mm` 厚侧壁会挡住插头塑胶肩部导致插不紧。

通过数学弦高设计，我们在 `-X` 侧壁后半段由 CNC 铣出一道内沉深度 $\delta = 0.55	ext{ mm}$ 的跑道形沉台（`X_flat = -26.44 mm`，外周带 `0.25 mm × 45°` 均等倒角）：
$$\Delta y = \sqrt{R^2 - (R - \delta)^2} = \sqrt{2.20^2 - 1.65^2} = 1.455	ext{ mm} \implies H_{	ext{flat}} = 2.40 + 2 	imes 1.455 = \mathbf{5.31	ext{ mm}}$$
该沉台在不破坏整机圆润握持感的前提下，创造出 `5.31 mm` 高的 **100% 纯平垂直安装基准面**（完整包裹 `Mini-HDMI`、`MicroSD` 与 `MaskRom` 针孔，外观有如精密相机侧舱般利落规整），同时将局部壁厚减至标准 `0.90 mm`（保证 `Mini-HDMI` 满扣锁死），并将 `-X` 侧拉杆缩短为尾部 `6.20 mm` 内部盲孔 `M1.6` 螺纹柱，使贴好表贴器件的主板可从 `+Z` 尾口零阻碍顺滑推入。

## 二、`C1 / C2` 的 `SBU1 / SBU2` 硬件串口与 `CAN-FD` 自动极性复用及 `24V` 防护电路

为在不增加机身接口的前提下提供**上电 `0 ms` 即生效的底层 U-Boot 硬件串口（`UART2`）与微秒级实时 `SocketCAN`（`CAN0-FD`）**，同时确保插任何普通充电器、劣质短路 PD 线或正反 `0° / 180°` 盲插均绝对安全，`Para_Core_RK3572_6L` 板载四级硬件防护与极性交叉电路：

1. **第一级：`24V DC` VBUS 短路过压保护 + `±15 kV` ESD 隔离（`U_SBU_OVP1 / U_SBU_OVP2`: `TI TPD2S300DRLR`）**
   USB-C 座内 `SBU1/SBU2 (A8/B8)` 紧邻高压 `VBUS (A9/B9)`。一旦劣质线缆受挤压将 `12V/20V VBUS` 短接至 `SBU`，`TPD2S300` 内部耐压 `24V` 的保护 FET 在 **小于 `50 ns`** 内瞬时关断隔离，彻底保护 `RK3572` `3.3V` I/O 引脚。
2. **第二级：普通线缆默认高阻断开 + 非对称 `CC` 调试附件签名硬件识别（`U_CC_CMP`: `TI TLV7032` 双路纳安级比较器）**
   - 插入**任何标准充电线、USB 数据线或 `2.5GbE` 网卡线**时，线缆仅单根 `CC` 存在下拉/上拉，另一根 `CC` 悬空（或为 `1 kΩ Ra`），比较器输出 `SBU_DAM_EN = 0`，后端模拟开关处于 **`High-Z` 高阻断开态**，`SBU` 与 SoC 完全物理隔离。
   - 当插入 **[`Para Console Tail`](../Link/OEM_and_Manufacturing_Spec.md)**（`C1`）或 **`Para CAN-FD Tail`**（`C2`）时，插头内置非对称 **USB-IF Debug Accessory 电阻签名**（`Pin A5 = Rd1 5.1 kΩ`、`Pin B5 = Rd2 2.2 kΩ`）：双 `CC` 同时落入 `[0.4V, 1.8V]` 窗口立即在硬件层置位 `SBU_DAM_EN = 1`（**无需等待 CPU 启动，不丢弃 `t = 0 ms` 第一行 BootROM/SPL 串口打印！**），同时比较 `V(CC1)` 与 `V(CC2)` 高低输出正反插极性位 `SBU_DAM_POL`。
3. **第三级：正反 `0° / 180°` 盲插自动交叉开关（`U_SBU_MUX1 / U_SBU_MUX2`: `TI TMUX136 / RS2252` DPDT 交叉模拟开关）**

| 插入状态与线缆类型 | `CC1 / CC2` 检测态 | `SBU_DAM_EN` | `SBU_DAM_POL` | `C1` (`U_SBU_MUX1`) 物理路由 | `C2` (`U_SBU_MUX2`) 物理路由 |
| :--- | :--- | :---: | :---: | :--- | :--- |
| **普通充电器 / 普通 USB-C 数据线 / 网卡尾线** | 单 `CC` 有效 | `0`（关断） | `X` | **`High-Z` 完全断开隔离** | **`High-Z` 完全断开隔离** |
| **专用尾线 `0°` 正插**（`A5=5.1k, B5=2.2k`） | `V(CC1) > V(CC2)` | `1`（导通） | `0`（直通） | `A8(SBU1) ← UART2_TX`<br>`B8(SBU2) → UART2_RX` | `A8(SBU1) ← CAN0_TX`<br>`B8(SBU2) → CAN0_RX` |
| **专用尾线 `180°` 反插**（`A5=2.2k, B5=5.1k`） | `V(CC1) < V(CC2)` | `1`（导通） | `1`（交叉） | `B8(SBU2) ← UART2_TX`<br>`A8(SBU1) → UART2_RX` | `B8(SBU2) ← CAN0_TX`<br>`A8(SBU1) → CAN0_RX` |

4. **第四级：尾线端极简形态**：`C1` 串口尾线可直接引出 `3.3V TTL (TX/RX/GND)` 或经尾头内置 `CH343P` 转 USB 接开发机；`C2` `CAN-FD` 尾线在 `12.4 × 5.24 × 16.0 mm` 同槽铝插头壳内仅贴装一颗 `3×3 mm` 的 `TCAN1044V-Q1`（由 `C2` `5V VBUS` 供电），直出 `8 Mbps` 差分 `CAN_H / CAN_L / GND`，相比普通 USB 转 CAN 模块降低 **99% 协议栈抖动（小于 `1 µs`）**。

## 三、生产就绪工程资产清单

1. **共享自研 6 层沉金零破板计算主板（`82.00 × 50.60 × 1.00 mm`，`72` 颗器件，`2,181` 段走线，`0 ERC / 0 DRC / 0 未连`）**：
   - KiCad 9 工程：[`../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro`](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro) · [原理图 PDF](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L_Schematic.pdf)
   - 嘉立创直传生产包：[Gerber + 钻孔 ZIP](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L_JLCPCB_Direct_Upload.zip) · [SMT BOM 表](../shared/pcb/para-core-rk3572/BOM_JLCPCB_SMT.csv) · [贴片坐标 CPL](../shared/pcb/para-core-rk3572/CPL_PickAndPlace_mm.csv)
2. **三维机械 CAD（含 `0.55 mm` 跑道形内沉直壁侧舱）、`1:1` CNC 端盖 DXF 与 `$fn=120` 水密 STL**：
   - 参数化总装源码：[`cad/Para_Card_Assembly.scad`](cad/Para_Card_Assembly.scad) · [`1:1 端盖 DXF`](cad/Para_Card_EndCaps_1to1.dxf) · [`水密 STL`](cad/stl)
3. **配套电源/BOM、装机联调与固件**：
   - 电源树与三梯度 BOM 成本核算（1k 量产 **¥182.80**）：[`BOM_PowerTree.md`](BOM_PowerTree.md)
   - 轴向总装、`ParaBoot` 装机、`SBU` 正反盲插串口/CAN 与微缝天线联调 SOP：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md)
   - 全家族系统引导与免驱装机规范：[`../docs/System_Boot_and_OS_Provisioning.md`](../docs/System_Boot_and_OS_Provisioning.md)
   - Linux 主线设备树源码（启用五口 + Wi-Fi 6 + `ParaBoot` 16MB NOR + `CAN0/UART2`）：[`firmware/para-card-rk3572.dts`](firmware/para-card-rk3572.dts) · [已编译 `.dtb`](firmware/para-card-rk3572.dtb) · [全栈 C11/Rust 固件库 `../firmware/`](../firmware/README.md) · [已编译 `.dtb`](firmware/para-card-rk3572.dtb) · [全栈 C11/Rust 固件库 `../firmware/`](../firmware/README.md)
