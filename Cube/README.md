# Para Cube（v1.1 · 方案 A 定型）

静音全闪 + 双 2.5" SATA 桌面混合 NAS 与个人开发节点，直接复用 Para Book（P15）的 **此芯 P1 (CD8180)** 与标准 UEFI 平台。

**本轮首件状态**　两只完整托盘、可换尾扣和顶盖风扇已纳入 CAD，现有板新增四线风扇接口与四张全长 2280 卡的安装范围。价格、装配顺序和待测项见[四机型试制记录](../docs/engineering/pilot-build.md)。

**双 SATA 抽屉首件**　两仓均配有侧销、四点硅胶垫和前端旋转锁扣，15 mm 上限盘已通过 120 mm 数字抽拉检查。可打印单仓检验取盘手感及锁止力。22 针国产插座另有无源试板。[装配余量、选型和人民币成本](../docs/engineering/cube-sata.md)

**双盘供电台架**　两路 5 V 保护板可独立打样。每仓单独限流、使能和监测，盘端压降与上升时间待测。[KiCad 工程](pcb/sata-power/Cube-SATA-5V.kicad_pro) · [成本和验收](../docs/engineering/cube-sata-power.md)

**20 V 转双盘与 USB 共轨**　降压原理图和两仓实际铜线核算已完成。上游选 TPS56837，两仓低阻保护各用一张相同的 52 × 24 mm 板，已经布线并装入 CAD。[机内保护板](pcb/sata-bay/Cube-SATA-bay.kicad_pro) · [安装剖面、工艺与成本](../docs/engineering/cube-bay-power.md)。[上游 KiCad 工程](pcb/5v-buck/Cube-5V-buck.kicad_pro) · [盘端余量、1／5 台成本与测试](../docs/engineering/cube-spinup.md)

**单仓关断与故障验证**　每仓加入 1 kΩ 放电电阻。两仓同时起转的高温盘端低点估算为 4.7846 V，USB 合计 3 A 时的单仓快跳仍须台架测量。[放电边界、两档 USB 负载和验收程序](../docs/engineering/cube-bay-power.md#关断放电与单仓故障)

## v45 目标规格
- **整机尺寸**：`156 × 156 × 68 mm`，曜石石墨（`#23262A`）CNC 一体铝壳，顶部左上角 0.2 mm 阴刻双线基准标（Mark #1）
- **免工具快拆**：顶部悬浮盖采用**磁吸 + 尾部拨扣**零螺丝快开，直达 4 槽免工具弹片 M.2 2280 NVMe；前部下层配备 **2× 2.5" SATA3 免工具硅胶减震抽屉**（兼容 7 / 9.5 / 15 mm 厚度）
- **主板平台**：`142 × 142 × 1.6 mm` 10 层 HDI；CD8180（28 W TDP）+ 32/64 GB LPDDR5 + PCIe Gen4 Switch + **ASM1166** 双路 SATA3 控制器 + 双 2.5GbE + **板载开源 BMC/KVM（独立管理 RJ45，远程进 UEFI）**
- **散热风道**：底部内切进风 + `120 × 120 × 15 mm` 低转速静音大扇垂直吹透，顶盖 360° 环形缝排风，28 W 满载噪声 `<20 dBA`

## 文件清单
- `cad/Para_Cube_v1.1.scad`：整机 CNC 外壳与双仓结构源码
- `pcb/Para_Cube_v1.1_CD8180_Mainboard.kicad_pcb`：10 层 HDI 主板布局
- `BOM_PowerTree.md`：电源树、高速通道分配与千片级目标 BOM
