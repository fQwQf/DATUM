# Para Box v1.2 — 电源树、高速通道与目标 BOM（RK3572）

## 1. 电源树与 0 ms UPS 架构（任意 5V USB / PD 兼容）

| 电源轨 | 转换拓扑 / 推荐器件 | 额定输出 | 供电对象与设计要点 |
| :--- | :--- | :--- | :--- |
| `+VIN_USB` | USB-C 5 V / PD 5–20 V 宽压输入（ESD + 过压钳位） | 5 V 2 A ~ 20 V 1.5 A | 插笔记本普通 USB-A 口或手机充电器即可满载运行 |
| `+VSYS_UPS` | NVDC 升降压充放电管理（TI BQ25792 / 南芯 SC8886） | 3.5–4.2 V / 4 A | **0 ms 硬件直通切换**：外接断电无缝切入 1S 15 Wh（~4000 mAh）快换锂聚合物电芯 |
| `+VCORE_RK` | 瑞芯微配套多路 PMIC（RK806 / RK809 级） | 多路 DCDC + LDO | RK3572 核心（1 W 典型 / 3.5 W 峰值）、LPDDR4X 与 32 GB eMMC |
| `+3V3_M2` | 高效同步降压（3.3 V / 3 A） | 3.3 V / 3 A | M.2 2280 NVMe + M.2 2230 PCIe Wi-Fi 独立可控断电（支持软件关盘省电） |
| `ISO_3V3`（RS-485 台架） | 川土微 CA-IS3092W 内置隔离转换器，SEL 接 GNDB | 仅供本收发器，外载预算待核 | 3.3 V 主机侧预算见[隔离端口记录](../docs/engineering/box-field-terminal.md)。原候选 B0503S-1WR3 的厂家耐压为 1500 VDC。 |

## 2. 高速通道与工业隔离总线分配（RK3572）

以下为载板要求的并发组合。原厂公开规格确认接口系列，具体 PHY 复用、双 RGMII 引脚分组和 PMIC 时序仍待受控资料或同版参考板核验。[RK3572 原厂规格](https://www.rock-chips.com/a/en/products/RK35_Series/2026/1116/2188.html) · [首板路线](../docs/engineering/compute-platforms.md)

- **Combo Lane #1（PCIe 2.1 x1）**：背面 `M.2 2280 NVMe`（告别树莓派 TF 卡断电损坏）
- **Combo Lane #2（PCIe 2.1 x1）**：背面 `M.2 2230 Wi-Fi 6E/7`（走 PCIe 避免 SDIO 吞吐瓶颈）
- **Combo Lane #3（USB 3.0 OTG）**：前置全功能 `USB-C`（支持 USB Gadget 模拟网卡/HID 键鼠给无头服务器救砖）
- **2× 原生 GMAC（RGMII）**：后置双原生千兆 RJ45（RTL8211F PHY，低发热，适合软路由/旁路由与工控双网隔离）
- **现场隔离目标 2.5 kV**。目前完成 RS-485 独立台架原理图与双层样板布局；整机耐压口径、保护电路和绝缘结构待验证。UART、CAN-FD 与 RS-485 同时工作若共用现场地需七线，七位无源载板已布通，三路并发待有源板验证。[七位装配与线序](../docs/engineering/box-seven-field.md)。[逐针分配与限制](../docs/engineering/box-field-terminal.md)

## 3. 核心物料成本估算（1k MOQ，8 GB + 32 GB eMMC 标配版，不含 NVMe）

下表为 v45 历史规模目标。1／5 台试制使用[人民币小批 BOM](../docs/engineering/pilot-bom.csv)。

| 类别 | 核心物料 | 预估单价 (USD) |
| :--- | :--- | ---: |
| 主控与存储 | RK3572 + 8 GB LPDDR4X（4 GB 减 $6，16 GB 加 $14）+ 32 GB eMMC | $20 – $26 |
| 网络与隔离前端 | 2× RTL8211F + 2.5 kV 隔离电源/数字隔离器 + MCP2518FD + 凤凰端子 | $9 – $12 |
| PCB 与 UPS 电源 | 110×74 mm **6 层常规通孔板** + BQ25792 NVDC + 15 Wh 锂电芯 | $13 – $17 |
| CNC 纯平外壳 | 118×82×18 mm 曜石石墨无鳍 CNC 铝壳（工时比鳍片壳降 35%） | $10 – $14 |
| **合计目标 BOM** | **8 GB + 32 GB eMMC 标配整机** | **$52 – $69** |
