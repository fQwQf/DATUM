# Para Book Lite (A14) 单件现货电池选型

2026-12-08。A14 电池采购只接受可按一件购买、带原保护板和出线的成品替换包。**保留原楔形时，首件优先试装 44.66 Wh 的 CS-MCR176SL。优先容量时，另有 55.44 Wh 的 CS-AUX360NB 平底试装方案。** 两者是原机型的第三方替换件，均未获得 Para 整机电气或装机验证。72 Wh 继续作为搜索目标。本轮检索没有找到同时通过当前尺寸筛选、且容量达到目标的现货。

![两种现货整包的 CAD 投影，转轴位于上方，黄色为线束预留区](a14-retail-layout.png)

2026-12-09 已核对 Lemur 包同条码公制尺寸及原厂维修资料。平底 A14 继续优先核实 71.61 Wh 包的两处分区高度，保留原键程，55.44 Wh 为后备。[五种布局的最紧截面与 CAD 间隙](a14-lemur-fit.md)

## 采购与装配比较

| 现货型号与装配条件 | 标称 Wh / V | 商品长 × 深 × 厚 mm | 名义 / 筛选后最小 Z 余量 mm | 单件美元 / 约人民币 |
|---|---:|---|---:|---:|
| X12 · CS-LVT120NB，原板原楔形对照 | 40.53 / 7.72 | 246.89 × 97.54 × 3.302 | 1.198 / **0.528** | 79.39 / 572 |
| Surface Laptop 1769 · CS-MCR176SL，短板原楔形 | 44.66 / 7.57 | 287.78 × 112.52 × 3.048 | 1.452 / **0.807** | 57.99 / 418 |
| ZenBook UX360UA · CS-AUX360NB，短板平底 | 55.44 / 11.55 | 302.26 × 114.30 × 3.556 | 1.219 / **0.524** | 57.99 / 418 |
| Yoga 900S · CS-LVS400NB，原楔形厚度可行 | 51.06 / 7.40 | 267.72 × 127.76 × 3.302 | 1.198 / 0.528，仅 Z | 65.09 / 469 |
| Lemur Pro · CS-THM240HB.2，按平底候选位置筛选 | 71.61 / 7.70 | 247.90 × 99.57 × 5.334 | −0.559 / **−1.432** | 61.39 / 442 |

价格依据为 BatteryClerk 美国站同日标示可售的单件现价。汇率预算取 7.20 元/美元，运费、税费、转接件、声学调试及主板改版另计。未核实指定收货地址的锂电配送或长期补货，未下单。两个入选料号还在 BatteryBuyer 查到可售记录和一致的标称能量。尺寸来自 BatteryClerk，一家零售目录的取整值不能代替供应商最大尺寸图。

