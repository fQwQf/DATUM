# Para 开源硬件计算机家族（v46 · 双核四壳模块化投产定型版）

> **设计哲学**：继承经典工程工具机的实用主义、可维修性与用户完全控制权（Linux / 标准 UEFI 透明、单工具 Torx T5 零胶水 3 分钟单面快修、跨机型核心卡复用），摒弃一切怀旧噱头与溢价装饰。
> **品牌状态**：当前暂定名 **Para**（正式商业商标命名待后续审定）。

## v46 全家族模块化定型与直投产入口（2026-12-14 闭环）

全家族四款设备已完成**「双核四壳 · 制程分级隔离 · 单工具零胶水单面快拆 · 跨四机共享零件池（CPL）」**重构：全部 **9 块定制 KiCad 9 PCB 均已实布并通过 `0 ERC / 0 DRC / 0 未连网络` 校验**（可直接上传嘉立创 PCBA），四套参数化 OpenSCAD 三维结构均已导出水密二进制 STL 与 1:1 公差 DXF。

- **总规范与集采模型**：[v46 模块化定型总览](docs/v46-双核四壳模块化量产定型总规范.md) · [四机型全周期工程与制造总规范 PDF](docs/Para_Family_vNext_Modular_Engineering_and_Manufacturing_Spec.pdf) · [四梯度主 BOM 与共享零件池 Excel](docs/engineering/Para_Family_4Model_Master_BOM_CPL_Cost_Model.xlsx) · [一键复核 9 板 0-DRC 脚本](tools/verification/verify_v46_family.py)
- **两块跨机型共享硬件积木**：[Para-Core-P1（70×52 mm CD8180 10L HDI 共享核心卡，Cube & P15 通用）](shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) · [Para_Shared_USBC_Service_2L（28×16 mm 快拆 USB4/PD 接口小板，A14 & P15 左右通用）](shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)

| 定型机型 | 定型包络与减重缩体 | 模块化 CAD 入口 | 0-DRC KiCad 9 工程与直投 Gerber | 5u 首样 → 1k 量产成本 |
| :--- | :--- | :--- | :--- | :--- |
| **Para Box v1.3 Compact** | `105×76×15.5 mm`（体积 `-29%`，6063 一体导轨铝型材抽屉壳） | [v1.3 型材 CAD](Box/cad/Para_Box_v1.3_Compact.scad) · [端盖 DXF](Box/cad/Para_Box_v1.3_CNC_EndCaps_1to1_Toleranced.dxf) | [98×68mm 6L一体主板(进≤100mm档)](Box/pcb/unified-host-v1.3/Para_Box_v1.3_Unified_Host_6L.kicad_pro) · [62×18mm 7mm沟槽隔离卡](Box/pcb/field-cartridge-v1.3/Para_Box_v1.3_Field_Cartridge_2L.kicad_pro) | **¥1,096** (-58.1%) → **¥337** |
| **Para Book Lite A14 v1.1** | `308×218×11.8→10.4 mm`（无风扇 `RK3588` + 1.0mm 铜 VC + 6 颗 T5 开底盖） | [A14 v1.1 模块化 CAD](A14/cad/Para_Book_Lite_A14_v1.1_Modular.scad) · [包络 DXF](A14/cad/Para_A14_v1.1_308x218_6Screw_T5_Envelope_1to1.dxf) | [62×45mm 实铣窗倒装子卡](A14/pcb/core-subcard-v1.1/Para_A14_v1.1_Core_Subcard_6L.kicad_pro) · [220×60mm 4L通孔短主板](A14/pcb/perimeter-host-v1.1/Para_A14_v1.1_Perimeter_Host_4L.kicad_pro) | **¥3,180** (-41.7%) → **¥1,495** |
| **Para Cube v1.2 MiniCube** | `128×128×64 mm`（占地 `-33%`，另含 `75mm` 企业盘高桶选项，磁吸顶盖） | [Cube v1.2 烟囱 CAD](Cube/cad/Para_Cube_v1.2_MiniCube.scad) · [型材 DXF](Cube/cad/Para_Cube_v1.2_128x128_Chimney_and_Lid_1to1.dxf) | [112×54mm 4L免VIPPO正交背板](Cube/pcb/unified-backplane-v1.2/Para_Cube_v1.2_Unified_Backplane_4L.kicad_pro) · [120×120mm 4L计算扩展层](Cube/pcb/compute-deck-v1.2/Para_Cube_v1.2_Compute_Deck_4L.kicad_pro) | **¥2,821** (-40.7%) → **¥1,361** |
| **Para Book P15 v1.1** | `348×238×16.8 mm`（320mm 工程键盘 + 顶盖 `+0.35mm` NY1 防压槽 + 屏线外移） | [P15 v1.1 模块化 CAD](P15/cad/Para_Book_P15_v1.1_Modular.scad) · [顶盖 DXF](P15/cad/Para_P15_v1.1_348x238_NY1_0p35mm_Relief_1to1.dxf) | [共享 Para-Core-P1](shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) · [240×92mm T型6L通孔母板](P15/pcb/perimeter-host-v1.1/Para_P15_v1.1_Perimeter_Host_6L.kicad_pro) | **¥4,010** (-41.2%) → **¥1,980** |

