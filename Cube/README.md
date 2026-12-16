# Para Cube（工程目录 `Cube/`）

静音全闪 + 双 2.5" SATA3 桌面混合 NAS 与个人 Linux / AI 开发工作站节点，与 **Para Book** 共享 **此芯 P1（CD8180，12 核 ARMv9 + 32GB/64GB LPDDR5）** 与标准 EDK2 UEFI 固件生态。通过砍掉机内低频使用的内置 `NanoKVM`（第三网口模块，改由按需外接 **[`Para Hub KVM`](../Hub/README.md)** 实现），机箱从 `134 × 134 × 74 mm` 紧凑回归至 **`128.0 × 128.0 × 70.0 mm`（体积缩减 13.7%，单机立省 ~¥210）**，同时彻底打通右侧垂直冷风直吹烟囱。

![Para Cube 128x128x70mm 桌面混合 NAS 与工作站 1:1 CAD 光追渲染图](../docs/renders/Para_Cube_Workstation_NAS_Cycles_Render.png)
> *Para Cube（128.0 × 128.0 × 70.0 mm）：左中为前/左/右/顶四面 100% 零散热缝的全高一体铝筒、齐平内嵌磁吸防尘顶盖与磁吸前盘仓门，右中为 360° 闭合顶框下内沉 28 孔竖向精密格栅（内置 45° 阳极黑遮光降噪百叶）及纯粹后置 I/O 与 Para_Cube_Power_SATA_Backplane_4L*

## 一、紧凑实机定型架构（`128.0 × 128.0 × 70.0 mm`，防尘美学与纯粹接口）

针对 1–25 台低批量直接发厂生产、收到即可组装开机的需求，基于现货 **`Radxa Orion O6N`（`120 × 120 mm` Nano-ITX，严格对齐瑞莎官方 `v1.11` DXF 五颗非对称 M3 孔位）** + 紧凑化全真实引脚 4 层背板 **`Para_Cube_Power_SATA_Backplane_4L`（`104.0 × 50.0 × 1.60 mm`）**：

- **四大工业设计与内部重排升级**：
  1. **四面零开缝全高一体铝筒 + 齐平内嵌磁吸顶盖 + 仅背部 28 孔内沉精密格栅**：取消左、右两侧与顶部接缝处的全部水平排风豁口，`6063-T5` 铝套筒直通 `70.0 mm` 全高（左、右两面零 CNC 开孔，机加工由 4 面装夹减为正反 2 面装夹，小批单件壳体降本 ~¥20）；`2.6 mm` 齐平内嵌式磁吸无孔顶盖（背面中心带隐藏指尖轻掀斜口）实现 1 秒免工具开盖直达上层 `Orion O6N / Para-Core-P1` 与 M.2 2280 SSD；仅在背面 `360°` 连续实心上边框下方设 **28 孔内沉竖向精密跑道格栅（`2.95 × 7.80 mm`，净有效排风截面 `592 mm²`，内置 `45°` 阳极黑遮光导流百叶）**。
  2. **正面与左右侧面零线缆极简一体块**：`Orion O6N` 设定 `O6N_Y_OFF = +1.80 mm`，使其后排接口零缝隙贴合后壁，而前沿凸出的 `J2` 端子完全落入前壁内侧盲槽（正面保持 `1.6 mm` 完整实心铝板零主板开孔）；双 `2.5"` SATA 抽屉隐藏在齐平嵌入式阳极氧化铝**磁吸前门**后方。
  3. **背面接口极简纯粹化（零第三网口，`±0.15 mm` 精确轮廓阶梯止口）**：上排精确贴合 `Orion O6N` 的 `2× 2.5GbE RJ45`（双网聚合/软路由刚需）、`USB 2.0`、`双层 USB 3.2`、6 顶点斜角竖置 `HDMI` 与 5 顶点单斜角竖置 `DP 1.4`（冗余 `DC 5525` 遮蔽于盲孔内）；**下排彻底移除突兀的独立百兆 KVM 网口，仅保留 1 个垂直对齐于 `DP 1.4` 正下方（`X = +41.53 mm`）的 `100W USB-C PD` 主供电口与 `PD OK` 指示灯**。
  4. **`5.0 mm` 内缩暗影进风底座 + 双侧内壁暗铣垂直导风槽**：底部齐平内嵌风扇座配 `5.0 mm` 内缩暗影脚柱（四周进风环幕增至 `2,280 mm²`、`+25%`），搭载全球通用可独立快拆更换的标准 `12015` 4-Pin PWM 静音风扇；左右内壁暗铣双侧垂直旁路导风槽（`+246 mm²` 跨层流通截面，外壁零痕迹）并将上层计算散热舱净高扩展至 `24.6 mm`（`+20%` 鳍片容积），顺应热浮力直吹后从背部单向排出，零热风回吸短路。
