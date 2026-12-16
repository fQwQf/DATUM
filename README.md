# Para 开源硬件计算机家族

> **设计哲学**：继承经典工程工具机的实用主义、可维修性与用户完全控制权（`A20OS` / 主线 Linux / 标准 UEFI 透明、单把 `Torx T5/T6` 螺丝刀零胶水 3 分钟单面快拆、跨机型核心卡复用与长生命周期维护），摒弃一切异材拼接补丁、固定易折尾巴线、冗余接口堆砌与落灰天窗。  
> **统一产品矩阵**：全家族品牌统一为 **Para**（统一 `#23262A` 180# 哑光曜石黑阳极氧化铝与左上角左对齐 `1 : 0.618` 代码行黄金比例 **`Mark #1` 原铝激光徽标**），包含 **5 款纯粹主机** —— **Para Card**（[`Card/`](Card/README.md)）、**Para Box**（[`Box/`](Box/README.md)）、**Para Cube**（[`Cube/`](Cube/README.md)）、**Para Book Lite**（[`A14/`](A14/README.md)）、**Para Book**（[`P15/`](P15/README.md)），**3 款职责正交的零前螺丝拓展坞**（[`Hub/`](Hub/README.md)：**Para Hub** 纯轴向对称 `10G+2.5GbE` 桌面坞、**Para Hub Iso** `2.5 kV` 工业现场总线坞、**Para Hub KVM** 便携 BIOS 级救援坞），以及 **4 款模块化连接件**（[`Link/`](Link/README.md)：**Para Bit** 自研 4L 刚性公粒、**Para Line** `120 mm` 定制铝头扁平 FPC 短线、**Para Line HDMI** `146.5 mm` 同色铝壳 `USB-C → HDMI 4K60` 短尾、**Para Console Tail** 串口调试尾）。

![Para 开源硬件计算机家族 1:1 真实 CAD 全家福渲染图](docs/renders/Para_Full_Family_Portrait_Cycles_Render.png)

![Para Book 防侵权无槽纯平改进与 Para Hub 方案 A 纯轴向对称重构专项核验](docs/renders/Para_Book_and_Hub_Upgrade_Showcase.png)
> *Para 家族 1:1 毫米级真实 CAD 光追全家福与最新结构/0-DRC 实板核验图板（五款主机 + 三款零前螺丝 Para Hub + 模块化 Para Link 连接件；全部 16 幅分机型多视角与微距大图见 [`docs/renders/`](docs/renders/README.md)）*

## 一、五款纯粹主机 + 三款 `Para Hub` 拓展坞 + `Para Link` 互连生态总表

