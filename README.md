# Para 开源硬件计算机家族

> **设计哲学**：继承经典工程工具机的实用主义、可维修性与用户完全控制权（Linux / 标准 UEFI 透明、单把 `Torx T5/T6` 螺丝刀零胶水 3 分钟单面快拆、跨机型核心卡复用与长生命周期维护），摒弃一切异材拼接补丁、固定易折尾巴线、冗余接口堆砌与落灰天窗。  
> **统一产品矩阵**：全家族品牌统一为 **Para**（统一采用左上角左对齐 `1 : 0.618` 代码行黄金比例 **`Mark #1` 原铝激光徽标**），包含五款纯粹主机 —— **Para Card**（`Card/`）、**Para Box**（`Box/`）、**Para Cube**（`Cube/`）、**Para Book Lite**（`A14/`）、**Para Book**（`P15/`），跨全系即插即用的四款三分区零前螺丝超紧凑拓展坞 **Para Hub**（`Hub/`：**Para Hub** `8.4mm` 刀锋基础款、**Para Hub** `2.5GbE` 满血款、**Para Hub Iso** `2.5kV` 工业隔离款、**Para Hub KVM** 拇指救援款），以及模块化刚柔连接件 **Para Link**（`Link/`：**Para Bit** 自研 4L 刚性公粒 + **Para Line** `120mm` 定制铝头扁平 FPC 短线 + **Para Line HDMI** `146.5mm` 定制铝壳 `USB-C → HDMI 4K60` 口袋短尾）。

![Para 开源硬件计算机家族 1:1 真实 CAD 全家福渲染图](docs/renders/Para_Full_Family_Portrait_Cycles_Render.png)

![Para 五系产品 11 项工业设计与结构修复高倍微距核验图板](docs/renders/Para_Refinement_Macro_Highlights.png)
> *Para 家族 1:1 毫米级真实 CAD 光追全家福（五款主机 + 四款零前螺丝 Para Hub + 四款 Para Link 模块化连接件，含 ISO A4 纸、330 ml 易拉罐、6.1" 手机、标准银行卡与 150 mm 钢尺比例参照；分机型高清大图见 [`docs/renders/`](docs/renders/README.md)）*

## 一、五款纯粹主机 + 四款 `Para Hub` 拓展坞 + `Para Bit / Para Line` 连接生态总表

