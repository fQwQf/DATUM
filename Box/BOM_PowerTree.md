# Para Box — 电源树、高速通道与成本对比（RK3572 纯净主机 + 外置 `Para Hub` 架构）

## 1. 电源树与 0 ms 硬件级 UPS 架构（`Para_Box_UPS_Power_4L`，`90.0 × 27.0 mm`）

| 电源轨 | 转换拓扑 / 核心器件 | 额定规格 | 供电对象与设计要点 |
| :--- | :--- | :--- | :--- |
| `+VBUS_IN` | `GCT USB4105` + `CH224K` PD 诱骗 + `SMBJ24CA` TVS | `5V–12V / 3A (36W)` | 后置中轴 USB-C PD 输入（垂直对齐于 `HDMI 2.1` 正下方），兼容任意 5V 手机头或 12V/20V PD 充电器 |
| `+VSYS_UPS` | `TI BQ25798RQMR`（29 脚 VQFN NVDC 升降压充放电管理） | `3.5V–4.35V / 5A` | 外部拔电 **0.00 ms** 无缝由内置 `15.02 Wh`（`3.85V` 1S）锂电接管；`I2C` 上拉直连 `1.8V` 对接 `R3572A` `I2C2` |
| `+OUT_12V` | `TI TPS61089RNRR`（同步升压，`1.5 µH` `SRP7020TA`） | `12.12 V / 2.5 A (30W)` | 经 45 mm `JST-PH 4P` 短线直供 `Firefly R3572A` `J2 DC_IN`（实测整机典型功耗仅 `2.2–4.5 W`，满电续航 `3.5–7 h`） |
| `+VCORE / +3V3_M2` | `R3572A` 板载 PMIC 与同步降压 | 多路 DCDC | `RK3572` 核心、4G/8G LPDDR4X、eMMC、`M.2 2280 NVMe` 与双原生千兆 `RTL8211F` PHY |

- **台架验证参考**：`CS-CAS310SL.1`（`3.85 V / 15.02 Wh`）配 `BQ25798RQMR`（[芯片手册](https://www.ti.com/lit/ds/symlink/bq25798.pdf) · [评估板](https://www.ti.com/tool/BQ25798EVM) · [未来电池包边界](../docs/engineering/future-battery.md)）。首次上电务必在空载下核验 `12.12 V` 输出与 `NTC` 极性。

## 2. 为什么保留双千兆 RJ45、外置 7 位凤凰端子？

- **双原生千兆 RJ45（`RK3572` 双独立 RGMII GMAC，非 USB 转接）**：构成软路由 / 防火墙（`WAN + LAN`）、工业实验台（外网 SSH + 内网机器人/PLC 专网硬件物理隔离）与高可用双上联的核心刚需（[原厂规格](https://www.rock-chips.com/a/en/products/RK35_Series/2026/1116/2188.html) · [平台对比](../docs/engineering/compute-platforms.md)）。
- **7 位 `2.5 kV` 隔离凤凰端子外置为 [`Para Hub Iso`](../Hub/README.md)**：剥离内置隔离板后，`Para Box` 体积从 `320 cm³` 直降至 **`220.5 cm³`（`102 × 92 × 23.5 mm`，缩减 31.1%）**，省去机内 `20P + 3P` 排线与电平转换电路；需要 `CAN-FD / RS-485 / 隔离 UART` 的用户插入 `Para Hub Iso` 即可跨全系 4 款主机复用（早期台架记录见 [`box-seven-field.md`](../docs/engineering/box-seven-field.md)、[`box-field-terminal.md`](../docs/engineering/box-field-terminal.md)）。

## 3. 单台验证与量产物料成本对比（剥离内置凤凰端子前后）

| 批次与配置口径 | 旧版（内置隔离凤凰端子双 PCBA） | **现行纯净版 `Para Box`（单块 `90×27mm` UPS PCBA）** | 单台立省 / 架构收益 |
| :--- | :---: | :---: | :--- |
| **5u 小批实机单价（含 `R3572A` + 15Wh 电池 + CNC 铝壳）** | ¥1,342 | **¥1,182** | **立省 ¥160 / 台**（体积缩减 31.1%，少打样 1 块 PCBA 与 2 条排线） |
| **1k 量产目标 BOM（8GB + 32GB eMMC 一体 6L 板）** | ¥337 ($47–$55) | **¥315 ($44–$51)** | 90% 桌面/软路由用户免交工业隔离器件税；选配 `Para Hub Iso` 仅 ¥69–¥168 |

## 同板双 SKU 策略（无电池标准版 vs. `0ms UPS` 版）与挂墙/蜂鸣器升级

- **无电池标准版（Standard Battery-Free Edition）**：`BQ25798RQMR`、`L_CHG` 与 `15.02 Wh` 锂电仓在 `Para_Box_Carrier_4L` 上标记 `DNP`，贴装 `R_UPS_BYP` (`1206 0Ω`) 由 `12V PD` 直通供电，`1k` 整机 BOM 直降至 **`¥246.00`**（立省 `¥63`，且全球快递按普货直发，零 `UN38.3` 锂电危险品运费）。
- **`0ms UPS` 不间断版（UPS Edition）**：完整贴装 `BQ25798RQMR + 15.02 Wh` 快拆锂电，`1k` 整机 BOM **`¥309.00`**。
- **新增无头运维硬件**：板载 `MLT-5020` (`C94598`) 可静音市电断电/刷机完成告警蜂鸣器 + 机壳底面 `60.0 mm` 间距双十字挂墙孔（`+¥0` 成本）。