| 正式产品名 | 目录代号 | 核心平台与散热/射频 | 精确三围与工业设计特征 | 核心硬件与纯净接口配置 | 5u/100u → 1k 量产目标 |
| :--- | :---: | :--- | :--- | :--- | ---: |
| **Para Card**<br>（全 USB-C 零缺口版） | [`Card/`](Card/README.md) | 自研 `Para-Core-RK3572`（与 `Box` 零破板共板）<br>`5.8 W` 全铝散热 + **`0.50 mm` 谐振微缝天线** | **`85.60 × 53.98 × 6.80 mm`**（`31.4 cm³`）<br>`-X` `28×4.4 mm` `Y=0` 居中零缺口侧舱 ~44 g | `RK3572 + 4G/8G + 64G + 16M ParaBoot + Wi-Fi 6`；尾端 `3× USB-C`（`C3 DP Alt-Mode 4K60 + 5Gbps`、`C2 5Gbps`、`C1 20V PD/CDC-NCM/UART2`）+ 居中 `MicroSD` | **¥460** → **¥149.3 / ¥180.3** |
| **Para Box** | [`Box/`](Box/README.md) | 自研 `Para-Core-RK3572` + 4L 沉板载板<br>（兼备 `Firefly R3572A` 现货实机版） | **自研超薄 `102 × 88 × 17.5 mm`**（`157 cm³`）<br>现货实机版 `102 × 92 × 23.5 mm` | 双原生千兆沉板 RJ45（上下 `3.35 mm` 对称铝梁）+ Wi-Fi 6 + HDMI 2.1 + 双 USB 3.0 + M.2 2280 + 可选 `15.02 Wh` `BQ25798` `0ms` UPS + 封闭盲槽挂墙孔 | **¥680 / ¥1,182** → **¥246 / ¥309** |
| **Para Cube** | [`Cube/`](Cube/README.md) | 此芯 P1 `CD8180`（12 核 ARMv9.2）<br>`5.0 mm` 底部暗影进风 + **仅背部 28 鳍竖向排风** | **`128.0 × 128.0 × 70.0 mm`**（`1,147 cm³`）<br>前/左/右/顶 100% 零开缝一体铝筒 + 平嵌磁吸顶盖 | `Orion O6N / Para-Core-P1` + 双 2.5" SATA 免工具抽屉（`1.4s` 错峰上电）+ 双 NVMe + 双 2.5GbE + 免拆盘 `CR1220` RTC 电池座与告警蜂鸣器 | **¥2,351** → **¥1,290** |
| **Para Book Lite** | [`A14/`](A14/README.md) | Rockchip `RK3588`<br>纯无风扇（`8–18 W` + `1.0 mm` 铜 VC 直触） | **`308 × 218 × 11.8→10.4 mm`**<br>`0.45 mm` 微探唇零凹槽前脸 + 全宽纯平下边框 + `180°` 共面 | `14.0"` 3:2 2.8K；`62×45 mm` 实铣窗核心子卡 + `220×60 mm` 4L 母板（`STM32G431GBU6` `A20OS` SLIP EC + `ES8388` + 直边霍尔）+ 左右快拆双 C/耳机小板 | **¥3,180** → **¥1,452**（准系统） |
| **Para Book** | [`P15/`](P15/README.md) | 此芯 P1 `CD8180`<br>`35 W` 双静音涡轮 + 背部双侧 `13` 鳍封闭框格栅 | **`348 × 238 × 16.8 mm`**<br>`0.45 mm` 微探唇零凹槽前脸 + 全宽纯平盲槽下边框 | `15.3"` 16:10 120 Hz（`+0.35 mm` 防压槽）；共享 `Para-Core-P1` + `240×92 mm` T 型 6L 母板（`STM32G431GBU6` SLIP EC）+ `320 mm` 键盘 + 双 M.2 2280 | **¥4,010** → **¥1,936**（准系统） |
| **Para Hub**<br>（纯轴向 `10G+2.5G` 桌面坞） | [`Hub/`](Hub/README.md) | `VL822-Q7 + VL103R + RTL8156BG` 双面 4L<br>（方案 A 前后纯轴向对称 · 左右两侧壁零开孔） | **`68.00 × 42.00 × 13.00 mm`**（`37.1 cm³`，`1.619:1`）<br>零前螺丝 · 全接口 `Y = 0.00 mm` 立面正中 | **前端 `-Z` 镜像对称 `2×10G USB-A + 中置 10G USB-C + 状态灯`**；**后端 `+Z` `Host-C + 2.5GbE RJ45 + HDMI 4K60 + 100W PD`**，免除侧铣二次装夹 | **¥188** → **¥78.5** |
| **Para Hub Iso** | [`Hub/`](Hub/README.md) | `CH342F + ISO7741F + ADM2587E + TCAN1044V`<br>（零前螺丝 · 与 `KVM` 共用 `32×10.5` 挤型铝模） | **`56.00 × 32.00 × 10.50 mm`**（`18.8 cm³`）<br>中腰 `2.5 kV` 隔离刻线 · 圆角安全内移螺钉 | `52.4×28.6×1.0 mm` 2L（保留 `7.00 mm` 全层无铜隔离沟）：`USB-C` 转 `2.5 kV` 隔离 `CAN-FD + RS-485 + UART` 7 位菲尼克斯端子 | **¥158** → **¥65.0** |
| **Para Hub KVM** | [`Hub/`](Hub/README.md) | `MS2109 UVC + CH9329 HID` 双面 2L<br>（零前螺丝 · 与 `Iso` 共用 `32×10.5` 挤型铝模） | **`44.00 × 32.00 × 10.50 mm`**（`14.8 cm³`）<br>拇指级免驱带外 BIOS 救援坞 | 控制端 `USB-C`（免驱 `1080p60` UVC 视频采集 + 硬件键鼠 HID 注入）→ 被控服务器 `HDMI IN + USB-C HID` | **¥138** → **¥52.0** |
| **Para Bit / Line / Line HDMI / Console Tail** | [`Link/`](Link/README.md) | `Para Bit` 自研 4L + `Para Line` 24 芯 FPC<br>`Para Line HDMI` `CS5265AN/GSV2201D` + `Console Tail` | 公粒 `12.4×5.24×5.0 mm` · 短线 `120.0 mm`<br>HDMI 短尾 `146.5 mm` · 串口尾 `24×13×6.8 mm` | `20Gbps + DP 1.4 + 100W` 刚柔互连 + 同槽 `#23262A` 铝壳 `USB-C → HDMI 2.0b 4K60 HDR` + 中空镀金公头 `CH343P` 调试器 | `1k`：**¥4.8 / ¥12.5 / ¥13.8 / ¥9.5** |

## 二、当前工程成熟度与可制造性边界（实事求是口径）

仓库内全部 **18 块生产与模块化核心 PCB 均通过原生 KiCad 9.0.8 `0 ERC / 0 DRC / 0 未连`**，且 **[`firmware/`](firmware/README.md) 与 [`fQwQf/A20OS`](docs/A20OS_Para_CoDesign_Architecture.md) 协同构建的 C11 HAL、`STM32G431GBU6` Cortex-M4F `A20OS` SLIP 笔记本 EC、Rust 2021 `ParaBoot` `16 MB` QSPI NOR 救急系统及 6 份主机 `.dtb` 均通过交叉编译与仿真自检**（详见[项目交接与成熟度审计](项目交接.md)）：