| 正式产品名 | 目录代号 | 核心平台与散热/射频 | 精确三围与工业设计特征 | 核心硬件与纯净接口配置 | 5u/100u → 1k 量产目标 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Para Card**<br>（全 USB-C 零缺口版） | [`Card/`](Card/README.md) | 自研 `Para-Core-RK3572`（零破板共板）<br>`5.8 W` 全铝散热 + **`0.50 mm` 谐振微缝天线** | **`85.60 × 53.98 × 6.80 mm`**（`31.4 cm³`）<br>`-X` `28×4.4 mm` `Y=0` 居中零缺口侧舱 ~44 g | `RK3572 + 8G + 64G + 16M ParaBoot + Wi-Fi 6`；**尾端 `3× USB-C`（`C3 eDP→DP Alt-Mode 4K60 + 5Gbps`、`C2 5Gbps`、`C1 20V PD/CDC-NCM/UART2`）+ 居中 `MicroSD`** | **¥943** → **¥180.3** |
| **Para Box** | [`Box/`](Box/README.md) | 自研 `Para-Core-RK3572` + 4L 载板<br>（兼备 `Firefly R3572A` 现货实机版） | **自研超薄 `102 × 88 × 17.5 mm`**（`157 cm³`）<br>现货实机版 `102 × 92 × 23.5 mm` | 双原生千兆 RJ45 + Wi-Fi 6 / BT 5.4（`IPEX` 内贴天线）+ HDMI 2.1 + 双 USB 3.0 + M.2 2280 + **15.02 Wh `BQ25798` 零毫秒 UPS** | **¥1,182** → **¥330** |
| **Para Cube** | [`Cube/`](Cube/README.md) | 此芯 P1 `CD8180`<br>12015 底部暗影进风 + 仅背部 28 孔内沉精密格栅排风 | **`128.0 × 128.0 × 70.0 mm`**（`1,147 cm³`）<br>四面零开缝一体铝筒 + 齐平内嵌磁吸顶盖 + 磁吸前门 | `Orion O6N / Para-Core-P1` + 双 2.5" SATA 快拆抽屉 + `104×50 mm` 4L 背板（移除内置 KVM 腾出直通冷风道，单 100W PD 口） | **¥2,351** → **¥1,290** |
| **Para Book Lite** | [`A14/`](A14/README.md) | Rockchip `RK3588`<br>纯无风扇（6–8 W + 1.0 mm 铜 VC） | `308 × 218 × 11.8→10.4 mm`<br>14.0" 3:2 2.8K（锁 60/90 Hz） | `62×45 mm` 实铣窗倒装计算子卡 + `220×60 mm` 4L 短主板 + 左右快拆 C 口；55.44 Wh → 72 Wh 零胶电池 | **¥3,180** → **¥1,495** |
| **Para Book** | [`P15/`](P15/README.md) | 此芯 P1 `CD8180`<br>28 W 双静音涡轮 + 标准 UEFI | `348 × 238 × 16.8 mm`<br>15.3" 16:10 120 Hz（`+0.35 mm` 防压槽） | 搭载共享 `Para-Core-P1` + `240×92 mm` T 型 6L 通孔母板；320 mm 工程键盘；双 M.2；88.92 Wh → 94 Wh 零胶电池 | **¥4,010** → **¥1,980** |
| **Para Hub**<br>（10G 五口通用款） | [`Hub/`](Hub/README.md) | `VL103R + VL822-Q7 (10Gbps)` 双面 4L<br>（跨全系/手机笔电 EDC 刀锋坞） | **`44.00 × 53.98 × 8.40 mm`**（**`19.9 cm³`**）<br>零前螺丝 · `Z_port = 4.18 mm` 桌面共面 | **`-Z` 同轴 10G Host** + **左侧 `-X` 双 10Gbps USB-A** + **背面 `+Z` HDMI 4K60 + `10Gbps USB-C 数据口` + 100W PD** | **¥162** → **¥64.5** |
| **Para Hub**<br>（2.5G 满血款） | [`Hub/`](Hub/README.md) | `VL103R + VL817 + RTL8156BG` 双面 4L<br>（三分区直插无阻挡 · 信用卡等宽） | **`50.00 × 53.98 × 13.00 mm`**（**`35.1 cm³`**）<br>零前螺丝 · `Z_port = 4.18 mm` 桌面共面 | **`-Z` 同轴单 Host** + **左侧 `-X` 双全尺寸 USB 3.2** + **背面 `+Z` 沉板 `2.5GbE RJ45` + HDMI 4K60 + 100W PD** | **¥198** → **¥82** |
| **Para Hub Iso** | [`Hub/`](Hub/README.md) | 双面立体跨槽 `2.5 kV` 硬件三隔离<br>（零前螺丝 · 口香糖级共模袖套） | **`56.00 × 32.00 × 10.50 mm`**（**`18.8 cm³`**）<br>中腰 2.5 kV 隔离刻线 · 激光银环防呆 | `52.4×28.6×1.0 mm` 双面 2L（**100% 保留 `7.00 mm` 无铜隔离带**）：`USB-C` 转 `2.5 kV` 隔离 `CAN-FD + RS-485 + UART` 7 位凤凰端子 | **¥158** → **¥65** |
| **Para Hub KVM** | [`Hub/`](Hub/README.md) | `MS2109 UVC + CH9329 HID` 双面 2L<br>（零前螺丝 · 与 `Iso` 共用 `32×10.5` 铝模） | **`44.00 × 32.00 × 10.50 mm`**（**`14.8 cm³`**）<br>拇指 U 盘级免驱带外 BIOS 救援坞 | 控制端 `USB-C`（免驱 1080p60 视频 + 键鼠控制）→ 目标端 `HDMI IN + USB-C HID` | **¥138** → **¥52** |
| **Para Bit / Line / Line HDMI**<br>（公粒/短线/4K60 短尾） | [`Link/`](Link/README.md) | `Para Bit` 自研 4L + `Para Line` 24 芯 FPC<br>**`Para Line HDMI` `CS5265AN/GSV2201D` 定制铝壳** | **公粒 `12.4×5.24×5.0 mm`** · **短线 `120.0 mm`**<br>**HDMI 短尾 `146.5 mm`**（`21.6×9.2×28 mm` 母座壳） | `20Gbps + DP 1.4 + 100W` 刚柔互连 + **同槽 `#23262A` 铝壳 `USB-C → HDMI 2.0b 4K60 HDR`（`<300 mW` 跨全系笔电通用）** | **¥11.5 / ¥18.5 / ¥21.5**（100u）<br>→ **¥4.8 / ¥12.5 / ¥13.8**（1k） |

## 二、当前工程成熟度与可制造性边界（实事求是口径）