- **工程交付物入口**：
  - 总装与上电 SOP：[`Assembly_and_Bringup_SOP.md`](Assembly_and_Bringup_SOP.md) · 电源树与 BOM：[`BOM_PowerTree.md`](BOM_PowerTree.md)
  - 紧凑 100W PD + 12.06V/5.081V + 双错峰 eFuse 双 SATA 背板（`104×50×1.6 mm` 4L 免 VIPPO，`0 ERC / 0 DRC`）：[`pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro`](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L.kicad_pro) · [嘉立创直传 Gerber 包](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L_JLCPCB_Direct_Upload.zip) · [原理图 PDF](pcb/power-sata-backplane/Para_Cube_Power_SATA_Backplane_4L_Schematic.pdf)
  - 三维 CAD 与制造图纸：[`cad/Para_Cube_O6N_Assembly.scad`](cad/Para_Cube_O6N_Assembly.scad) · [`1:1 顶底板 CNC DXF`](cad/Para_Cube_O6N_Plates_1to1.dxf) · [`水密 STL（含磁吸前门与无孔悬浮顶盖）`](cad/stl)

## 二、千台量产（MP）模块化架构基准与早期分立台架试板

- **MP 阶段搭载共享 [`Para-Core-P1`](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) 的正交双板拓扑**：
  - Nano-ITX 四路 M.2 计算载板：[`pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro`](pcb/compute-deck/Para_Cube_Compute_Deck_4L.kicad_pro)
  - 正交背板架构基准：[`pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro`](pcb/unified-backplane/Para_Cube_Unified_Backplane_4L.kicad_pro) · 模块化外壳基准：[`cad/Para_Cube_Modular.scad`](cad/Para_Cube_Modular.scad)
- **EVT-0 子电路台架验证板**：
  - 单仓低阻 eFuse 保护与 1 kΩ 关断泄放板（0-DRC）：[`pcb/sata-bay/Cube-SATA-bay.kicad_pro`](pcb/sata-bay/Cube-SATA-bay.kicad_pro)（[`cube-bay-power.md`](../docs/engineering/cube-bay-power.md)）
  - 双盘 5 V 独立限流供电台架板：[`pcb/sata-power/Cube-SATA-5V.kicad_pro`](pcb/sata-power/Cube-SATA-5V.kicad_pro)（[`cube-sata-power.md`](../docs/engineering/cube-sata-power.md)）
  - 20 V 转 5.08 V 双盘起转共轨原理图：[`pcb/5v-buck/Cube-5V-buck.kicad_pro`](pcb/5v-buck/Cube-5V-buck.kicad_pro)（[`cube-spinup.md`](../docs/engineering/cube-spinup.md)）
  - 22 针 SATA 背板母座机械配合检具：[`pcb/sata-fit/Cube-SATA-fit.kicad_pro`](pcb/sata-fit/Cube-SATA-fit.kicad_pro)（[`cube-sata.md`](../docs/engineering/cube-sata.md)）

- **设备树、双盘 1400ms 错峰上电与 `16MB ParaBoot` 固件**：[`firmware/para-cube-cd8180.dts`](firmware/para-cube-cd8180.dts) · [已编译 `.dtb`](firmware/para-cube-cd8180.dtb) · [C11/Rust 混合固件库 `../firmware/`](../firmware/README.md)
