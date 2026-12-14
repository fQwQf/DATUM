# Para Book（工程目录 `P15/`）

15.3" 16:10 高性能标准 UEFI 工程开发本，锁定 **此芯 P1（CD8180，28 W 双静音涡轮散热）**，整机包络 `348 × 238 × 16.8 mm`，配备 `320 mm` 右侧独立导航列工程键盘、双免工具 M.2 2280 NVMe 与零胶水快拆电池（早期现货 `CS-MSZ160NB` 88.92 Wh → 量产 94 Wh）。

## 目录结构与当前工程状态

1. **可立即打样验证的真实焊盘子板与机械检具（EVT-0 台架级）**：
   - [`pcb/ssd-power/P15-2280-power.kicad_pro`](pcb/ssd-power/P15-2280-power.kicad_pro)：真实 `TPS22965` 双 M.2 2280 独立受控 3.35 V 供电试板（已完成双盘各 3 A 压降预算，详见[`p15-ssd-power.md`](../docs/engineering/p15-ssd-power.md)、[`p15-ssd-bus.md`](../docs/engineering/p15-ssd-bus.md)）。
   - [`pcb/display/P15-CD8180-Display.kicad_pro`](pcb/display/P15-CD8180-Display.kicad_pro)：基于 `Orion O6` 原理图球位的 40P eDP 高速屏口与 HPD 局部验证板（详见[`屏口开发说明.md`](pcb/display/屏口开发说明.md) 与 [`p15-display-lead.md`](../docs/engineering/p15-display-lead.md)）。
2. **制程分级定型拓扑与 `+0.35 mm` 防压屏三维 CAD**：
   - [`cad/Para_Book_Modular.scad`](cad/Para_Book_Modular.scad) · [`1:1 顶盖公差 DXF`](cad/Para_P15_348x238_NY1_0p35mm_Relief_1to1.dxf) · [`水密 STL`](cad/stl)：在 4.8 mm 铝 A 壳内侧增设 `+0.35 mm` 台阶式沉槽消除 `15.3" NY1` 120 Hz 屏零厚度余量风险，并将 eDP 座外移至底盖单面直达区（免拆键盘）。
   - 核心算力搭载与 `Para Cube` 100% 通用的 [`Para-Core-P1`](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)（70×52 mm），配合 [`pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro`](pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro) T 型 6 层标准通孔母板与左右 [`Para-USBC-Service`](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)（总线归并级 0-DRC 架构拓扑板，闭壳投板前须展开全引脚与 EC 电路）。
