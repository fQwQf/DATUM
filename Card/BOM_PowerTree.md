# Para Card（6.80mm 全 USB-C 零缺口版）电源树、DP Alt-Mode 复用与三梯度 BOM 成本模型

## 一、双路 `5V–20V` 无缝供电路径、`C3 DP Alt-Mode` 通道与四口并发功率预算

- **路径 A（`C1: J_USBC_PWR` 全范围供电 / `USB2_OTG0` / `SBU UART2` 口）**：`5V–20V` PD 输入经 `28V` 耐压同步降压器 `TI TPS54302DDCR` (`LCSC C311983`) 稳压至 `5.10 V`，送入双通道理想二极管合路器 `LM66200DRLR`（`U_OR` 通道 1，压降小于 `28 mV`，硬件防倒灌）至系统主母线 `VSYS_5V`；`0.22 F` 贴片超级电容 (`C365847`) + `BAT54C` (`C85095`) 提供 **72 小时断电 RTC 走时**。正常模式下 `C1` 支持 `192.168.7.1` `CDC-NCM` 虚拟网卡装机或经 `FSUSB42UMX` / `CH334R` 接键鼠，按住 `SW_MASKROM` 上电时直通 `RK3572` `MaskRom` 救砖。
- **路径 B（`C3: J_USBC_HUB` 接驳 [`Para Line HDMI`](../Link/README.md)、Type-C 显示器或 [`Para Bit`](../Link/README.md) + [`Para Hub`](../Hub/README.md)）**：`FUSB302BMPX`（`I2C1 0x22`）一方面协商 `PD 3.0 Sink (5V–20V)` 经 `TPS56837RPAR` 降压至 `5.08 V` 送入 `LM66200DRLR` 通道 2 实现 `0 ms` 不掉电切换；另一方面执行 **VESA DisplayPort Alt-Mode (`SVID 0xFF01`) 结构化 VDM 握手**（固件实现见 [`firmware/hal-c/src/fusb302_pd.c`](../firmware/hal-c/src/fusb302_pd.c) 与 `A20OS` `para_pmu_ec.c`），驱动 `TI HD3SS460RHRR / VIA VL171`（`U_DPMUX`）在 **4-Lane `eDP 1.3 / DP 1.2 HBR2 4K@60Hz`**（接 `Para Line HDMI` 或显示器，总线功耗小于 `300 mW`）与 **2-Lane `DP` + `5 Gbps USB3_DRD1`**（接 `Para Hub`）之间自动切换并匹配 `CC1/CC2` 正反插极性。
- **双独立 `5 Gbps` 下行限流与射频微缝**：由 `C1` 供电时，`C2`（`24-Pin USB4110` + `VIA VL160` + `SY6280`）与 `C3`（`24-Pin USB4110` + `HD3SS460` + `SY6280`）各自独立提供受限流保护的 `5V / 1.5A` 输出；前端镀金弹片 `J_ANT_SPG` 激励 `0.50 mm` 微缝天线，`C1 SBU` 经 `33 Ω + USBLC6` 防护直通 `UART2`（兼容寄存器层 [`firmware/hal-c/src/sbu_mux_hal.c`](../firmware/hal-c/src/sbu_mux_hal.c)）。

## 二、方案 A 净 BOM 增减明细与三梯度单机成本（与 `Para Box` 100% 共用 `Para_Core_RK3572_6L`）

相较旧版侧置偏心 `Mini-HDMI` 方案，**方案 A** 在 `Para Card` 上砍除 `J_MHDMI`（`-¥1.80`）与 `U_ESD_HD`（`-¥0.50`），将 `C2/C3` 升级为 `24-Pin GCT USB4110-GF-A`（`+¥1.20`），新增 `U_DPMUX` `HD3SS460RHRR / VL171`（`+¥3.80`）与 `U_U3MUX` `VL160`（`+¥1.60`），**千台量产净增仅 `+¥4.30`**；而在 **[`Para Box`](../Box/README.md)** 上 `U_DPMUX` 与 `U_U3MUX` 直接 `DNP` 免贴，**`Para Box` 零成本增加（`+¥0.00`）且保持 100% 6 层 PCB 共板**：

| 子系统模块 | 核心器件与工艺规格 | 5u 首样单价 | 100u 试产单价 | 1k 量产目标 BOM |
| :--- | :--- | ---: | ---: | ---: |
| **SoC、PMIC 与 RTC 保持** | `Rockchip RK3572` + `RK806-1` + `4× DFE252012` 电感 + `24 MHz` 晶振 + `0.22 F` RTC 超级电容 (`C365847`) | ¥140.00 | ¥77.20 | **¥52.80** |
| **内存、闪存与 `16MB ParaBoot NOR`** | `8GB LPDDR4X-4266` + `64GB eMMC 5.1 HS400` + **`16MB QSPI NOR`**（首样嘉立创基础库 `W25Q128JVSIQ` `C97521` `¥12.85` 免换料费；批量 `GD25Q128ESIGR` `¥6.98` / `ZD25Q128CSIGT` `¥4.30`，严格小于 `¥15` 内置 `2.45 MiB` `A20OS ParaInstaller`） | ¥155.00 | ¥75.00 | **¥54.90** |
| **Wi-Fi 6 / BT 5.4 与微缝馈电** | `BL-M8800DS2 (AIC8800D80)` 屏蔽模组 + Murata 高 Q $\pi$ 匹配 + `TE 2306654-1` 镀金弹片 + `MHF4` | ¥32.00 | ¥21.00 | **¥15.20** |
| **全 C 口高速复用与全档 PD 供电** | `1× 16P USB4105` + **`2× 24P USB4110` (`C5143397`)** + **`HD3SS460/VL171` (`C480069`)** + **`VL160` (`C2841472`)** + `MicroSD` + `CH334R` + `FSUSB42` + `FUSB302B` + `28V TPS54302` + `TPS56837` + `LM66200` + `2× SY6280` | ¥78.00 | ¥31.50 | **¥15.40** |
| **6 层 1.0 mm 沉金零破板裸板与单面 SMT** | `82.0 × 50.6 × 1.00 mm` 6L ENIG（`75` 器件 / `2,264` 线 `0-DRC`，与 `Para Box` 拼板集采，58 台摊平 NRE） | ¥248.00 | ¥59.00 | **¥18.50** |
| **全铝微缝天线 + 居中零缺口侧舱卡壳** | `85.60 × 53.98 × 6.80 mm` 同槽 `#23262A` 铝袖套（`28.0×4.4 mm` 居中沉舱工时缩短）+ 前后 CNC 铝端盖 + PA66 绝缘环 + `6 W/m·K` 导热垫 | ¥290.00 | ¥100.00 | **¥23.50** |
| **标准版裸卡合计（`8GB + 64GB`）** | **全铝 5.8W 被动散热 · 三 C 口含 `4K60 DP Alt-Mode` + `MicroSD` + Wi-Fi 6 · 毛重 ~44 g** | **¥943.00** | **¥363.70** | **¥180.30** |
| **轻量软路由版合计（`4GB + DNP eMMC`）** | **`4GB LPDDR4X + TF 启动 + 16MB A20OS ParaBoot NOR`（0 改板共线贴片）** | **¥885.00** | **¥322.00** | **¥149.30** |
| *可选：同色铝壳 [`Para Line HDMI`](../Link/README.md)* | *定制 `#23262A` `6061-T6` 铝壳 `USB-C → HDMI 2.0b 4K60` 口袋转接短尾（`146.5 mm`），跨全系笔电通用* | *+¥35.00* | *+¥21.50* | ***+¥13.80（套装 ¥194.10）*** |
