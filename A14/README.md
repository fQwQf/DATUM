# Para Book Lite（工程目录 `A14/`）

14.0" 3:2 纯无风扇超薄 Linux 轻薄开发本，锁定 **Rockchip RK3588**（6–8 W 温控软限功 + 1.0 mm 铜均热板直导 `#23262A` 全铝机身），整机包络 `308 × 218 × 11.8→10.4 mm`，底盖仅 6 颗防丢 `Torx T5` 螺钉实现单面快拆。

## 目录结构与当前工程状态

1. **可立即打样验证的真实焊盘子板与固件（EVT-0 台架级）**：
   - [`pcb/core-host/A14-Core-host.kicad_pro`](pcb/core-host/A14-Core-host.kicad_pro)：真实 `TPS56837` 4.0 V / 3 A 供电短主板与 6 A 弹片接口（可立即打样做假负载首件，详见[`a14-host-power.md`](../docs/engineering/a14-host-power.md)）。
   - [`pcb/core-3588l/A14-Core-3588L.kicad_pro`](pcb/core-3588l/A14-Core-3588L.kicad_pro)：对准 `Core-3588L` 556-land 模块与中央避让铣窗的首启供电/串口/USB 恢复载板（详见[`a14-core-carrier.md`](../docs/engineering/a14-core-carrier.md)），配套独立烧录工装 [`prototypes/A14/USB-loader`](../prototypes/A14/USB-loader/README.md)。
   - [`firmware/`](firmware/a14-nvme.dtsi)：设备树片段与参考固件 SHA-256 锁定记录（详见[`a14-reference-boot.md`](../docs/engineering/a14-reference-boot.md)）。
2. **模块化三板定型拓扑与水密三维 CAD**：
   - [`cad/Para_Book_Lite_Modular.scad`](cad/Para_Book_Lite_Modular.scad) · [`1:1 包络 DXF`](cad/Para_A14_308x218_6Screw_T5_Envelope_1to1.dxf) · [`水密 STL`](cad/stl) · 现货电池试排 [`cad/A14-stock-retail.scad`](cad/A14-stock-retail.scad)。
   - [`pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro`](pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro)（带 `19.05×22.85 mm` 实铣 `Edge.Cuts` 避空窗）+ [`pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro`](pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro) + 左右通用 [`Para-USBC-Service`](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)（总线归并级 0-DRC 架构拓扑板，闭壳投板前须填入完整连接器与 EC 引脚）。
3. **10 层 HDI 芯片直贴参考工程（量产 `Para-Core-A` 预研基线）**：
   - [`pcb/DATUM-A14-RK3588.kicad_pro`](pcb/DATUM-A14-RK3588.kicad_pro)：含真实 1088 球 `RK3588` 与 315 球 `LPDDR5` 共 2,356 焊盘，已完成 `66/148` 根 DDR 内存线与局部阻抗核算（[`verification/`](verification/A14-33-memory-summary.csv)、[`a14-memory-routing.md`](../docs/engineering/a14-memory-routing.md)）。
