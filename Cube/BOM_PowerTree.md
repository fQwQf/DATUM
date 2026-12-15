# Para Cube — 电源树、高速通道与成本对比（纯净无内置 KVM 架构）

## 1. 电源树设计（`100 W USB-C PD 3.0 / 20 V` 单口供电，`Para_Cube_Power_SATA_Backplane_4L` `104 × 50 mm`）

| 电源轨 | 转换拓扑 / 核心器件 | 额定输出 | 供电对象与设计要点 |
| :--- | :--- | :--- | :--- |
| `+VBUS_20V` | `GCT USB4105` + `CH224K` 20V PD 3.0 Sink + `SMBJ24CA` TVS | `20 V / 5 A (100 W)` | 背面下排唯一电源接口（精准垂直对齐于上排 `DP 1.4` 正下方 `X = +41.53 mm`），一线直连 100W GaN 充电器 |
| `+SYS_12V` | `TI TPS56837RPAR` 同步降压（`4.7 µH` `SRP7020TA`） | `12.06 V / 6.5 A` | 直供 `Orion O6N`（或量产 `Para-Core-P1` 载板）及 SATA 12V 轨，满载 28W SoC + 双 NVMe + 风扇裕量充沛 |
| `+BUS_5V08` | 第二路 `TI TPS56837RPAR` 同步降压（`3.3 µH` `SRP7020TA`） | `5.081 V / 8.0 A` | 预抬升 `+81 mV` 补偿线损与 eFuse 压降（详见 [`cube-spinup.md`](../docs/engineering/cube-spinup.md)、[`cube-sata-power.md`](../docs/engineering/cube-sata-power.md)） |
| `+BAY1_5V / +BAY2_5V` | 双路独立 `TI TPS25940LRVCR` 电子保险丝（`C_dVdT = 47nF / 100nF`） | 每仓独立限流 + `20ms / 42ms` 错峰缓启 | 硬件级消除双盘同时上电浪涌叠加，单盘短路毫秒级隔离不拉垮主机（详见 [`cube-bay-power.md`](../docs/engineering/cube-bay-power.md)） |

## 2. 为什么保留双 2.5GbE RJ45、砍掉内置第 3 个百兆 KVM 网口？

- **上排双原生 `2.5GbE RJ45`（`PCIe Gen3` 独立网卡）**：满足家庭/团队高速 NAS 的 `802.3ad LACP` `5 Gbps` 链路聚合、或 All-in-One 主路由 + NAS 虚拟化宿主机（`WAN + 2.5G 内网 LAN`）的核心实用刚需。
- **砍掉下排独立百兆 `NanoKVM`（第 3 个 RJ45）**：
  1. **实用性**：`Para Cube` 原生自带 `HDMI + DP 1.4` 与 3 个 USB-A 口，首次装好 Linux/NAS 系统后日常 99.9% 运维均走 SSH / WebUI；偶尔进 UEFI BIOS 直接接屏幕或临时插上随身 **[`Para Hub KVM`](../Hub/README.md)** USB-C 运维坞即可，无需让每台机器常年背负一块百兆小板与多拉一根管理网线。
  2. **散热、体积与美观三重收益**：移除右侧 `NanoKVM` 与内部 HDMI/USB 回环线后，底部 `12015` 静音风扇形成无遮挡垂直冷风通道直吹 `CD8180` 散热鳍片；背板从 `112×58 mm` 缩小 20% 至 `104×50 mm`，整机从 `134×134×74 mm` 回归紧凑的 **`128×128×70 mm`**，背面下排仅剩一颗干净利落的 `100W USB-C PD` 电源口。

## 3. 单台验证与量产物料成本对比（精简内置 NanoKVM 前后）

| 批次与配置口径 | 旧版（内置 `NanoKVM` 第三网口 + `134mm` 壳） | **现行纯净版 `Para Cube`（`128×128×70mm` 紧凑版）** | 单台立省 / 架构收益 |
| :--- | :---: | :---: | :--- |
| **5u 小批实机单价（含 `Orion O6N 32GB` + 铝壳 + 背板）** | ¥2,561 | **¥2,351** | **立省 ¥210 / 台**（砍掉 ¥190 KVM 模块与环回线束，背板缩小 20%） |
| **1k 量产目标 BOM（32GB `Para-Core-P1` 准系统）** | ¥1,361 ($226–$266) | **¥1,290 ($182–$215)** | 多台机器仅需按需共享 1 只外置 `Para Hub KVM` 随身坞 |

## NAS 无头运维可靠性升级（`CR1220` 5 年 RTC + RAID 告警蜂鸣器）

- [`Para_Cube_Power_SATA_Backplane_4L`](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro) 背面维护侧新增免拆硬盘即可更换的 **`MY-1220-03-R` (`LCSC C964819`) `CR1220` 纽扣电池座**（5 年离线 RTC 时间保持）与 **`MLT-5020` (`LCSC C94598`) RAID 降级/超温可静音告警蜂鸣器**。
