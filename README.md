# Para 开源硬件计算机家族

> **设计哲学**：继承经典工程工具机的实用主义、可维修性与用户完全控制权（Linux / 标准 UEFI 透明、单把 `Torx T5` 螺丝刀零胶水 3 分钟单面快拆、跨机型核心卡复用与长生命周期维护），摒弃一切怀旧噱头与溢价装饰。  
> **统一命名规范**：全家族品牌统一为 **Para**；四款正式产品名统一为 **Para Book Lite**、**Para Book**、**Para Cube**、**Para Box**（仓库内对应工程目录代号分别为 `A14/`、`P15/`、`Cube/`、`Box/`）。

## 一、四机型统一产品矩阵与跨机共享模块

全系收敛于两大 ARM 计算平台（高能效 `RK3572 / RK3588` 与桌面工作站级 `此芯 P1 / CD8180`），执行**「双核四壳 · 制程分级隔离（HDI 核心小卡 + 廉价 4L/6L 标准通孔底板）· 跨四机共享零件池（CPL）」**架构，机身统一采用曜石黑 `#23262A`（180# 喷砂同槽阳极氧化）与左上角 `Mark #1` 黄金比双平行阴刻基准槽。

| 正式产品名 | 目录代号 | 核心平台与散热 | 定型三围与形态特征 | 模块化分板与核心特性 | 5u 首样 → 1k 量产目标 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| **Para Book Lite** | [`A14/`](A14/README.md) | Rockchip `RK3588`<br>纯无风扇（6–8 W + 1.0 mm 铜 VC） | `308 × 218 × 11.8→10.4 mm`<br>14.0" 3:2 2.8K（锁 60/90 Hz） | `62×45 mm` 实铣窗倒装计算子卡 + `220×60 mm` 4L 短主板 + 左右快拆 C 口；55.44 Wh 现货 → 72 Wh 零胶电池 | **¥3,180** → **¥1,495** |
| **Para Book** | [`P15/`](P15/README.md) | 此芯 P1 `CD8180`<br>28 W 双静音涡轮 + 标准 UEFI | `348 × 238 × 16.8 mm`<br>15.3" 16:10 120 Hz（`+0.35 mm` 防压槽） | 搭载共享 `Para-Core-P1` + `240×92 mm` T 型 6L 通孔母板；320 mm 工程键盘；双 M.2；88.92 Wh → 94 Wh 零胶电池 | **¥4,010** → **¥1,980** |
| **Para Cube** | [`Cube/`](Cube/README.md) | 此芯 P1 `CD8180`<br>12015 底部静音烟囱扇（`<20 dBA`） | `128 × 128 × 64 mm`（可选 `75 mm` 高桶）<br>6063 铝型材烟囱 + 磁吸快拆顶盖 | 4× M.2 2280 + 左双层 2.5" PA12 免工具抽屉 + 右 4L 免 VIPPO 正交六合一背板（板载 `ASM1166` 与 `SG2002` BMC 槽） | **¥2,821** → **¥1,361** |
| **Para Box** | [`Box/`](Box/README.md) | Rockchip `RK3572`<br>1 W 典型 / 3.5 W 峰值纯被动散热 | `105 × 76 × 15.5 mm`<br>6063 一体导轨铝型材抽屉壳 | `98×68 mm` 6L 一体主板（进 `≤100 mm` 特价档）+ `62×18 mm` 7.0 mm 无铜沟槽 2.5 kV 隔离总线插卡 + 15.02 Wh 0 ms UPS | **¥1,096** → **¥337** |

- **两块跨机型共享硬件模块（[`shared/`](shared/README.md)）**：
  1. **[`Para-Core-P1`](shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)**（`70 × 52 × 1.2 mm`）：将 `CD8180 + 16/32/64GB LPDDR5-6000 + 8 相 VRM + UEFI NOR` 隔离在 `36.4 cm²` 10 层 1 阶 HDI 核心卡内，**`Para Cube` 与 `Para Book` 100% 通用**（双机合计 123 台即收回 NRE，取代高溢价 `LPCAMM2`，退役笔记本核心卡可直插 `Para Cube` 复用）。
  2. **[`Para-USBC-Service`](shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)**（`28 × 16 × 1.2 mm`）：**`Para Book Lite` 与 `Para Book` 左右两侧通用**的 2 层快拆 USB4 / 100W PD 接口小板（2 颗 `M2×4` 螺钉 90 秒换新，单件 ¥12）。

## 二、当前工程成熟度与可制造性边界（EVT vs MP 实事求是口径）