仓库内全部 **20 块核心、拓展坞与智能连接 PCB 均通过 KiCad 9 `0 ERC / 0 DRC / 0 未连`**，且 **[`firmware/`](firmware/README.md) 全栈混合 C11 + Rust 2021 + Cortex-M0+ 裸机 EC + 6 份主机 `.dtb` 固件均通过实机级交叉编译、`qemu-aarch64` 仿真与单元测试**（详见[项目交接与成熟度审计](项目交接.md)）：

| 资产层级 | 当前已完成内容 | 现在能否直接外发生产？ | 距离最终千台量产（MP）的剩余工作 |
| :--- | :--- | :--- | :--- |
| **1. 可立即打样贴片组装的 9 块 100% 真实焊盘工程（`Para Bit` + `Console/CAN` 智能转接粒 + `Para Hub` 四款 + `Box/Cube` 实机包）** | `Para_Bit_Coupler_4L`、`Para_Console_Tail_2L`（`137` 线 `0-DRC`）、`Para_CAN_FD_Tail_2L`（`118` 线 `0-DRC`）、`Para_Hub_Basic_4L`、`Para_Hub_Pro_4L`、`Para_Hub_Iso_2L`、`Para_Hub_KVM_2L`、`Para_Box_UPS_Power_4L`、`Para_Cube_Power_SATA_Backplane_4L` 九块 100% 真实引脚 `0-DRC` PCBA + 水密 STL/DXF + `Para Line` OEM 图纸 | **可立即外发嘉立创双面 SMT + CNC 打样 + 线束厂定制包壳** | 首轮样机实测热稳态、双盘错峰起转、`Para Bit` 20Gbps 眼图、PD 100W 透传温升与 `2.5 kV` 耐压 |
| **2. 自研无线计算主板与单排载板工程（`Para Card` + 自研超薄 `Para Box`）** | `Para_Core_RK3572_6L`（`82×50.6 mm` 6L，含 Wi-Fi 6/BT 5.4 + 镀金微缝馈电弹片，`75` 器件 / `2,264` 段走线 `0-DRC`）+ `Para_Box_Carrier_4L`（`98×83.6 mm` 4L，`853` 段走线 `0-DRC`）+ 全铝 `0.50 mm` 微缝天线 STL/DXF 与 Linux DTS | **载板、双 C 口电源路径及射频前端已达真实焊盘级**；核心板 SoC/DDR/eMMC 为全网格逃逸验证板（**不可直接贴装 BGA 量产芯片**） | 获取 Rockchip `RK3572` 原厂 NDA 球位图完成 `LPDDR4X-4266` 等长仿真，并用矢量网分实测微缝天线 $\pi$ 匹配驻波比 |
| **3. 笔记本分立试板、系统级拓扑与供应链主模型** | `Para Book Lite` / `Para Book` 供电与屏口试板、9 块模块化分板拓扑、[8 页工程总规范 PDF](docs/Para_Family_Engineering_and_Manufacturing_Spec.pdf)、[6 页主 BOM 与 CPL Excel](docs/engineering/Para_Family_Master_BOM_and_CPL.xlsx) | 分立试板可立即嘉立创 SMT 验证压降与浪涌 | 获取此芯 `CD8180` NDA 球位图、导入原厂 NDA DDR Training 签发二进制并完成无线电/安规认证（开源 Cortex-M0+ EC 与 `ParaBoot` Rust/C11 固件已在 [`firmware/`](firmware/README.md) 完成编译验证） |

## 三、仓库目录结构导航与一键工程复核

- **[`Card/`](Card/README.md)**：`85.60×53.98×6.80 mm` 全铝 `0.50 mm` 微缝天线 Wi-Fi 6 / BT 5.4 标准信用卡电脑
- **[`Hub/`](Hub/README.md)**：四款三分区零前螺丝超紧凑拓展坞（**Para Hub** `8.4mm` 刀锋款、**Para Hub** `2.5GbE` 款、**Para Hub Iso** `2.5kV` 隔离款、**Para Hub KVM** 救援款）
- **[`firmware/`](firmware/README.md)**：全家族已编译实测的 **C11 硬件寄存器 HAL（`qemu-aarch64` 验证）+ Cortex-M0+ 裸机笔记本 EC（`544 B`）+ Rust 2021 `ParaBoot` & `330.4 KB` `ParaInstaller` 救急系统 + 6 份主机 `.dtb`**
- **[`docs/System_Boot_and_OS_Provisioning.md`](docs/System_Boot_and_OS_Provisioning.md)**：全家族五主机统一 **`ParaBoot`（`< ¥15` `16 MB QSPI NOR` UEFI/U-Boot + `330 KB` `ParaInstaller` 网页/串口/U盘原子装机 + `MaskRom` 救砖）** 成本核算与系统引导规范
- **[`Link/`](Link/README.md)**：模块化刚柔连接件（**Para Bit** 自研 4L 刚性公粒 `1k ¥4.8` + **Para Line** `120mm` 定制铝头 FPC 短线 `1k ¥12.5` + **Para Line HDMI** `146.5mm` 定制铝壳 `USB-C → HDMI 4K60` 口袋短尾 `1k ¥13.8`）
- **[`Box/`](Box/README.md)** · **[`Cube/`](Cube/README.md)** · **[`A14/`](A14/README.md)** · **[`P15/`](P15/README.md)** · **[`shared/`](shared/README.md)** · **[`tools/`](tools/README.md)**

