# Para Box（v1.3 Compact · 105×76×15.5 mm 型材抽屉紧凑定型版）

> **v1.3 定型更新（2026-12-14）**：在保留 **Rockchip RK3572**、双原生千兆、2.5 kV 隔离三协议总线与 15.02 Wh 零毫秒 UPS 的前提下，将原 v1.2 四块板（118×82×18 mm）收敛为 **2 块 0-DRC 定型板**，主板缩至 `98.0 × 68.0 × 1.20 mm` 卡入嘉立创 `≤ 100 × 100 mm` 6 层沉金特价档，机壳升级为 **6063-T5 一体导轨铝型材袖套 + 前后 2.5 mm CNC 薄端盖**（整机体积缩减 29%，5u 单台成本从 ¥2,614 降至 **¥1,096**，1,000 台直贴量产 **¥337.05**）。
> - **v1.3 结构与公差图纸**：[Para_Box_v1.3_Compact.scad](cad/Para_Box_v1.3_Compact.scad) · [1:1 端盖公差 DXF](cad/Para_Box_v1.3_CNC_EndCaps_1to1_Toleranced.dxf) · [水密 STL 目录](cad/stl_v1.3)
> - **v1.3 0-DRC KiCad 9 工程**：[98×68mm 6L 一体主板](pcb/unified-host-v1.3/Para_Box_v1.3_Unified_Host_6L.kicad_pro) · [62×18mm 7mm 无铜沟槽隔离插卡](pcb/field-cartridge-v1.3/Para_Box_v1.3_Field_Cartridge_2L.kicad_pro)

---

## v1.2 早期分板试制记录（保留追溯）

面向真实口袋场景与现场工程需求的超薄无风扇 Linux 工具盒。依托团队自研内核与 BSP 能力，锁定极致低功耗的 **Rockchip RK3572**，彻底取消外露散热鳍片。

**本轮首件状态**　底托和上罩可独立导出；板下试装 15.02 Wh 电池，SSD 和 Wi-Fi 卡位于主板上侧。价格、装配顺序和待测项见[四机型试制记录](../docs/engineering/pilot-build.md)。

当前 Q38 核心板方案从[首启主板 KiCad 工程](pcb/q38/Box-Q38-carrier.kicad_pro)进入。[同版参考板、供电针、开机键和调试口](../docs/engineering/box-q38-boot.md)记录了已接网络和待核封装。

原配板收料时可打印 [A4 核心板核对页](../docs/engineering/box-q38-inspection.pdf)。[配对方向与装配高度](../docs/engineering/box-q38-boot.md#核心板配对与安装高度)给出了机内可接受的间距。

后置 USB-C 的[可拆供电小板](pcb/rear-power/Box-rear-power.kicad_pro)已具备独立首件包。[线束针序、成本、导出与测试](../docs/engineering/box-rear-power.md)

核心板 5 V 供电已在载板上布线，可从同一布局导出独立试板。[代工资料、人民币 BOM 与带载验收](../docs/engineering/box-core-supply.md)

## v45 目标规格
- **整机尺寸**：`118 × 82 × 18 mm`，纯平无鳍曜石石墨（`#23262A`）CNC 一体金属壳，左上角双线基准标（Mark #1）
- **核心平台**：**RK3572**（2×A73 + 6×A53，4 TOPS NPU 支持 INT4/FP8/W4A16，**典型功耗 1 W / 满载 3.5 W / 休眠 0.225 W**）
- **主板与内存**：`110 × 74 × 1.2 mm` **6 层常规通孔板**；**4 GB / 8 GB / 16 GB LPDDR4X** 灵活分级 + **32 GB 板载急救 eMMC**
- **3 路高速通道并发**：`M.2 2280 NVMe`（PCIe #1）+ `M.2 2230 PCIe Wi-Fi 6E/7`（PCIe #2）+ `前置 USB 3.0 OTG/Gadget`（通道 #3），外加 **2× 原生千兆 GMAC**
- **现场防护与供电**：前置 **七位凤凰端子，整机隔离目标 2.5 kV**（UART / RS-485 / 独立 SPI CAN-FD）+ 14-pin 防呆保护 GPIO；内置 **15 Wh 零毫秒 UPS**（离线续航 **7–12 小时**，插任意 5 V USB 口即可直供）

## 文件清单
- `cad/Para_Box_v1.2_RK3572.scad`：18 mm 纯平无鳍一体铝壳源码
- `pcb/Para_Box_v1.2_RK3572_Mainboard.kicad_pcb`：6 层常规主板布局
- `BOM_PowerTree.md`：5V/UPS 电源树、高速通道分配与千片级目标 BOM

双网口电气开发由 [KiCad 接口工程](pcb/dual-lan/Box-LAN-interface.kicad_pro) 进入。40 针板间接口、无电检具和采购价格见[双网口设计记录](../docs/engineering/box-dual-lan.md)。

六位端子作为早期工装保留。无源端子板和 RS-485 有源台架的两套 Gerber、1／5 套物料预算及六位接口限制见[现场端子首件](../docs/engineering/box-field-terminal.md)。

七位三协议载板从[七位 KiCad 工程](pcb/field-io/Box-field-seven.kicad_pro)进入。外部凤凰座、内部可拆线束、两面装配和人民币预算见[七位端子开发记录](../docs/engineering/box-seven-field.md)。

七位首件可用现货线束直连隔离台架，先测七芯通断，再测 RS-485 双向通信。CAN 和 UART 当前引出到现场侧测点。[针序、合购费用与实测程序](../docs/engineering/box-seven-field.md#七芯线束的远端与首件验证)

现货计算模块的机内试排、外设限制和首启条件见[计算板验证记录](../docs/engineering/core-module-fit.md)。

[完整后排接口与 2242／2260 工程样机试排](../docs/engineering/box-rear-io.md)包括三只后排连接器的厂图、人民币成本及短盘取舍。
