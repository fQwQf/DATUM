# Para Card（工程目录 `Card/`）

> **产品定位**：严格遵循 **ISO/IEC 7810 ID-1 标准银行卡投影尺寸（`85.60 × 53.98 mm`）**、厚度仅 **`6.80 mm`**（整机体积 `31.4 cm³`，重约 `44 g`，比主流智能手机更薄且面积仅为其一半）、内置 **全铝微缝 Wi-Fi 6 + BT 5.4** 与 **全 C 口零缺口纯净架构（尾端 `3× USB-C` + 侧舱绝对居中 `MicroSD`）** 的无电池随身 `A20OS` / Linux / `4 TOPS` NPU 计算卡。  
> **四大核心工程突破**：
> 1. **方案 A 全 USB-C 零缺口架构（彻底取消侧边偏心 `Mini-HDMI`，100% 保持与 `Para Box` 6 层共板）**：针对 `RK3572` 原生无片内 `USBDP Combo PHY` 的硅片边界，将 `RK3572` 片内 `HDMI 2.1 / eDP 1.3 Combo TX PHY` 锁定于原生 **`4-Lane eDP 1.3 / DisplayPort v1.2 HBR2`（`4 × 5.4 Gbps`，满血 `3840×2160@60Hz`）** 模式，在主板正面集成 `3.5×5.5 mm` 无源交叉多路复用器 **`TI HD3SS460RHRR / VIA VL171`**（`U_DPMUX`，立创 `C480069`）与 `C2` 正反盲插复用器 **`VIA VL160`**（`U_U3MUX`，立创 `C2841472`），将 `4K@60Hz` 视频与 `5 Gbps USB3_DRD1` 汇入尾端 **`24-Pin` 全功能 `C3` 口**（`GCT USB4110-GF-A`，立创 `C5143397`）。装入 **[`Para Box`](../Box/README.md)** 时仅需将 `U_DPMUX / U_U3MUX` 设为 `DNP` 免贴即可由载板直出原生 `HDMI 2.1`，两机 **100% 共用同一套 [`Para_Core_RK3572_6L`](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro)** Gerber 与钢网（`75` 颗器件，`2,264` 段走线，`0 ERC / 0 DRC / 0 未连`），标准版千台 BOM 仅 **`¥180.30`**（轻量软路由版 **`¥149.30`**）；
> 2. **侧壁 `Y = 0.00 mm` 绝对居中零缺口跑道沉舱**：移除高度 `3.08 mm` 的偏心表贴 `Mini-HDMI` 后，左侧 `-X` `0.55 mm` 跑道内沉直壁侧舱精简至紧凑规整的 **`28.00 × 4.40 mm`**，防误触电源/救急键 `SW_PWRON`（`Z = -1.00 mm`）、`MaskRom` 针孔（`Z = +5.00 mm`）与平齐自弹 `MicroSD` 槽（`Z = +15.00 mm`）**100% 严格落于机身厚度几何中线 `Y = 0.00 mm`**，上下外壁连续完好、零破壁缺口，同时 `-X` 尾部盲孔 `M1.6` 螺纹柱得以加长至 **`13.80 mm`**，大幅提升后盖锁紧强度；
> 3. **免拓展坞通吃四大主力场景 + 配套 [`Para Line HDMI`](../Link/README.md)**：① 直连任意 USB-C 便携屏/桌面显示器（一线 `4K60 + PD` 反向受电），或插入同槽 `#23262A` 阳极铝壳 **[`Para Line HDMI`](../Link/README.md)**（`146.5 mm` `USB-C → HDMI 2.0b 4K60` 口袋转接短尾，`1k ¥13.80`）直连任何传统 HDMI 显示器/电视；② **`C3` 共面直插 [`Para Bit`](../Link/README.md) + [`Para Hub`](../Hub/README.md)**（通过 `FUSB302B` 自动协商 VESA `Pin Assignment D` 同步跑满 `2-Lane DP 视频 + 5 Gbps USB3 + 2.5GbE + 100W PD`）；③ **`C2 + C3` 双独立 `5 Gbps` 总线**双 `2.5GbE` 线速软路由 + Wi-Fi 6 AP；④ **`C1` 一线通供电 + `192.168.7.1` 免驱虚拟网卡装机 + `SBU UART2 1.5 Mbps` 硬件串口**；
> 4. **全铝同材 + 前端铝盖 `0.50 mm` 绝缘微缝谐振天线（零外露异材拼接）**：袖套（`6063-T5`）与前后端盖（`6061-T6`）100% 同槽 `#23262A` 曜石黑阳极氧化，前端 `0.50 mm` 谐振微缝独占 `-Z` 净空端，远离后半段全部有线接口宽带噪声。