---

## v45 及早期试制演进基线记录（完整保留备查）

**当前试制入口**　四款机型已建立单件采购记录、M2 安装孔及装配检查。P15 现货包为 88.92 Wh，Box 为 15.02 Wh，Cube 风扇接口已画入原理图和 PCB。当前可打印结构样件；整机供电、主板和热测试仍在开发。[试制记录、截面与复现](docs/engineering/pilot-build.md) · [大陆采购与定制](docs/engineering/china-pilot.md) · [人民币 BOM](docs/engineering/pilot-bom.csv) · [1／5 台比价表](docs/engineering/小批比价.xlsx)

**整机首启进度**　目前可做结构和指定子板样件。四款均未放行整机装机。当前缺口见[整机交付表](docs/engineering/pilot-build.md#完整功能样机交付状态)。Box 的[后置 USB-C 小板及六芯线束](docs/engineering/box-rear-power.md)可单独打样。A14 的[核心板载板与首启接线](docs/engineering/a14-core-carrier.md)可从平底试排直接进入，[独立 USB 烧录工装](docs/engineering/a14-usb-loader.md)已有制造文件导出脚本。A14 的[机内 4 V 电源短主板](docs/engineering/a14-host-power.md)已可单独做 3 A 假负载首件。详见[A14、Box 现货计算板机内试排](docs/engineering/core-module-fit.md)及[四款首启路线](docs/engineering/compute-platforms.md)。

**四机型首批 PCB**　[四块全尺寸试装板、两种子板、装配资料及一台／五台人民币询价入口](docs/engineering/pcb-pilot-set.md)

**笔记本显示**　[P15 现货 120 Hz 屏试排、A14 时序上限与人民币成本](docs/engineering/laptop-panel-fit.md) · [P15 屏线板座、机身走线及来料检具](docs/engineering/p15-display-lead.md)

**未来定制电池**　[A14、P15、Box 三款成品包预留、拆卸行程及 STEP 导出](docs/engineering/future-battery.md)

**笔记本电池接口**　[A14、P15 线束试排、板端位置与采购核验](docs/engineering/laptop-battery-leads.md) · [A3 来料检验图](docs/engineering/laptop-battery-leads.pdf)

**笔记本底盖与主板**　[六颗 T5 的孔位、截面与防脱试片](docs/engineering/laptop-cover-retention.md) ·　[支座剖面、工具空间、螺钉成本及 CNC 试片](docs/engineering/laptop-board-service.md)

## 四机型产品矩阵

| 机型 | 代号 / 目录 | 核心平台 | 形态与关键特征 |
| :--- | :--- | :--- | :--- |
| **Para Book Lite** | `A14/` | Rockchip RK3588（无风扇 6–8 W） | 14.0" 3:2 微楔形纯静音本，32 GB LPDDR5，72 Wh 矩形快拆电池目标 |
| **Para Book** | `P15/` | 此芯 P1 / CD8180（28 W + UEFI） | 15.6" 16:10 全能开发本，LPCAMM2 64 GB，双 M.2，320 mm 工程键盘，88.92 Wh 试装／94 Wh 目标 |
| **Para Cube** | `Cube/` | 此芯 P1 / CD8180（28 W + UEFI） | `156×156×68 mm` 磁吸免工具 4× NVMe + 双 2.5" SATA3 混合 NAS + 开源 BMC/KVM |
| **Para Box** | `Box/` | Rockchip RK3572（1 W 典型 / 3.5 W 峰值） | `118×82×18 mm` 纯平无鳍口袋工程盒，2.5 kV 隔离总线 + 15 Wh UPS（目标 0 ms、7–12 h） |

## 工程入口

| 机型 | 机械 CAD | PCB | 参考图与设计记录 |
|---|---|---|---|
| Book Lite · A14 | [当前内部总装（平底）](A14/cad/internal-assembly.scad) · [原楔形参考](A14/cad/A14-stock-retail.scad) | [短板定位](A14/pcb/A14-zoned-placement.kicad_pcb) · [RK3588 详细工程](A14/pcb/DATUM-A14-RK3588.kicad_pro) | [电池舱布局图](docs/engineering/a14-service-layout.png) · [右前板边试排与电池拆装](docs/engineering/a14-service-layout.md) |
| Book · P15 | [整机 CAD](P15/cad/DATUM_P15_v44_CD8180.scad) | [主板定位](P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb) · [屏口工程](P15/pcb/display/P15-CD8180-Display.kicad_pro) | [双盘换装与试片](docs/engineering/p15-storage.md) · [双槽供电与验收](docs/engineering/p15-ssd-bus.md) · [笔记本定型外观](docs/images/DATUM_v43_Final_Exterior_CAD.png) |
| Cube v1.1 | [机壳](Cube/cad/Para_Cube_v1.1.scad) · [SATA 抽屉与检具](docs/engineering/cube-sata.md) | [CD8180 主板定位](Cube/pcb/Para_Cube_v1.1_CD8180_Mainboard.kicad_pcb) · [每仓保护板](docs/engineering/cube-bay-power.md) · [上游共轨](docs/engineering/cube-spinup.md) | [CAD 图](docs/images/Para_Cube_Box_v1.2_CAD_Render.png) · [BOM 与电源树](Cube/BOM_PowerTree.md) |
| Box v1.2 | [机壳](Box/cad/Para_Box_v1.2_RK3572.scad) · [双千兆试排](Box/cad/dual-lan-fit.scad) | [RK3572 主板定位](Box/pcb/Para_Box_v1.2_RK3572_Mainboard.kicad_pcb) · [网口电气工程](Box/pcb/dual-lan/Box-LAN-interface.kicad_pro) · [无电试装板](Box/pcb/dual-lan/Box-dual-LAN-fit.kicad_pro) | [七位端子与线束](docs/engineering/box-seven-field.md) · [隔离串口台架](docs/engineering/box-field-terminal.md) · [网口截面与采购成本](docs/engineering/box-dual-lan.md) · [BOM 与电源树](Box/BOM_PowerTree.md) |

**整机投板状态**　A14 短板仍是定位板，独立 RK3588 电气工程已布通 66/148 根内存线。P15 主板双 SSD 供电在双盘各 3 A、台架输入 3.35 ±0.01 V 下通过压降估算，剩余约 14 mV，待带载实测、上游稳压和 PCIe 设计。Cube 主板已有风扇接口，每仓保护板可先单独投样。Box 的网口和隔离串口可先做接口试片，主板仍是定位板。四款整机均待主板功能及带载样机验证。[A14 可断开 4 V 台架口与费用](docs/engineering/a14-4v-feed.md) · [A14 首启电源与上电条件](docs/engineering/a14-pmic-inputs.md) · [A14 内存逐网核验](docs/engineering/a14-memory-routing.md) · [四款主板路线、现货台架成本与机械核验](docs/engineering/compute-platforms.md) · [首件装配与电气记录](项目交接.md)

v45 原包提供了 Cube 和 Box 的外壳及定位板。架构文档的 BOM 采用 1,000 台目标口径，本轮首件价格和实际装配限制见上方试制入口。[v45 家族架构](docs/v45-Para四机型家族架构与BOM电源树.md) · [Cube / Box 规格书 PDF](docs/Para_Cube_Box_v1.2_Design_Specification.pdf) · [项目交接与核验](项目交接.md)

## 两款笔记本的开发基线

**A14 电池开发**　[深圳目录电芯试排与小批采购判断](docs/engineering/a14-catalog-cells.md) · [未来随形整包、矩形电芯利用率与现货对比](docs/engineering/a14-custom-outline.md) ·　[单件价格、容量与装配余量](docs/engineering/a14-stock-retail.md) · [现货总装 CAD，原楔形 44.66 Wh / 可选平底 55.44 Wh](A14/cad/A14-stock-retail.scad) · [短主板定位](A14/pcb/A14-zoned-placement.kicad_pcb) · [71.61 Wh 包前移试排与截面](docs/engineering/a14-lemur-fit.md) · [八区来料检验与分体假块](docs/engineering/a14-pack-inspection.md)

**v44 内部开发记录**　[两款内部布局与历史量产预算](docs/engineering/internal-development.md) · [5,000 台历史成本情景](docs/engineering/cost-model.xlsx)

| | A14 · 14 英寸超薄无风扇版 | P15 · 15.6 英寸全能工作站版 |
|---|---|---|
| **定位与场景** | 极致静音便携终端（日常编码 / SSH / 现代浏览器） | 离桌主力开发机（本地编译 / 容器 / 虚拟机） |
| **锁定 SoC 平台** | **RK3588**（4×A76 + 4×A55，最高 32GB，6–8W 软限功） | **此芯 P1 / CD8180**（8×A720 + 4×A520，最高 64GB，标准 UEFI） |
| **散热方案** | **纯无风扇**（1.0 mm 均热板直连全金属机身） | **28W 低噪主动风冷**（轻载停转，满载低沉静音） |
| **三围与形态** | `308 × 218 mm`，微楔形（后 `11.8` → 前 `10.4 mm`，前缘视觉 `3.9 mm`） | `348 × 238 × 16.8 mm`（底座 `12.0` + 顶盖 `4.8 mm`） |
| **外壳与锚点** | 曜石石墨 `#23262A` 一体全金属 · 内嵌下沉无缝转轴 · A 面位置 A 双线基准标 | 同家族曜石石墨一体金属 · 内嵌无缝转轴 · `320 mm` 扩展右侧工程导航键列 |
| **存储与电池** | 单 M.2 2280 · [现货试装 44.66 / 55.44 Wh](docs/engineering/a14-stock-retail.md) · 搜索目标 72 Wh | LPCAMM2 + 双 M.2 2280 + **88.92 Wh** 成品包试装，94 Wh 为架构目标 |
| **射频天线** | 集成于内嵌转轴塑胶槽（取消屏顶长同轴线与双托座） | 集成于内嵌转轴塑胶槽（取消屏顶长同轴线） |
| **v44 结构源** | [现货开发总装](A14/cad/A14-stock-retail.scad) · [v44 原板 / X12 对照](A14/cad/DATUM_A14_v44_Fanless.scad) · [v33 归档总装](A14/cad/assembly.scad) | [P15 v44 OpenSCAD](P15/cad/DATUM_P15_v44_CD8180.scad) · [v33 归档总装](P15/cad/assembly.scad) |
| **v44 电路源** | [现货试装短板定位](A14/pcb/A14-zoned-placement.kicad_pcb) · [v44 原板定位](A14/pcb/DATUM_A14_v44_RK3588_Fanless.kicad_pcb) · [v33 RK3588 主工程](A14/pcb/DATUM-A14-RK3588.kicad_pro) | [P15 v44 主板定位](P15/pcb/DATUM_P15_v44_CD8180.kicad_pcb) · [CD8180 屏口工程](P15/pcb/display/P15-CD8180-Display.kicad_pro) |

## 外观与内部布局预览（v44）

- **定稿外观渲染（A14 & P15）**：[docs/images/DATUM_v43_Final_Exterior_CAD.png](docs/images/DATUM_v43_Final_Exterior_CAD.png)
- **内部空间最大化与微楔形对比蓝图**：[docs/images/DATUM_v44_Final_Fanless_A14_P15_Blueprint.png](docs/images/DATUM_v44_Final_Fanless_A14_P15_Blueprint.png)

## 工程文档与历史追溯

- **笔记本 v44 架构与外观定型**：[docs/v44-架构与外观定型决定.md](docs/v44-架构与外观定型决定.md)
- **项目交接与下一步清单**：[项目交接.md](项目交接.md)
- **v33 阶段电气记录**：[docs/重大设计决定.md](docs/重大设计决定.md)
- **历史版本与旧版复现**：[docs/历史版本.md](docs/历史版本.md)
- **单项试制资料**：[prototypes/README.md](prototypes/README.md)

两款机型共用 [shared/cad/DATUM_v44_common.scad](shared/cad/DATUM_v44_common.scad) 参数库；`v33` 历史参考主板（`A14/pcb/DATUM-A14-RK3588.kicad_pro`）与 `v27` P15 屏口工程（`P15/pcb/display/P15-CD8180-Display.kicad_pro`）继续保留作为电气细化起点。

## 快照与试制件

v44 两份 PCB 用于板框与器件定位，详细电气设计从上表的 KiCad 工程继续。外观图沿用 v43，内部布局蓝图为 v44。两款机型目录中的 `images/overall.png` 分别保留 A14 第 25 版和 P15 第 27 版渲染。

目前可下载的 105° 整机 STEP 对应 v33 冻结基线。[下载两款快照与校验表](https://github.com/fQwQf/DATUM/releases/tag/cad-105-v33) · [重新生成方法](https://github.com/fQwQf/DATUM/blob/cad-105-v33/README.md#下载或重新生成-105-整机-step) · [停用试制件与 RF 托座归档](archive/v33/README.md)