```bash
# 一键执行 7 道全栈门禁：20/20 块 PCB 0-DRC + 6 份 DTB 编译 + ARM64 QEMU 自检 + Cortex-M0+ EC 编译 + Rust/C FFI 测试与 16MB NOR 打包 + 零断链
python3 tools/verification/verify_para_repo.py
```

- **最新硬件完备度与成本优化更新**：全仓精简定型为 **5 款主机 + 3 款正交 `Para Hub` + `Para Link`（共 `18/18` 张 `0-DRC` 生产/模块化 KiCad 9 PCB）**：
  - **`Para Card` 方案 A 全 USB-C 零缺口升级与双配置分级**：彻底移除侧边偏心 `Mini-HDMI`，将 `RK3572` 原生 `eDP 1.3 (DP v1.2 HBR2)` 经 `TI HD3SS460RHRR / VIA VL171` 汇入 `24-Pin` **`C3` 全功能口（`4K@60Hz DP Alt-Mode + 5Gbps USB3 + 20V PD`）**，`-X` 侧舱缩短至 `28.0×4.4 mm` 且严格 `Y=0.00 mm` 居中零缺口（`Para Box` `DNP` 复用器零成本共板）；提供 **`¥149.3` 轻量软路由版（`4GB + TF + 16MB ParaBoot`）** 与 **`¥180.3` 标准全能版（`8GB + 64GB eMMC + 16MB ParaBoot`）**，并推出同槽 `#23262A` CNC 铝壳 OEM 视频转接短尾 **[`Para Line HDMI`](Link/README.md)**（`100u ¥21.5 / 1k ¥13.8`）。
  - **`Para Box` 无电池标准版 / `0ms UPS` 版同板双 SKU**：新增底部双十字挂墙孔与可静音 `MLT-5020` 告警蜂鸣器；无电池标准版 `1k` BOM 直降至 **`¥246`**（免 `UN38.3` 锂电危险品空运附加费），`15.02 Wh` `0ms UPS` 版 **`¥309`**。
  - **`Para Cube`**：背板新增背面免拆盘换电池的 **`CR1220` 5 年 RTC 电池座** 与 **RAID 降级/超温蜂鸣器**（`1k` **`¥1,290`**）。
  - **`Para Book Lite` 与 `Para Book` 生产级强化**：5 块笔记本模块化 PCB 全部补齐真实封装与立创料号（含 `ES8388` 音频、`PJ-320D` `3.5 mm` 耳机孔、`AH1806` 霍尔合盖睡眠、`1080p` 机械隐私滑盖与 `5052-H32` 冲压加强筋底盖，准系统 `1k` 分别降至 **`¥1,452`** 与 **`¥1,936`**），详见 **[`docs/Laptop_Supply_Chain_and_Sourcing.md`](docs/Laptop_Supply_Chain_and_Sourcing.md)**。

  - **`A20OS × Para` 软硬件一体协同开发**：全系内置 `16 MB QSPI NOR` 升级为 **`3.96 MiB` `A20OS` 自包含 `ParaInstaller` 救急系统**（内置 21 个 `.a20drv` 驱动、`AIC8800D80` 微缝 Wi-Fi 6 热点、`C1 CDC-NCM` 一线通、`PARA_DATA` 无损保留数据重装与 `Fn+U` `Tow-Boot` U 盘直通，闪存富余 `9.04 MiB`），且 **Para Book Lite** 与 **Para Book** 的 `U_EC` 零改板同封装升级为 **`STM32G431GBU6` (`170 MHz` Cortex-M4F `A20OS PROFILE=mcu` SLIP 集群节点)**，详见 **[`docs/A20OS_Para_CoDesign_Architecture.md`](docs/A20OS_Para_CoDesign_Architecture.md)**。
