# Para Card（6.80mm 全 USB-C 零缺口版）总装、ParaBoot 引导装机与 C3 DP Alt-Mode 联调 SOP

## 一、零卡死轴向推入总装工序（单把 `Torx T5` 螺丝刀，全程零胶水，耗时约 2.5 分钟）

1. **前端微缝天线领圈预装**：将哑光黑 `PA66+30%GF` 绝缘限位环扣入 `#23262A` 同槽阳极 `6061-T6` 前端铝盖背面止口，从袖套 `-Z` 端推入定位，复核外表面 **`0.50 ± 0.05 mm` 谐振微暗缝** 均匀无金属桥接。
2. **导热垫贴附与 PCBA 轴向滑入**：在 `Para_Core_RK3572_6L` 正面 `RK3572` 与 `LPDDR4X` 顶面贴附 `1.1 mm` 厚 `6 W/m·K` 柔性导热硅胶垫。由于侧边已取消高凸 `Mini-HDMI`，仅剩平齐 PCB 左边缘（`X = -25.30 mm`）的超薄 `SW_PWRON`、`SW_MASKROM` 与 `MicroSD`，且 `-X` 尾部盲孔 `M1.6` 螺纹柱加长至 **`13.80 mm`**，整块 PCBA 从 `+Z` 尾端沿导轨顺滑推入到底，前端镀金射频弹片 `J_ANT_SPG` 自动压紧前铝盖内壁退氧触点（压缩行程 `0.45 mm`），侧面三孔严格居中对齐 `-X` **`28.00 × 4.40 mm`（`Y = 0.00 mm`）** 跑道沉舱。
3. **尾端三 C 口盖锁紧**：盖上 `+Z` 后端盖（确认 `C1` `16P` 与 `C2 / C3` `24P` 三口同心、`C3` 激光银环无偏移），拧入两颗黑色沉头 `M1.6 × 5 mm Torx T5` 螺钉（扭矩 `0.14 N·m`）。

## 二、首电、`A20OS ParaInstaller` 免坞装机与 `C3 DP Alt-Mode 4K60` 验证

1. **`16MB QSPI NOR`（`W25Q128JVSIQ C97521` / `GD25Q128ESIGR`）与 `Para Line HDMI` 首电自检**：不插 TF 卡与 U 盘，给 `C1` 接入任意 `5V–20V` PD 电源，在 **`C3` 基准口**插入 **[`Para Line HDMI`](../Link/README.md)** 接 HDMI 显示器（或直连 Type-C 便携屏）。`FUSB302B` 在 `120 ms` 内完成 `SVID 0xFF01` **Pin Assignment `C`（4-Lane `4K@60Hz`）** VDM 切换，2.5 秒内屏幕点亮 `A20OS ParaInstaller` 界面，同时手机可搜到 `Para-Setup-XXXX` Wi-Fi 6 装机热点，`C1` 连电脑自动枚举 `192.168.7.1:8080` 网页装机台（详见 [`系统引导与安装规范`](../docs/System_Boot_and_OS_Provisioning.md)）。
2. **`Para Bit + Para Hub` Pin Assignment `D` 并发测试**：通过 **[`Para Bit`](../Link/README.md)** 将 `C3` 共面直插 **[`Para Hub`](../Hub/README.md)**，验证 `FUSB302B` + `HD3SS460/VL171` 正反 `0° / 180°` 盲插均自动切入 **Pin Assignment `D`（2-Lane `DP` 视频 + `5 Gbps USB3` + `2.5GbE` + `100W PD` 反向受电）**。
3. **`MicroSD` 居中盲插与 `C1 SBU` 串口验证**：插入 `MicroSD` 卡至左侧居中沉舱（确认卡尾低于外轮廓 `0.55 mm` 零刮手）；将 **[`Para Console Tail`](../Link/OEM_and_Manufacturing_Spec.md)**（`Mark #1` 朝上）接入 `C1`，确认 `1,500,000 8N1` 串口完整捕获冷启动第 0 字节日志。