- 44.66 Wh，第三方料号 CS-MCR176SL，交叉号 DYNK01 / G3HTA036H。[BatteryClerk 零售价与尺寸](https://batteryclerk.com/products/microsoft-surface-1769-surface-1782-surface-2-lqn-replacement-battery) · [BatteryBuyer 料号与能量](https://batterybuyer.com/products/757v-5900mah-li-polymer-battery-fits-microsoft-surface-1769-surface-1782-44663wh)
- 55.44 Wh，第三方料号 CS-AUX360NB，交叉号 C31N1538。[BatteryClerk 零售价与尺寸](https://batteryclerk.com/products/asus-q324ua-ux360ua-ux360ua-1a-ux360ua-1b-ux360ua-replacement-battery) · [BatteryBuyer 料号与能量](https://batterybuyer.com/products/1155v-4800mah-li-polymer-battery-fits-asus-q324ua-q324ua-bhi7t17-5544wh)
- 其余比较型号的单件记录。[X12](https://batteryclerk.com/products/lenovo-thinkpad-x12-detachable-replacement-battery) · [Yoga 900S](https://batteryclerk.com/products/lenovo-yoga-4s-yoga-900s-12isk-yoga-900s-12isk-replacement-battery) · [Lemur Pro](https://batteryclerk.com/products/system76-system-76-lemur-pro-10-system-76-lemur-pro-9-laptop-and-notebook-replacement-battery)

**取舍。** 44.66 Wh 相对 X12 增加 10.2%，单包便宜 US$21.40。55.44 Wh 比 X12 增加 36.8%，比 44.66 Wh 多 10.78 Wh，包价相同。改平底的代价主要在壳体、试装公差和 11.55 V 电源路径；仍比 72 Wh 少 16.56 Wh。Yoga 包比原侧置扬声器净宽约多 6.7 mm，扬声器横放前缘之后又比电池至短主板的可用深度约多 12.5 mm。需要另换较窄的现货扬声器或重排音腔，当前 CAD 未采用。Lemur 包碰到键盘预留区，即使采纳平底试装布局，筛选后仍干涉 1.43 mm，距离保留 0.50 mm 间隙还差 1.93 mm。

## 内部设计决定与验证边界

两方案沿用 248 × 64 mm 短板的定位布局，比 X12 对照的 248 × 82 mm 少 22% 板面积。把两只 76 × 19 mm 的扬声器包络横置在前缘，电池使用完整矩形，前面留提拉带，两侧及前后设低止挡。电池到主板前缘的名义平面距离，在计入目录深度取整后分别为 2.70 / 0.92 mm。尾线可在主板上方走线，SSD 前方较宽处留出线段，左中部允许更深的接头空间。喇叭软排沿侧边预留并经过低止挡上方。右侧 SSD 前的走线区只有数毫米深，实物尾线如无法自然进入通道，须重新布局。走线区、止挡及绝缘厚度均为设计预算。整包安装耳、插头和出线位置要通过来料确认；还需验证止挡与外框的承力位置、扬声器至原出音口的密封、线束弯曲与可拆卸性。

楔形 44.66 Wh 布局沿用 v44 整壳，底部支承及绝缘占 0.20 mm。平底 55.44 Wh 布局将前高从 6.8 增至 8.2 mm，保持后高、平面尺寸、顶盖和转轴基准。为容纳宽整包，座下采用总厚 0.125 mm 的绝缘叠层预算，底板座面局部降低 0.10 mm，键盘区内侧限高增加 0.10 mm；触控板补强件随平底前部抬高。模型检查了包络及其平面公差范围下方至少 0.51 mm 的连续底壳材料，键盘前部减薄区的平面交叠位置仅约 0.35 mm 厚。大面积薄壁的加工、受压挠度和刚度尚无样件数据。若变形超出预算，55.44 Wh 的装入条件即不成立。

以目录显示到 0.01 英寸计，长、深均上取半格 0.127 mm。厚度检具为 (目录厚度 + 0.127 mm) × 1.10 + 0.20 mm。10% 是暂定寿命增厚假设，0.20 mm 是装配预算。再检验平面每边多 0.10 mm、上方多 0.50 mm 的实体。受限净高在楔形为 4.50 mm，平底为 4.775 mm，包含键盘堆叠 0.30 mm 预留。将 55.44 Wh 直接代入原楔形，筛选后只剩 0.249 mm。按相同增厚和装配假设反算，到货后实测的新包最厚处若超过 **3.70 mm**，平底方案也保不住 0.50 mm；原楔形 44.66 Wh 方案的对应界限为 **3.45 mm**。实测尺寸取代目录值时不用重复叠加取整量。

两种版本均用 OpenSCAD 重建了 0° / 105° 装配，分别核对整机、扩张检具、走线与拆卸区。楔形对照原 v44 壳体做双向差集；平底仅允许列出的内侧减薄及触控板让位。KiCad 板框与 CAD 投影吻合，9 个定位矩形无相互重叠。这块短板尚未完成电源、DDR 和接口布线。首件先核原包的最大厚度、安装耳与接头，再用绝缘假件检查受压、闭盖及维修操作。通电前要取得引脚、NTC、保护板通信、充电截止电压及允许电流，并验证电源路径；尤其不能把 11.55 V 包直接接入按 7.72 V 对照开发的接口。

[现货总装 CAD](../../A14/cad/A14-stock-retail.scad) 默认打开原楔形。将 `FLAT_BASE=true` 切为 55.44 Wh 方案。[短主板定位](../../A14/pcb/A14-zoned-placement.kicad_pcb) · [原 40.53 Wh 对照](a14-battery.md) · [几何检查脚本](../../tools/fit/check_retail.py)

使用项目的 OpenSCAD、manifold3d 和 KiCad Python 环境，在仓库根目录运行以下命令。

```sh
build/step-env/bin/python tools/fit/check_retail.py --drawing docs/engineering/a14-retail-layout.png
openscad -D 'FLAT_BASE=true' -o /tmp/A14-stock-flat.stl A14/cad/A14-stock-retail.scad
```
