# Para Book Lite (A14) 首启电源输入与就近去耦

参考板现已画入可断开的稳压 4 V 台架入口。机内电池和适配器前级仍待设计。[台架供电和验收](a14-4v-feed.md)

**RK806-1 的 VCCA、VCC1 和 VCC2 现已在参考板上接入本地 SYS_4V0。** 原厂规定，VCCA、VCC1、VCC2 均高于 VB_OK 才能响应按键起动。此前 VCC1 和 VCC2 的四个焊盘均无网络；本次已完成原理图、PCB 和制板图形的对应连接。4 V 前级、BUCK1/2 的输出功率级、反馈及复位仍待完成，当前处于参考板开发阶段。[KiCad 工程](../../A14/pcb/DATUM-A14-RK3588.kicad_pro) · [RK806 数据手册第 25 页](https://www.rockchip.fr/RK806%20datasheet%20V1.0.pdf)

![A14 原生 PCB 背面和内层 4 V 铜线](a14-pmic-inputs.png)

| 输入 | 原生焊盘 | 本地输入电容 | 参考板位置，KiCad XY，mm |
|---|---|---|---|
| VCC1 / BUCK1 | U20.52、U20.53 | C217，22 µF / 10 V，0805 | B.Cu，95.82，64.00 |
| VCC2 / BUCK2 | U20.33、U20.34 | C218，22 µF / 10 V，0805 | B.Cu，99.06，52.98 |

**板上空间与布线取舍。** 沿用友善 CM3588 Plus 第 16 页每路各设一只 22 µF 输入电容的做法，将两只 0805 放在电源芯片背面同侧，分别靠近对应的成对输入脚。两支路各用两个 0.22 mm 钻孔接入内层 4 V 铜线，电容接地端各用两个接至 In8 地层的 0.10 mm 激光孔。过孔沿焊盘外侧引出。板框和安装孔沿用既有参考板。KiCad 输出的整板 STEP 读回 171 个实体，两只电容采用厂家尺寸上限 2.20 × 1.45 × 1.45 mm，与其余已建模元件的最小距离分别为 1.400、0.945 mm。整板导出时还修正了按键电路 C216、R205 的模型路径，使其从项目自带的 STEP 库加载。机内短板需按实际新位置再验。[参考电路](https://wiki.friendlyelec.com/wiki/images/2/2b/CM3588_Plus_2404_SCH.pdf) · [电容规格第 2 页](https://www.mouser.cn/datasheet/3/76/1/GRM21BR61A226ME44-01A.pdf) · [最大包络 STEP](../../A14/pcb/Packages.3dshapes/Murata-GRM21BR61A226ME44-max.step)

## 小批采购

两处共用村田 GRM21BR61A226ME44L，22 µF、10 V、X5R、±20%。2026-12-09 在 e络盟中国查到剪切带 **5 只起、5 只倍数**，5 只档含税 ¥2.6555/只。页面显示可从英国库存发往中国，约 5–6 个工作日。大陆库房同料现货和贴片厂实报价待核，可按完整料号向大陆贴片厂配料。按目录价，一台耗用约 ¥5.31，首次买 5 只支付 **¥13.28**，余 3 只；五台耗用 10 只约 **¥26.56**。运费和贴装另计。22 µF 为标称值，4 V 直流偏压、温度和纹波下的有效容量及实际输入压降待核。[人民币报价与库存地](https://cn.element14.com/murata/grm21br61a226me44l/cap-22uf-10v-mlcc-0805/dp/3581407) · [村田特性工具](https://ds.murata.co.jp/simsurfing/mlcc.html?lcid=en-us&partnumber=GRM21BR61A226ME44L)

## 工程核验

- 原生 DRC 几何违规 0 项，原理图对板差异 0 项。剩余 86 个未接项与改前的内存网络一致，原有 62/148 根内存连接和三根最近新增线的长度均已复验。Gerber 回读核对四个 PMIC 输入焊盘与两只电容全部八个焊盘的铜层、阻焊及锡膏开窗。[检查程序](../../tools/verification/check_a14_power_key.py) · [内存逐网清单](../../A14/verification/memory-routing/connections.csv)
- 在四个独立副本中切断引脚处的输入走线（包含北侧共用短铜段时连同短铜段移除）。针对 33、34、52、53 脚的未接项分别从 86 增至 87、88、87、87。新增项均在 SYS_4V0，均含对应引脚。北侧两输入共享一段铜，34 脚试验切出了两个断点。
- 对板坐标 X=90–103、Y=49–68 mm 内的 PCIe／DDR 信号，按实际线宽比较铺铜前后对应参考地。15 个网络、269.85 mm 走线在该窗口内没有新增参考地铜覆盖损失。满载能力仍须核实工厂叠层、过孔镀铜、实际电流和温升，再测输入脉冲压降与纹波。
- 本次在原理图中放置了完整 U20.C 单元，使其余降压通道的引脚也接受 ERC。未接入的供电、开关、反馈等引脚现在逐项报出。**当前 ERC 为 75 个错误、2 个警告**；展开前为 24 个错误、3 个警告。下一阶段应先闭合 4 V 来源与保护，再对应 BUCK1/2 的输出、电感、取样点和复位链，完成后才具备安排上电验证的条件。[当前原始 ERC 报告](../../A14/verification/RK806-buck-inputs-ERC.json) · [先前按键工程与报告](a14-power-key.md)

在仓库根目录执行以下命令可重新导出并核验。

```sh
python3 tools/verification/check_a14_power_key.py build/a14-pmic
/usr/bin/python3 tools/verification/check_a14_memory.py build/a14-memory
kicad-cli sch erc --format json -o build/a14-pmic/erc.json A14/pcb/DATUM-A14-RK3588.kicad_sch
kicad-cli pcb export step --force -o build/a14-pmic/reference-board.step A14/pcb/DATUM-A14-RK3588.kicad_pcb
```
