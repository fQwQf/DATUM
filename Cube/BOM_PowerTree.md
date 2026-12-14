# Para Cube — 电源树、PCIe 通道与目标 BOM

## 1. 电源树设计（100 W USB-C PD 3.0 / 20 V 直流输入）

| 电源轨 | 转换拓扑 / 推荐器件 | 额定输出 | 供电对象与设计要点 |
| :--- | :--- | :--- | :--- |
| `+VIN_20V` | USB-C PD 3.0 Sink（CYPD3177 / TPS25751）+ TVS 保护 | 20 V / 5 A (100 W) | 主输入母线，支持标准 100 W GaN 氮化镓充电器 |
| `+VCORE_SOC` | 8 相 DrMOS 降压（复用 Para Book / Para-Core-P1 CD8180 VRM 方案） | 0.75–1.1 V / 45 A | 此芯 P1 (CD8180) 核心供电，满载 28 W 留足瞬态余量 |
| `+3V3_NVME` | 高效同步降压（TPS548B28 或同级 15 A Buck） | 3.3 V / 15 A | 4× M.2 2280 NVMe 独立缓启供电（每槽限流 3.5 A） |
| `+5V_SATA` | TPS56837RPAR 同步降压，两仓各自接电子保险丝 | 约 5.081 V / 8 A | 2× 2.5" SATA3 硬盘（含 15 mm 机械盘启动峰值电流 + 2× USB-A） |
| `+3V3_AON` | 独立低静态电流 LDO/Buck（常电轨） | 3.3 V / 2 A | **开源 BMC/KVM 子系统**、PHY 唤醒、电源键逻辑（主系统关机仍在线） |
| `+12V_FAN` | 升/降压静音 PWM 调速驱动 | 12 V / 0.5 A | 顶盖 120×120×15 mm 4-pin PWM 静音风扇（轻载 0 RPM 停转） |

双盘分配首件采用稳压 5.10 V 输入，各盘独立 TPS259620DDAR 电子保险丝。整机候选共轨已有 KiCad 原理图，两张机内低阻保护板已布线，按各自星形供电的高温盘端预算为 4.785 V，尚待双盘并发实测。[机内低阻保护板](../docs/engineering/cube-bay-power.md)。[共轨原理图、压降及小批成本](../docs/engineering/cube-spinup.md) [双盘供电预算与实测入口](../docs/engineering/cube-sata-power.md)

## 2. 高速总线分配校验（CD8180）
- **PCIe Gen4 x8 上行 → PCIe Gen4 Switch（如 ASMedia ASM2812X / Broadcom PEX88024）**：扇出 **4× M.2 2280 NVMe（每槽 Gen4 x4 / x2 动态分配）**
- **PCIe Gen3 x2**：直连 **ASM1166** 控制器，引出 **2× 原生 SATA3 6Gbps**（无倍增器瓶颈，ZFS/Linux 原生 AHCI 免驱）
- **PCIe Gen3 x1 ×2**：驱动 **2× Intel I226-V / RTL8125BG 2.5GbE** 网卡
- **PCIe Gen3 x1**：驱动 M.2 2230 Wi-Fi 7 无线网卡
- **独立 BMC/KVM**：内接 CD8180 辅助 HDMI/DP 采集 + USB 2.0 OTG HID + UART0 串口 + 100M/1G 独立管理 RJ45

## 3. 核心物料成本估算（1k MOQ，不含用户自购 SSD/HDD）

| 类别 | 核心物料 | 预估单价 (USD) |
| :--- | :--- | ---: |
| 主控与内存 | CD8180 + 32 GB LPDDR5（64 GB 版本 +$55） | $115 – $130 |
| 高速桥片与网络 | PCIe Switch + ASM1166 + 2× 2.5GbE + BMC/KVM 子系统 | $38 – $46 |
| PCB 与供电 | 142×142 mm 10 层 HDI + 8 相 VRM + PD 100W + 连接器 | $35 – $42 |
| 结构与散热 | 156×156×68 mm CNC 曜石石墨铝壳 + 双 2.5" 减震抽屉 + 120 mm 静音扇 | $38 – $48 |
| **合计目标 BOM** | **32 GB 准系统（不含硬盘）** | **$226 – $266** |
