# Para Book Lite (A14) 电池选型与前舱试装

**历史对照。** 当前只采用单件现货成品包。如需开样、估价或修改总装，请使用[现货选型与 CAD](a14-stock-retail.md)。

2026-12-08。**原板基线 CAD 采用 CS-LVT120NB（7.72 V、5,250 mAh、40.53 Wh）的试装包络。72 Wh 继续作为量产目标。** 两者相差 31.47 Wh。优先保证寿命末期余量，同时避免移动主板、前扬声器和触控板。试装件尚未经 A14 电气承认。

![A14 电池前舱及触控板下方截面](a14-battery-fit.png)

## 公开销售的成品包

筛查了零售商的笔记本与平板替换包目录，按外形尺寸和电压初选，再逐件核对下表八款的商品变体。核对时 BatteryClerk 美元商店的八个变体均显示可售。价格为一件零售挂牌，按预算汇率 USD 1 = CNY 7.2 折算，不含运费、税及转接件。未下单；中国收货地的锂电运输、交期、批量库存均须单独核实。它们是第三方替换包，料号对应具体卖家变体。Wh 以商品的标称电压 × Ah 计算。

| 适配机型与在售料号 | Wh | 包络长 × 深 × 厚 mm | 名义 / 筛选后 Z 余量 mm | 单价 USD / 约 CNY | 取舍 |
|---|---:|---|---:|---:|---|
| Lenovo X12 · [CS-LVT120NB](https://batteryclerk.com/products/lenovo-thinkpad-x12-detachable-replacement-battery) | 40.53 | 246.89 × 97.54 × 3.302 | 1.198 / +0.528 | 79.39 / 572 | 试装首选；长边中部有短尾线，7.72 V。 |
| Dell XPS 13 9315 · [CS-DEX133NB](https://batteryclerk.com/products/dell-xps-13-9315-p1708ltw-xps-13-9315-d1705s-xps-13-9315-c0nnp-xps-13-9315-wp01kr-xps-13-9315-laptop-and-notebook-replacement-battery) | 46.78 | 258.06 × 112.52 × 3.810 | 0.690 / -0.031 | 74.69 / 538 | 11.55 V；厚度筛选余量为负。 |
| System76 Lemur Pro 9/10 · [CS-THM240HB.2](https://batteryclerk.com/products/system76-system-76-lemur-pro-10-system-76-lemur-pro-9-laptop-and-notebook-replacement-battery) | 71.61 | 247.90 × 99.57 × 5.334 | -0.834 / -1.707 | 61.39 / 442 | 7.70 V；仅名义厚度就超出触控板下空间。 |
| Lenovo Yoga 900S · [CS-LVS400NB](https://batteryclerk.com/products/lenovo-yoga-4s-yoga-900s-12isk-yoga-900s-12isk-replacement-battery) | 51.06 | 267.72 × 127.76 × 3.302 | 1.198 / +0.528 | 65.09 / 469 | 7.40 V；宽与深均超出前舱比较边界。 |
| Surface Laptop 1769 · [CS-MCR176SL](https://batteryclerk.com/products/microsoft-surface-1769-surface-1782-surface-2-lqn-replacement-battery) | 44.66 | 287.78 × 112.52 × 3.048 | 1.452 / +0.807 | 57.99 / 418 | 7.57 V；宽出约 27 mm，需迁移前扬声器并重做音腔。 |
| Galaxy Tab S9 Ultra · [CS-SMX910SL](https://batteryclerk.com/products/samsung-galaxy-tab-s9-ultra-sm-x910-sm-x910n-sm-x916-sm-x916b-sm-x916c-tablet-replacement-battery) | 41.90 | 226.57 × 117.09 × 2.286 | 2.214 / +1.646 | 38.39 / 276 | 3.88 V；深出约 1.1 mm，另需核低压大电流及连接器。 |
| Lenovo Yoga A12 · [CS-LVA120NB](https://batteryclerk.com/products/lenovo-yb-q501f-za1y0061us-yoga-a12-replacement-battery) | 38.00 | 251.71 × 104.65 × 3.048 | 1.452 / +0.807 | 48.39 / 348 | 3.80 V；价低，低压大电流和 1S 充电方案待另行开发。 |
| Surface Pro 4 · [CS-MIS172SL](https://batteryclerk.com/products/microsoft-1724-surface-4-surface-pro-4-replacement-battery) | 37.88 | 207.01 × 102.11 × 3.556 | 0.944 / +0.249 | 49.89 / 359 | 7.50 V；能放入前舱，筛选余量小于本轮 0.50 mm 目标。 |

**计算口径。** 座面 Z=0.95、触控板补强件底面 Z=5.45，可用高度 4.50 mm。名义余量为 4.50 − t。店页尺寸显示到 0.01 英寸，按四舍五入假设向上取半格 0.127 mm，再沿用厚度增长 10% 和装配公差 0.20 mm：筛选后余量 = 4.50 − 1.10 × (t + 0.127) − 0.20。原来 0.065 mm 对应设计图给定尺寸，未加目录取整项。表中 Z 单独核算，XY 不合格的型号仍列出供比较。上取半格不是厂商尺寸保证，10% 也不是厂商的寿命极限。以本轮希望再留 0.50 mm 的设计目标筛选，采购承认仍需最大外形和鼓胀数据。

目录初筛另有一款 71.28 Wh 的 CS-TNB200HB，标注尺寸换算得到约 1,370 Wh/L，商品图呈明显凸起的多节硬壳。该厚度缺乏可采信的尺寸图，已从可安装候选中剔除。[原商品记录](https://batteryclerk.com/products/toshiba-dynabook-ux-23jbr-dynabook-silver-6600mah-replacement-battery)

**为什么选 X12。** 相比 Dell 款少 6.25 Wh，但能多留下约 0.56 mm 的筛选余量。相比 Surface Pro 4，样品贵 US$29.50，换来约 2.65 Wh 和 0.28 mm 额外余量。比价格更低的 Galaxy Tab S9 Ultra 高约一倍的标称电压，在示例 20 W 电池输出下，理想电流约 2.59 A 对 5.15 A，前者对超薄线束及触点损耗更有利。A14 的充电器、放电峰值和 BMS 都尚未按任何候选定型，这一对比只用于选型。另一个经销商目录也列出了相同 X12 兼容料号及 40.53 Wh，核对时该渠道未显示现货。[第二渠道](https://batterybuyer.com/products/772v-5250mah-li-polymer-battery-fits-lenovo-thinkpad-x12-detachable-4053wh)

## 平面空间能换回多少容量

两只前扬声器之间净宽约 261 mm；在 Y=4 至主板前缘 Y=120，比较用矩形深 116 mm。它给出 30,276 mm² 的乐观上界，尚含止挡、壳边及接头应占的空间。X12 的名义投影约 24,080 mm²，占此上界的 79.5%。原 72 Wh 占位的投影为 28,448 mm²。换包后留出了接头适配、拆卸提拉与限位空间；这一版以更高的厚度余量和可采购性换取容量。

按 X12 整包外接体积推算，体积能量密度约 510 Wh/L。若统一厚度、保留 0.50 mm 筛选余量，允许的名义厚度约 3.328 mm。即使把前述矩形全部填满，同等密度也只约 **51.4 Wh**；要达到 72 Wh，整包需约 **715 Wh/L**，且还未扣导线和卡扣。分区厚度定制包可能利用补强件之外额外的 0.30 mm。推进 72 Wh 时，应拿分区限高图询有量产履历的供应商，再比较能量、寿命极限厚度和整包报价。

## CAD 与验证

- [内部 CAD](../../A14/cad/internal-fit.scad)按照商品尺寸在 XY 加半格，采用保守矩形包络，未按照片挖掉边缘以“创造”间隙。导轨与前后止挡距该包络 0.80 mm；座下保留 0.20 mm 绝缘与支承空间。照片显示短尾线从长边近中部引出。朝主板放置后，后缘至 J_BATT 预留 34 mm 宽、约 16 mm 深、2.35 mm 高的转接通道，前方留 34 × 8 mm 提拉区。通道是设计预留，接头系列、实际位置、弯曲半径、耳位及是否计入商品尺寸均待测。
- 从 [OpenSCAD 核验脚本](../../tools/fit/check_internals.py)重新导出：名义间隙 **1.198 mm**，包含目录取整、膨胀和装配公差的检具上方 **0.528 mm**。放大检具、线束及提拉空间均通过碰撞检查；0° / 105° 两个姿态与冻结外壳的几何双向差集均为 0。外形、扬声器、主板位置和触控板补强件沿用上一轮。本次仅将 A14 定位板原 `Battery_72Wh_10P` 字样改为待定接口，详细电气工程维持原版本。
- 含新包络的 A14 主要部件 XY 并集为 49,031 / 65,467 mm²（74.9%），XYZ 为 126.9 / 327.3 cm³（38.8%）。这些数据与历史内腔利用率共用同一核算口径；整机俯视空白包含不同高度的拆装通道。

## 样件与成本边界

首件机械验证可先按 1 件 **US$79.39（约 572 元）** 单独预算。5,000 台成本模型里的 210–430 元仍是原 72 Wh 定制包工程预算，不能作为本替换包的批量采购价。供应商未给出批量报价或整机适用认证。试装优先用等尺寸绝缘假件核对扣持点，再用未通电样包测最大厚度（含 BMS、尾线折叠和凸点）、受力边框、提拉及接头插拔。原机拆装涉及固定胶带，需验证 A14 无胶托持与抗跌落、不挤压软包。[Lenovo 原机维修手册，第 61–62 页](https://download.lenovo.com/pccbbs/mobiles_pdf/x12_detachable_gen1_hmm_en.pdf)

通电前须取得包厂对串并配置、充电截止电压、持续/脉冲放电、NTC、总线协议、引脚定义和保护功能的确认，校验适配 PCB 与充放电策略。量产另核批次一致性、UN 38.3 运输测试摘要、寿命末期尺寸和五年备件供货。
