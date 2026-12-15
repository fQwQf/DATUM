# Para Card（6.80mm 五口全能版）总装、ParaBoot 引导装机与 SBU 联调 SOP

## 一、零卡死轴向推入总装工序（单把 `Torx T5` 螺丝刀，全程零胶水，耗时约 2.5 分钟）

1. **前端微缝天线领圈预装**：将哑光黑 `PA66+30%GF` 绝缘限位环扣入 `#23262A` 同槽阳极 `6061-T6` 前端铝盖背面止口，从袖套 `-Z` 端推入定位，复核外表面 **`0.50 ± 0.05 mm` 谐振微暗缝** 均匀无金属桥接。
2. **导热垫贴附与 PCBA 轴向滑入**：在 `Para_Core_RK3572_6L` 正面 `RK3572` 与 `LPDDR4X` 顶面贴附 `1.1 mm` 厚 `6 W/m·K` 柔性导热硅胶垫。由于表贴 `Mini-HDMI`、`MicroSD` 与 `SW_MASKROM` 均与 PCB 左边缘（`X = -25.30 mm`）平齐零探出，且 `-X` 侧采用尾部 `6.20 mm` 盲孔螺纹柱，整块 PCBA 可从 `+Z` 尾端沿导轨顺滑推入到底，前端镀金射频弹片 `J_ANT_SPG` 自动压紧前铝盖内壁退氧触点（压缩行程 `0.45 mm`），侧面三口自然对齐 `-X` `0.55 mm` 跑道形内沉直壁侧舱。
3. **尾端三 C 口盖锁紧**：盖上 `+Z` 后端盖（确认 `C1 / C2 / C3` 三口与 `C3` 激光银环同心），拧入两颗黑色沉头 `M1.6 × 5 mm Torx T5` 螺钉（扭矩 `0.12 N·m`）。

## 二、首电、`ParaBoot` 免坞装机与 `C1/C2 SBU` 正反盲插验证

1. **`ParaBoot` 16MB SPI NOR（`W25Q128JVSIQ C97521` / `GD25Q128ESIGR`） 首次上电自检**：不插 TF 卡与 U 盘，给 `C1` 接入 `5V/3A` 电源，`Mini-HDMI` 接显示器，2.8 秒内应显示 `ParaBoot UEFI / ParaInstaller` 界面，同时手机可搜到 `Para-Setup-XXXX` Wi-Fi 6 配网装机热点（详见 [`系统引导与安装规范`](../docs/System_Boot_and_OS_Provisioning.md)）。
2. **`MicroSD` 免坞引导刷机测试**：插入写好 Debian / OpenWrt 镜像的 `MicroSD` 卡至左侧跑道沉舱（确认卡尾平齐沉台底面、低于机身外轮廓 `0.55 mm` 不刮手），验证一键将系统写入 `64GB eMMC`。
3. **`C1 / C2 SBU` 正反 `0° / 180°` 盲插与 `24V` 防护验证**：
   - 将 [`Para Console Tail`](../Link/OEM_and_Manufacturing_Spec.md) 正插与反插 `180°` 接入 `C1`，确认 `1,500,000 8N1` 串口终端均能从冷启动第 0 字节完整捕获 `DDR Init -> TF-A -> U-Boot -> Linux` 日志；
   - 将 [`Para CAN-FD Tail`](../Link/OEM_and_Manufacturing_Spec.md) 正反盲插接入 `C2`，执行 `ip link set can0 up type can bitrate 1000000 dbitrate 8000000 fd on` 验证 `8 Mbps` 满速帧收发零丢包。
