# A14、P15 屏仓与现货面板

**P15 优先借样或单片试装京东方 NE153QDM-NY1。A14 继续找原定 14 英寸面板。** 两者的正式目标仍为 14.0 英寸 3:2 和 15.6 英寸 16:10，均要求雾面、120 Hz、VRR 与 DC 调光。现货候选分别为 13.5 和 15.3 英寸，均未进入装机 BOM。本轮在独立 CAD 中试切原盖内侧，正式整机 CAD、边框、盖厚和标记保持原设计。[设计规格，第 2 页](../spec/DATUMA14P15DesignSpecification.pdf) · [试排 CAD](../../shared/cad/laptop-panel-fit.scad)

## 盖内最紧位置

![经过背盖标记的实际 CAD 剖面](laptop-panel-fit.png)

模型以盖闭合时的内表面为 Z0，相机边为 Y0。A14 盖为 308 × 218 × 3.60 mm，P15 为 348 × 238 × 4.80 mm。试切采用 1.25 mm 内圆角，保留相机侧 5.50 mm 通长结构带，铰链侧分别留 9.00、8.50 mm。面板包络按每边 0.30 mm 扩张，扩张后的前缘距结构带 0.24 mm。盖背留 0.90 mm 铝，原标记下实际剩 0.68 mm。面框、前垫、压缩后背垫和翘曲／制造预留分别取 0.40、0.15、0.20、0.15 mm。以上均为试排假设，尚无薄壁平面度实测。