| 资产层级 | 当前已完成内容 | 现在能否直接外发生产？ | 距离最终千台量产（MP）的剩余工作 |
| :--- | :--- | :--- | :--- |
| **1. 立即可投嘉立创双面 SMT + CNC 打样的 100% 真实焊盘工程** | `Para_Hub_4L`（`638` 线）、`Para_Hub_Iso_2L`、`Para_Hub_KVM_2L`、`Para_Bit_Coupler_4L`、`Para_Console_Tail_2L`、`Para_Box_UPS_Power_4L`、`Para_Box_Field_Cartridge_2L`、`Para_Cube_Power_SATA_Backplane_4L`、`Para_Shared_USBC_Service_2L`、`Para_A14_Perimeter_Host_4L`、`Para_P15_Perimeter_Host_6L` + 全系 `$fn=120` 水密 STL / `1:1` DXF + `Para Line / Line HDMI` OEM 图纸 | **可立即外发嘉立创 SMT 贴片、6063/6061 阳极 CNC 打样与线束厂定制包壳** | 首轮样机实测热稳态、双盘错峰起转、`Para Bit` 20Gbps 眼图、PD 100W 透传温升与 `2.5 kV` 耐压 |
| **2. 自研无线计算核心与单排沉板载板工程（`Para Card` + 自研超薄 `Para Box`）** | `Para_Core_RK3572_6L`（`82×50.6 mm` 6L，含 `HD3SS460/VL171` `C3` DP Alt-Mode + `AIC8800D80` 微缝馈电，`75` 器件 / `2,264` 段走线 `0-DRC`）+ `Para_Box_Carrier_4L`（`98×83.6 mm` 4L，`853` 段走线 `0-DRC`） | **载板、电源路径与射频/接口外围已达真实焊盘级**；核心板 SoC/DDR/eMMC 为全网格逃逸验证板（**不可直接贴装 BGA 量产芯片**） | 获取 Rockchip `RK3572` 原厂 NDA 球位图完成 `LPDDR4X-4266` 等长 SI 签核，并用矢量网分调谐 `0.50 mm` 微缝天线 $\pi$ 匹配网络 |
| **3. 笔记本高密 SoC 子卡与供应链总模型（`Para Book Lite` + `Para Book`）** | `Para_A14_Core_Subcard_6L`（自带 `19.05×22.85 mm` 实铣直触窗）、共享 `Para_Core_P1_CD8180_HDI`、[笔记本供应链与寻源总规范](docs/Laptop_Supply_Chain_and_Sourcing.md)、[8 页工程总规范 PDF](docs/Para_Family_Engineering_and_Manufacturing_Spec.pdf)、[6 页主 BOM 与 CPL Excel](docs/engineering/Para_Family_Master_BOM_and_CPL.xlsx) | 外围母板、快拆 C 口小板与台架供电/屏口试板可立即嘉立创 SMT | 获取 `RK3588` / 此芯 `CD8180` 原厂 NDA BGA 球位与 DDR Training 签发二进制，完成 2 万次转轴寿命与无线电/安规认证 |

## 三、仓库目录导航与 8 道自动化工程门禁

- **[`Card/`](Card/README.md)**：`85.60×53.98×6.80 mm` 方案 A 全 USB-C 零缺口全铝微缝天线信用卡电脑
- **[`Box/`](Box/README.md)**：`102×88×17.5 mm` 沉板双千兆、盲孔齐平电源键、可选 `0ms UPS` 边缘主机
- **[`Cube/`](Cube/README.md)**：`128×128×70 mm` 全高无缝一体袖套、底部暗影进风 + 背部 28 鳍排风 12 核桌面工作站/混闪 NAS
- **[`A14/`](A14/README.md)** & **[`P15/`](P15/README.md)**：**Para Book Lite** 与 **Para Book**（零凹槽防侵权 `0.45 mm` 微探唇、全宽纯平盲槽屏幕下边框、`STM32G431GBU6` `A20OS` SLIP EC）
- **[`Hub/`](Hub/README.md)** & **[`Link/`](Link/README.md)**：三款零前螺丝拓展坞（含 `68×42×13 mm` 纯轴向对称 **Para Hub**）与四款互连配件
- **[`firmware/`](firmware/README.md)** & **[`docs/A20OS_Para_CoDesign_Architecture.md`](docs/A20OS_Para_CoDesign_Architecture.md)**：`A20OS × Para` `3.96 MiB` QSPI NOR 自包含救急系统、`ParaBoot`、`STM32G431GBU6` SLIP EC 与 6 份主机 `.dtb`
- **[`shared/`](shared/README.md)** · **[`prototypes/`](prototypes/README.md)** · **[`docs/`](docs/README.md)** · **[`tools/`](tools/README.md)**

```bash
# 一键执行 8 道全栈门禁：18/18 块 KiCad 9 0-DRC + 6 份 DTB 编译 + ARM64 QEMU 自检 + STM32G431 A20OS EC 校验 + ParaBoot 16MB NOR + A20OS Manifest + 879 处相对链接零断链 + 命名与仓库洁净度
python3 tools/verification/verify_para_repo.py
```
