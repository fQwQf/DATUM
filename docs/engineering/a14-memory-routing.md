# A14 RK3588 参考主板的 LPDDR5 布线

2026-12-09。148 根内存信号中，62 根在原生 PCB 上连通，86 根待布。按原理图重新导出网表，逐根核对 CPU 与 DRAM 两端焊球。KiCad 9.0.2 报告几何违规 0 项、原理图与 PCB 差异 0 项。布线验收时原理图 ERC 有 30 个错误和 3 个警告；按键版曾降至 24 个错误，后续展开完整降压单元后报告为 75 个错误、2 个警告。[当前电源输入与 ERC](a14-pmic-inputs.md) [首启电路核验](a14-power-key.md) 机内 248 × 64 mm 短板另有定位工程，须按最终板形重新核对内存扇出与供电。[电气工程](../../A14/pcb/DATUM-A14-RK3588.kicad_pro) · [148 根逐网状态](../../A14/verification/memory-routing/connections.csv) · [短板布局](a14-service-layout.md)

| 新线 | CPU → DRAM | 平面长度 | 过孔 | 名义板级传播时间 |
|---|---|---:|---:|---:|
| A_DQ9 | U1.AB1 → U2.C14 | 25.136 mm | 3 | 163.28 ps |
| B_DQ0 | U1.H1 → U2.W15 | 24.448 mm | 4 | 166.93 ps |
| B_DQ6 | U1.G1 → U2.V10 | 17.029 mm | 2 | 115.11 ps |

保留已有 5,266 个走线段及过孔的位置、层别和尺寸，新增 29 段铜线与 9 个过孔。副本中分别移除三根新线上最长的一段，原生 DRC 的未连通数从 86 回到 89，新增报项正好指向这三根线。[逐线长度、换层与地孔距离](../../A14/verification/memory-routing/paths.csv)

## 布线取舍

A_DQ14 的一条候选走法能满足几何规则，但重新铺铜后，已有 A_DQ10 下方出现参考地缺口，因此舍弃。对最终方案，在板坐标 X 94–140、Y 9–64 mm 内，对完整落入该区域的已查高速主干按最长 0.025 mm 间隔比较新旧地铜。既有走线下未发现新增采样缺口。三根新线在已查主干上的缺口均位于距本网络过孔 0.85 mm 内。In8 上的短引出段尚需单独检查，孔边场分布及回流电感也须建模。[参考层覆盖明细](../../A14/verification/memory-routing/reference.csv)

沿用 v33 的 85 °C、1 A 独立激励铜面模型，七种供电工况均能求解。相对于旧板，最差压降增量最大的是 VDD2H，从 4.077 增至 4.161 mV。该结果用于比较改线对铜面的影响，实际电流谱、稳压器动态和焊球噪声裕量待验证。[各轨压降对比](../../A14/verification/memory-routing/rails.csv)

B_DQ0 与同字节 B_DQ6 相差约 52 ps（仅板级名义传播）。B_DQ0 换层处到贯穿所用信号层的最近地孔最远为 2.927 mm。时序收敛应按完整字节组及其选通时钟进行，并计入封装延时与实板叠层。布通比例不能换算为主板投产完成率。

## 复核

在仓库根目录用带 KiCad 9 pcbnew 模块的 Python 运行下列命令。脚本重新执行 DRC、导出网表并检查焊球映射，还从实际铜段和换层孔追踪本轮新增通路，输出 connections.csv、paths.csv 与原始 drc.json。

```sh
/usr/bin/python3 tools/verification/check_a14_memory.py build/a14-memory
kicad-cli sch erc --format json -o build/a14-memory/erc.json A14/pcb/DATUM-A14-RK3588.kicad_sch
```