| 机型与尺寸来源 | 外包络 W × H × T（mm） | 铰链侧剩余 | 厚度剩余 | 工程判断 |
|---|---:|---:|---:|---|
| P15 NE153QDM-NY1，Panelook 索引短尺寸 | 334.47 × 214.92 × 2.45 | +8.24 mm | +0.55 mm | 可进入接头和屏线试排；先核实尾板是否计入。[目录](https://www.panelook.com/NE153QDM-NY1_BOE_15.3_LCM_parameter_67207.html) |
| P15 同一料号，ENLCD 长尺寸 | 334.47 × 222.92 × 3.00 | +0.24 mm | 0.00 mm | 模型刚好相切。折返屏线、局部凸点或超出预算的翘曲都可能使首件无法闭合。[供应商规格](https://www.enlcd.com/products/39016) |
| P15 NE153QDM-NZ1 | 334.47 × 214.92 × 4.60 | +8.24 mm | −1.60 mm | 全厚包络失败。没有最大厚度位置图前不选用。[目录](https://www.panelook.com/NE153QDM-NZ1_BOE_15.3_LCM_overview_65321.html) |
| A14 京东方 TV140WTM-NH0，14.0 英寸 3:2 现货对照 | 301.51 × 208.61 × 2.75 | −5.95 mm | −0.95 mm | 左右各差 1.56 mm，且为镜面 2160 × 1440、60 Hz、30 针，未选用。[供应商规格](https://www.enlcd.com/products/37983) |
| A14，Framework 原版 FHD+，仅作几何基准 | 290.23 × 212.78 × 2.10（厂图最大值，含 PCB） | −10.12 mm | −0.30 mm | 是矩形外包络与结构带相交，实际尾板可能只占局部。此数据属于原版屏。[原厂机械图](https://github.com/FrameworkComputer/Framework-Laptop-13/blob/9680262347b80efe2314673bf1f26eb955165fca/Display/fw_13_5_inch_display.pdf) |
| A14 NE135A1M-NY1，2.8K | 已知有效显示区 285.293 × 190.195；含尾板外廓、接头高度待测 | 待测 | 待测 | 13.5 英寸，显示区有圆角。不能据原版 CAD 给出装配结论。[面板资料](https://www.enlcd.com/products/39068) · [整机厂屏幕说明](https://frame.work/products/display-kit) |

在这版结构带内，A14 面板的名义高度上限为 **202.66 mm**，厚度上限为 **1.80 mm**。P15 分别为 **223.16 mm、3.00 mm**。这组尺寸可直接用于询问维修屏商家。需要标签正反面照片、玻璃和尾板分段尺寸、插座面向／坐标、配插头与胶带的最大厚度。P15 两条目录尺寸不一致的原因尚未查明。只有实测尾板为局部台阶时，才有依据在对应位置另做避让。

## 单片与五片成本（人民币）

| 料号 | 大陆零售页面线索 | 同料号第二价格依据 | 选择 |
|---|---|---|---|
| A14 TV140WTM-NH0 | 完整料号的大陆含税价待核。 | 深圳 ENLCD 翻新单片 USD 51，约 **¥340.34／¥1,701.70**。[ENLCD](https://www.enlcd.com/products/37983) | 同对角线、比例合适，但机电与光学均未达到要求。 |
| A14 NE135A1M-NY1 | 多型号合售页起价 ¥220，无法拆出该屏单价。[淘宝](https://www.taobao.com/list/item/S3FZbHZwVW1wTS9wSG1yaXYySzBGZz09.htm) | 深圳有办公室的 ENLCD 对应 SKU 折合 **¥460.46／片、¥2,302.30／五片**，网页默认成色为翻新。[ENLCD](https://www.enlcd.com/products/39068) | 只留作参考，当前不为它采购或改边框。 |
| P15 NE153QDM-NY1 | NY1／NY3 合售页 ¥280。若商家确认为 NY1 同价，屏体 **¥280／¥1,400**。[淘宝](https://www.taobao.com/list/item/862250460910.htm) | ENLCD 同料号翻新报价折合 **¥520.52／¥2,602.60**。[ENLCD](https://www.enlcd.com/products/39016) | 优先问能提供分区厚度实测且可单片退换的国内商家。 |
| P15 NE153QDM-NZ1 | 标明完整型号的页面索引价 **¥320／¥1,600**。[淘宝](https://www.taobao.com/list/item/MmZaS1hMb05iWXErTTQzUUZiNUR1UT09.htm) | 厚度包络明显超限。 | 不列入首件采购。 |

淘宝金额取公开索引，缺少实时库存、税运、发货地及成色确认。五片按同单价计算，无阶梯折扣。两款高刷屏在 ENLCD 的 SKU 分别为 ENLCD0039068（USD 69）、ENLCD0039016（USD 78），按项目口径 1 元 = USD 0.14985 换算，境外结算价格单列。金额均只含屏体，屏线与边框另计。[人民币基准](china-pilot.md) · [候选料号登记](pilot-bom.csv)

## eDP 屏线、实际时序与点亮条件

用公开机器读到的 EDID 逐项取像素时钟，含消隐。假设无压缩 RGB 4:4:4、每通道 8 位，需求为像素时钟 × 24；HBR2 四通道的有效上限为 4 × 5.4 × 0.8 = 17.28 Gbit/s。余量只筛选时序，板端仍需以 DPCD、实际链路训练和图像测量核实。

| 面板／时序 | 像素时钟 | 所需 Gbit/s | 相对 HBR2 四通道 |
|---|---:|---:|---:|
| A14 候选 2880 × 1920，120 Hz | 742.733 MHz | 17.826 | **超 0.546** |
| A14 候选 2880 × 1920，60 Hz | 371.370 MHz | 8.913 | 余 8.367 |
| P15 NY1，2560 × 1600，120 Hz | 554.880 MHz | 13.317 | 余 3.963 |
| P15 NY1，2560 × 1600，60 Hz | 277.440 MHz | 6.659 | 余 10.621 |

RK3588 的 HDMI/eDP 复用输出在 eDP 模式最高 5.4 Gbit/s／通道，8/10 bpc。这块 A14 候选的原生 120 Hz 时序超出原生 eDP 预算。60 Hz 可作台架基准，仍需实板验证。P15 的 BOE0C85 与 BOE0D6C 两份同料号 EDID 给出相同的 120/60 Hz 时序；两份样本均记录了 30–120 Hz 范围。首件应在 CD8180 实际输出上测 VRR，另用光电探头测低亮度调光波形。DC 调光无法从 PWM 输入引脚或 EDID 判断。[RK3588 Datasheet](https://rockchip.fr/RK3588%20datasheet%20V1.3.pdf) · [A14 候选 EDID](https://github.com/linuxhw/EDID/blob/master/Digital/BOE/BOE0CB4/B8FE11535CE4) · [P15 样本一](https://github.com/linuxhw/EDID/blob/master/Digital/BOE/BOE0C85/11FD714BCD63) · [P15 样本二](https://github.com/linuxhw/EDID/blob/master/Digital/BOE/BOE0D6C/8F8F3F3338D4)

P15 的既有 J1 为 I-PEX 20455-040E-76 候选座，18–21 接面板 3.3 V，27 为 HPD，32、33 为背光使能和调光，36–39 为独立背光供电。Framework 公布的旧屏脚表把 22 定义为 SELF_TEST，P15 板端 22 留空；Framework 只明确说明新旧屏用同接口。NY1 的 40 针、四通道规格无法确定线束另一端的脚序、触点面或背光电压。需取得**具体屏与线束两端**资料后核线、确认背光电源，再限流点亮。两款主板不共用此针表。[P15 板端针表](../../P15/pcb/display/DP2-pin-map.csv) · [Framework 连接器说明](https://github.com/FrameworkComputer/Framework-Laptop-13/blob/9680262347b80efe2314673bf1f26eb955165fca/Display/README.md)

P15 主板侧已完成带锁杆焊盘与固定线段试排，转轴活动段待实样。[板端位置、线束加工与检具](p15-display-lead.md)

## 来料和复现

1. P15 先测不带线、插入原配线、贴好拉带三个状态的最大厚度和位置。卡尺测金属边框，玻璃、偏光片和软排线不施加夹力。厚度检具平放打印，以塞尺验槽宽，另用等厚硬片模拟堆叠。A14、P15 两个槽宽分别为 1.80、3.00 mm。
2. 记录显示区相对四边偏移、圆角、尾板分区和线的最小动态弯曲半径。在真实屏侧接头位置与转轴出线口间试走线，检查闭合、105° 与最大开角的拉扯、夹线及维修拔线空间。实测完成前，整盖 CNC、倒扣面框、屏线长度和背光电源均未定版。
3. 在已兼容的供体机上先读取 EDID。用下列命令复核供应批次的原生时序；工具只列逐行扫描的详细时序，正余量不代替显示通道测试。

从仓库根目录运行。CAD 检查用 OpenSCAD、Python、numpy、manifold3d；生成图另需 matplotlib、Noto Sans CJK。

```sh
python tools/fit/check_laptop_panels.py
openscad -o P15-panel-limit.stl -D 'MODEL="P15"' -D 'PART="coupon"' shared/cad/laptop-panel-fit.scad
openscad -o A14-panel-limit.stl -D 'MODEL="A14"' -D 'PART="coupon"' shared/cad/laptop-panel-fit.scad
edid-decode panel.edid | python tools/verification/check_panel_timing.py
```