![Para Card 6.80mm 全 USB-C 零缺口方案 A 1:1 CAD 光追渲染图](../docs/renders/Para_Card_5Port_Cycles_Render.png)
> *Para Card（85.60 × 53.98 × 6.80 mm 全 USB-C 零缺口版）：左起为 ISO 标准银行卡、桌面共面合体态（Para Card + Para Bit + Para Hub）、尾端 3× USB-C 与 -X 28.00×4.40 mm Y=0.00mm 绝对居中零缺口跑道侧舱特写、前端 0.50mm 微缝 Wi-Fi 6 天线端盖，前景及右侧为 2,264 线 0-DRC 共享主板 Para_Core_RK3572_6L 与 Para Line HDMI / Para Console Tail*

## 一、全 USB-C 四口拓扑、`RK3572 eDP → DP Alt-Mode` 架构与居中侧舱设计

### 1. 接口功能分配与 VESA DP Alt-Mode 双模式动态切换

| 物理位置 | 接口标识 | 连接器与复用芯片 | 映射 `RK3572` 原生控制器与机械基准 | 主力场景分工 |
| :--- | :--- | :--- | :--- | :--- |
| **`+Z` 后短边左** | **`C1`** (`J_USBC_PWR`) | `16-Pin` `GCT USB4105-GF-A` (`C2765186`) + `28V TPS54302DDCR` | `5V–20V` 全档 PD 输入 + `USB2_OTG0` (`192.168.7.1` `CDC-NCM` / `Tow-Boot UMS` / `MaskRom`) + 无源防护 `SBU UART2 (1.5 Mbps)`；`X = -15.50 mm, Z_port = 4.18 mm` | 供电输入 + 一线通网页装机 + 接键鼠 + [`Para Console Tail`](../Link/README.md) 底层硬件串口 |
| **`+Z` 后短边中** | **`C2`** (`J_USBC_DRD0`) | **`24-Pin` `GCT USB4110-GF-A` (`C5143397`)** + **`VIA VL160` (`C2841472`)** | **独立原生 `USB3_DRD0 (5 Gbps)` 正反盲插** + `USB 2.0` + `SY6280` `5V/1.5A` 独立限流供电；`X = -1.75 mm, Z_port = 4.18 mm`（左右间距 **`13.75 mm`**） | 软路由独立 `2.5GbE WAN` / 高速 NVMe 外设口 |
| **`+Z` 后短边右** | **`C3`** (`J_USBC_HUB`) | **`24-Pin` `GCT USB4110-GF-A` (`C5143397`)** + **`TI HD3SS460RHRR / VIA VL171` (`C480069`)** + `FUSB302BMPX` | **原生 `eDP 1.3 (DP v1.2 HBR2 4K@60Hz)` + 独立原生 `USB3_DRD1 (5 Gbps)` + `20V PD 3.0 DRP` & `SVID 0xFF01` VDM**；**`X = +12.00 mm, Z_port = 4.18 mm`**（激光银环基准口） | ① **Pin Assignment `C`（4-Lane DP）**：插 **[`Para Line HDMI`](../Link/README.md)** 或 C 口屏直出满血 `4K@60Hz`；<br>② **Pin Assignment `D`（2-Lane DP + USB3）**：经 **[`Para Bit`](../Link/README.md)** 直插 **[`Para Hub`](../Hub/README.md)** 同步传输视频与 `5 Gbps` 数据 |
| **`-X` 左长边侧舱** | **`SW_PWRON` + `MaskRom` + `MicroSD`** | 侧按微动 + `0.95 mm` 针孔 + 自弹 TF 座（高度 `≤ 1.45 mm`） | **原生 `SDMMC0 (UHS-I)`** + `PMIC PWRON`（短按软关机/长按 4s 进 `A20OS ParaInstaller`/6s 进 `Tow-Boot UMS`）；**严格居中 `Y = 0.00 mm`**，`Z = -1.00 / +5.00 / +15.00 mm` | 免电脑插 TF 卡引导/刷机、物理在场授权确认与底层 `MaskRom` 救砖 |

### 2. 侧壁 100% 居中零缺口几何验证

`Para Card` 总厚 `6.80 mm`、上下边角圆弧半径 `R = 2.20 mm`。原侧置 `Mini-HDMI` 表贴高度达 `3.08 mm`（顶面达 `Y = +2.28 mm`），且叠加孔位旋转误差后曾切穿上下面壁形成缺口。升级**方案 A** 后，侧边仅保留超薄 `MicroSD`（开口高 `1.64 mm`，指腹退卡浅槽高 `2.24 mm`）、`SW_PWRON`（`Ø2.10 mm`）与 `SW_MASKROM`（`Ø0.95 mm`）：