为便于团队研发、供应链询价与代工厂交接，仓库内资产按真实工程颗粒度严格分为三级（详见[项目交接与成熟度审计](项目交接.md)）：

| 资产层级 | 当前已完成内容 | 现在能否直接外发生产？ | 距离最终千台量产（MP）的剩余工作 |
| :--- | :--- | :--- | :--- |
| **1. 三维机械包络与测试结构件** | 四机型毫米级 OpenSCAD 参数化总装、水密 STL、1:1 DXF、八区电池检具、6 颗 T5 防脱底盖试片、`+0.35 mm` 防压屏槽、PA12 抽屉锁扣 | **可立即生产实验结构件**（3D 打印 PA12/PETG 或薄板 CNC 首样，配合现货电池/屏幕做 1:1 实装检验） | 开模前需用 CAD 输出带拔模斜度、CNC 刀路圆角、内嵌转轴阻尼支架、键盘铆柱与 EMI 弹片的公差 STEP 图纸 |
| **2. 真实焊盘级（Pin-Accurate）分立试板与工装** | `Para Book Lite` 4V 供电短板 / 倒装供电载板 / USB 烧录工装；`Para Box` 后置供电板 / 隔离 RS-485 台架 / 7 位端子；`Para Cube` 单仓 eFuse 保护板 / 双盘 5V 台架板；`Para Book` 双 2280 供电试板 / 40P eDP 屏口板；3 款 10L HDI 阻抗试片 | **可立即在嘉立创打样 SMT**（采用真实芯片与连接器 Datasheet 焊盘，用于首轮台架带电测压降、浪涌与保护波形） | 将分立试板验证通过的真实电路合并迁入下方系统级分板板框，补齐笔记本 EC 嵌入式控制器与充放电切换管理 |
| **3. 系统级模块化分板拓扑与成本/CPL 模型** | 全家族 9 块 `0 ERC / 0 DRC` 模块化架构板（锁定板框、孔位、开窗、隔离沟槽与总线拓扑）、[8 页工程与制造总规范 PDF](docs/Para_Family_Engineering_and_Manufacturing_Spec.pdf)、[6 页主 BOM 与共享零件池 Excel](docs/engineering/Para_Family_Master_BOM_and_CPL.xlsx) | **仅作板框装配检具与架构基准**（使用总线归并代表封装，**不可直接用于贴装真实千球 BGA / 75P M.2 芯片**） | 获取原厂 NDA 完整球位图展开 `Para-Core-P1` / `Para-Core-A` 全引脚高速 SI/PI 等长布线，完成 EVT/DVT/PVT 测试及 3C/UN38.3/EMC 认证 |

## 三、仓库目录结构导航

- **[`A14/`](A14/README.md) — `Para Book Lite`**：14.0" 3:2 无风扇 `RK3588` 轻薄本（微楔形 CAD、4V 短主板与 `Core-3588L` 载板、模块化双板拓扑、Debian 参考固件校验与 10L DDR 布线研究工程）
- **[`P15/`](P15/README.md) — `Para Book`**：15.3" 16:10 `CD8180` 28W 标准 UEFI 工程本（`+0.35 mm` NY1 防压槽 CAD、双 M.2 3.35V 供电试板、eDP 屏口工程、T 型 6L 母板拓扑）
- **[`Cube/`](Cube/README.md) — `Para Cube`**：`128×128×64 mm` `CD8180` 桌面混合 NAS 与工作站节点（铝型材烟囱与双层 PA12 盘仓 CAD、单仓 eFuse 保护板、正交双板拓扑、电源树与 BOM）
- **[`Box/`](Box/README.md) — `Para Box`**：`105×76×15.5 mm` `RK3572` 纯平无鳍边缘工具盒（导轨铝型材抽屉 CAD、后置电源与隔离 RS-485/7 位端子试板、一体 6L 主板与 7 mm 沟槽隔离插卡拓扑）
- **[`shared/`](shared/README.md) — 跨机型共享资产**：跨机型共享 `Para-Core-P1` 核心卡、`Para-USBC-Service` 快拆接口小板及四机通用 OpenSCAD 参数化结构库
- **[`tools/`](tools/README.md)**：自动化 DRC/断链核验脚本、OpenSCAD 三维干涉回归测试集与制板文件导出脚本

## 四、一键工程复核命令

```bash
# 复核全家族 9 块模块化 PCB (0 DRC / 0 未连) + 全仓所有 Markdown 文档相对链接零断链 + 命名一致性
python3 tools/verification/verify_para_repo.py
```
