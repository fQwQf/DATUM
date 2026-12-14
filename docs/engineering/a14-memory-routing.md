# Para Book Lite (A14) RK3588 参考主板的 LPDDR5 布线

2026-12-09。148 根内存信号中，66 根在原生 PCB 上连通，82 根待布。按原理图重新导出网表，逐根核对 CPU 与 DRAM 两端焊球。KiCad 9.0.2 报告几何违规 0 项、原理图与 PCB 差异 0 项。本次复跑原理图 ERC，仍有 75 个错误和 2 个警告。[当前电源输入与 ERC](a14-pmic-inputs.md) [首启电路核验](a14-power-key.md) 机内 248 × 64 mm 短板另有定位工程，须按最终板形重新核对内存扇出与供电。[电气工程](../../A14/pcb/DATUM-A14-RK3588.kicad_pro) · [148 根逐网状态](../../A14/verification/memory-routing/connections.csv) · [短板布局](a14-service-layout.md)

## 这次接通的四根数据线

| 数据线 | CPU → DRAM | 平面长度 | 过孔 | 名义板级传播时间 |
|---|---|---:|---:|---:|
| A_DQ2 | U1.T1 → U2.E2 | 11.870 mm | 2 | 82.78 ps |
| A_DQ8 | U1.AB2 → U2.D15 | 23.205 mm | 2 | 154.72 ps |
| A_DQ14 | U1.AA1 → U2.E10 | 20.457 mm | 4 | 141.49 ps |
| D_DQ7 | U1.B17 → U3.T11 | 17.976 mm | 3 | 125.40 ps |

![四根新线在 PCB 上的实际投影及换层孔](a14-memory-routes.png)

沿用现有十层板和孔型，在原有焊球之间增加 32 段铜线与 11 个过孔。逐项比较改板前后的 KiCad 数据，原有 5,371 个线段及过孔的 UUID、位置、层别和尺寸均一致，199 个封装及其焊盘网络和位置也一致。在单独副本中各移除一段新线后，未连通网络从 82 回到 86，重新报出的正好是上述四根。[逐线长度、换层与地孔距离](../../A14/verification/memory-routing/paths.csv)

## 走线与供电取舍

A_DQ8 的主干走 In5，A_DQ14 走 In2。两线有一段平面投影接近重合，中间隔着 In4 参考地铜。旧版尝试过的 A_DQ14 路径会在 A_DQ10 下方留下地铜缺口，本次采用了不同的换层位置。D_DQ0、D_DQ1 的候选路径虽能连到 DRAM，却在重铺铜后断开 0.75 V 供电。两条均已舍弃，当前整板原生 DRC 的 82 项未连通均为待布内存信号。

在板坐标 X 94–140、Y 9–64 mm 范围内，对完整落入区域的已查高速线段按最长 0.025 mm 间隔比较改线前后的参考地铜。原有线段下方未发现新增采样缺口。自 v33 起新增的七条线上，所查主干的缺口均在本网络过孔 0.85 mm 内。In8 的短引出段、换层处的回流电感和过孔残桩仍需单独建模。[参考层覆盖明细](../../A14/verification/memory-routing/reference.csv)

用同一套 85 °C、1 A 独立激励铜面模型比较改线前后的七种供电工况。最差压降增量最大的是 VDD2H，由 4.161 增至 4.277 mV。该模型只评估静态铜损，动态电源完整性仍需仿真和实测。[各轨压降对比](../../A14/verification/memory-routing/rails.csv)

A 通道高字节的 A_DQ8、A_DQ9、A_DQ14 之间已有约 21.8 ps 的名义板级时差，B_DQ0 与 B_DQ6 相差约 52 ps。A 通道高字节的 WCK1 和 DQS1 仍待布；待完整字节组走通后，再按芯片封装延时、实际叠层和目标速率收敛时序。现阶段采购 BOM 没有新增料号，现有 HDI 制程的小批报价及板厂确认仍待取得。

上一轮由 59 根增至 62 根，接通了 A_DQ9、B_DQ0、B_DQ6，本轮复测时三根均保持连通。

## 复核

在仓库根目录用带 KiCad 9 pcbnew 模块的 Python 运行下列命令。脚本重新执行 DRC、导出网表并检查焊球映射，还从实际铜段和换层孔追踪从 v33 起新增的七条通路，输出 connections.csv、paths.csv 与原始 drc.json。

```sh
/usr/bin/python3 tools/verification/check_a14_memory.py build/a14-memory
kicad-cli sch erc --format json -o build/a14-memory/erc.json A14/pcb/DATUM-A14-RK3588.kicad_sch
```
