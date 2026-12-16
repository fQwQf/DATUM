# Para 家族跨机型共享硬件与参数化结构库（`shared/`）

本目录集中管理五款主机（**Para Card**、**Para Box**、**Para Cube**、**Para Book Lite**、**Para Book**）共用的自研硬件板卡与 OpenSCAD 机械基准库：

## 1. 跨机型共享计算核心与服务小板（`shared/pcb/`）
- **[`pcb/para-core-rk3572/`](pcb/para-core-rk3572/Para_Core_RK3572_6L.kicad_pro) — `Para-Core-RK3572` 自研 6 层计算主板（`82.00 × 50.60 × 1.00 mm`，`75` 器件，`2,264` 段走线，`0 ERC / 0 DRC`）**：
  - **一板双机 100% 共享（方案 A 全 USB-C 零破板升级）**：板载 `Rockchip RK3572 + RK806-1 + 8GB LPDDR4X-4266 + 64GB eMMC 5.1 + 16MB QSPI NOR + 0.22F RTC 超级电容 + AIC8800D80 Wi-Fi 6 / BT 5.4 模组（含前端镀金微缝馈电弹片 J_ANT_SPG 与 IPEX MHF4 双天线端口）`；尾端 `+Z` 布置三口 USB-C（`C1` `16P` `5V–20V` `28V TPS54302` 供电 / `USB2_OTG0` / `SBU UART2` + `C2` `24P USB4110` + `VL160` 独立 `5Gbps USB3_DRD0` + `C3` `24P USB4110` + `HD3SS460/VL171` **`eDP 1.3 → DP Alt-Mode 4K@60Hz` + 独立 `5Gbps USB3_DRD1` + `FUSB302B` 20V PD DRP** + `LM66200` `0 ms` 双理想二极管合路），侧边 `-X` 仅保留平齐居中 `SW_PWRON`、`SW_MASKROM` 与自弹 `MicroSD`。
  - **单独装壳即 [`Para Card`](../Card/README.md)**（背面两排 `1.27 mm` 扩展座 `J_EXP_HS / J_EXP_IO` 默认 `DNP` 免贴，装入 `85.60 × 53.98 × 6.80 mm` 零缺口信用卡铝袖套）；**扣装至 4 层载板即自研版 [`Para Box`](../Box/README.md)**（将 `U_DPMUX / U_U3MUX` 设为 `DNP` 免贴并贴装背面扩展座直插 [`Para_Box_Carrier_4L`](../Box/pcb/carrier-mainboard/Para_Box_Carrier_4L.kicad_pro)，`Para Box` 零成本增加，将 BGA 钢网与工程 NRE 回本线从 `112` 台直接折半至 **`58` 台**）。
- **[`pcb/para-core-p1/`](pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro) — `Para-Core-P1` 计算核心卡（`70 × 52 × 1.2 mm`）**：**Para Cube** 与 **Para Book** 100% 通用的 `CD8180 + LPDDR5-6000 + 8 相 VRM + UEFI NOR` 10 层 1 阶 HDI 核心卡架构工程（量产投片前需导入此芯原厂 NDA 完整球位图完成高速 SI 等长扇出）。
- **[`pcb/quickswap-usbc/`](pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro) — `Para-USBC-Service` 快拆接口板（`28 × 16 × 1.2 mm`）**：**Para Book Lite** 与 **Para Book** 左右两侧共 4 处通用的 2 层快拆 USB4 / 100 W PD 接口小板。

## 2. 跨机型共享三维 CAD 参数库（`shared/cad/`）
- [`cad/Para_common.scad`](cad/Para_common.scad)：`#23262A` 外观圆角、微楔形底壳切角与 `Mark #1` 黄金比例双线基准槽公共模块。
- [`cad/cover-fasteners.scad`](cad/cover-fasteners.scad) & [`cad/laptop-mounts.scad`](cad/laptop-mounts.scad)：6 颗防丢 `Torx T5` 底盖紧固与 `M2` 支座剖面库。
- [`cad/board-mounts.scad`](cad/board-mounts.scad) & [`cad/board-fit-stand.scad`](cad/board-fit-stand.scad)：主机主板安装孔坐标与无电试装四脚工装。
- [`cad/laptop-panel-fit.scad`](cad/laptop-panel-fit.scad) & [`cad/future-battery.scad`](cad/future-battery.scad)：笔记本屏仓公差与未来定制矩形电池包预留空间库。