$$\Delta y = \sqrt{R^2 - (R - \delta)^2} = \sqrt{2.20^2 - (2.20 - 0.55)^2} = 1.455\text{ mm} \implies H_{\text{flat}} = 2.40 + 2 \times 1.455 = \mathbf{5.31\text{ mm}}$$

在 `28.00 × 4.40 mm`（内平底 `26.90 × 3.30 mm`）的 `0.55 mm` 内沉跑道平面内，三个开孔全部严格对称分布于 **`Y = 0.00 mm`** 中线，最大开孔上下边界（`Y = ±1.12 mm`）距离沉台平底边缘（`Y = ±1.65 mm`）及机身顶底面（`Y = ±3.40 mm`）留有 **`2.28 mm` 完整实体铝壁**，彻底消灭上下缺口与偏心视觉违和感。

## 二、`C1 SBU` 无源保护硬件串口（`Mark #1` 朝上直通 `1.5 Mbps UART2`）

经过整机减法优化，`Para_Core_RK3572_6L` 砍除了 5 颗专用于双口 `SBU` 翻转的模拟芯片，将工业隔离 `CAN-FD / RS-485` 归口至 `2.5 kV` 隔离的 **[`Para Hub Iso`](../Hub/README.md)**，同时在 `C1` 口保留极简高可靠的 **`33 Ω` 限流阻尼 + `USBLC6-2SC6` TVS 防护直通 `RK3572 UART2 (1.5 Mbps)`**：

1. **普通充电线 / 数据线 100% 安全兼容**：标准 USB-C 充电线与 C-to-C 数据线的 `SBU1/SBU2` 悬空，插入任何充电器或电脑均无电气干扰。
2. **插上 [`Para Console Tail`](../Link/README.md)（`Mark #1` 激光徽标朝上）即获 `t = 0 ms` 冷启动串口**：一根线同时向 `C1` 供电并将 `BootROM -> TPL/SPL -> ParaBoot -> A20OS / Linux` 第 0 字节日志通过免晶振 `CH343P` 送入开发机终端。

## 三、生产就绪工程资产清单

1. **共享自研 6 层沉金零破板计算主板（`82.00 × 50.60 × 1.00 mm`，`75` 颗器件，`2,264` 段走线，`0 ERC / 0 DRC / 0 未连`）**：
   - KiCad 9 工程：[`../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro`](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro) · [原理图 PDF](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L_Schematic.pdf)
   - 嘉立创直传生产包：[Gerber + 钻孔 ZIP](../shared/pcb/para-core-rk3572/Para_Core_RK3572_6L_JLCPCB_Direct_Upload.zip) · [SMT BOM 表](../shared/pcb/para-core-rk3572/BOM_JLCPCB_SMT.csv) · [贴片坐标 CPL](../shared/pcb/para-core-rk3572/CPL_PickAndPlace_mm.csv)
2. **三维机械 CAD（`28.00 × 4.40 mm` `Y = 0.00 mm` 居中零缺口跑道侧舱）、`1:1` CNC 端盖 DXF 与 `$fn=120` 水密 STL**：
   - 参数化总装源码：[`cad/Para_Card_Assembly.scad`](cad/Para_Card_Assembly.scad) · [`1:1 端盖 DXF`](cad/Para_Card_EndCaps_1to1.dxf) · [`水密 STL`](cad/stl)
3. **配套电源/BOM、装机联调与软硬件协同固件**：
   - 电源树与双 SKU 三梯度 BOM 成本核算（标准版 `1k` **¥180.30** / 软路由版 **¥149.30**）：[`BOM_PowerTree.md`](BOM_PowerTree.md)
   - 轴向总装、`A20OS ParaInstaller` 装机与 `C3 DP Alt-Mode 4K60` 联调 SOP：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md)
   - 全家族系统引导与免驱装机规范：[`../docs/System_Boot_and_OS_Provisioning.md`](../docs/System_Boot_and_OS_Provisioning.md) · [`A20OS` 协同架构](../docs/A20OS_Para_CoDesign_Architecture.md)
   - 设备树源码（启用 `edp_dp0 → C3 HD3SS460/VL171 DP Alt-Mode 4K60` + 双独立 `USB3` + Wi-Fi 6 + `16MB NOR`）：[`firmware/para-card-rk3572.dts`](firmware/para-card-rk3572.dts) · [已编译 `.dtb`](firmware/para-card-rk3572.dtb) · [全栈 C11/Rust 固件库 `../firmware/`](../firmware/README.md)
