# Para Book Lite（工程目录 `A14/`）

14.0" 级 3:2 纯无风扇超薄 Linux 开发本，搭载 **Rockchip RK3588**（`8–18 W` 肤温闭环软限功 + `1.0 mm` 烧结紫铜均热板凸台穿窗直触裸晶），整机包络 `308 × 218 × 11.8→10.4 mm`。采用 **A/C 壳浅腔 `6061-T6` CNC + D 壳 `1.2 mm` `5052-H32` 钣金冲压加强筋底盖**，仅拧开 6 颗防丢 `Torx T5` 螺钉即可单面快拆全套核心模块（准系统 `1k` 量产 BOM **`¥1,452`**，带盘带电源全配 **`¥1,840`**）。

![Para Book Lite 与 Para Book 1:1 CAD 光追外观渲染图](../docs/renders/Para_Book_Lite_and_Book_Cycles_Render.png)

![Para Book Lite 与 Para Book 模块化内构与 5 块 0-DRC PCB 光追拆解图](../docs/renders/Para_Laptop_Internals_and_PCBs_Cycles_Render.png)

## 生产级 `0-DRC` 模块化三板套件与机械 CAD

1. **全真实封装、真实立创（LCSC）料号 `0-ERC / 0-DRC` 板卡套件**：
   - [`pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro`](pcb/core-subcard/Para_A14_Core_Subcard_6L.kicad_pro)（`62.0 × 45.0 × 0.80 mm` 6 层沉金，`24` 封装 / `451` 走线 `0-DRC`）：自带 **`19.05 × 22.85 mm` 中央实铣 `Edge.Cuts` 避空散热窗**、小于 `¥15` 的 `16 MB` QSPI NOR（`W25Q128JVSIQ` `C97521`，内置 `ParaBoot` EDK2 UEFI + `ParaInstaller`）、`0.22 F` RTC 掉电保持超级电容（`C365847`，72 小时续航）与 `TMP1075` 温感。
   - [`pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro`](pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro)（`220.0 × 60.0 × 1.00 mm` 4 层标准通孔 FR-4，`48` 封装 `0-DRC`（中轴对称盲槽 `40P eDP` + 直边滤波霍尔））：完整集成 `TI BQ25798RQMR` (`C2876593`) 升降压充管、双路 `FUSB302BMPX` (`C132297`) PD、`TPS56837` `4.0 V/6 A` 核心供电、双 `28 V` `TPS54302DDCR` (`C311983`) 系统轨、`STM32G431GBU6` (`C529463`) `170 MHz` Cortex-M4F `A20OS` SLIP 集群 EC、掌托前缘 **`AH1806-W-7` (`C126663`) 霍尔合盖睡眠传感器**、**`Everest-semi ES8388` (`C365736`) 24-bit I2S 音频编解码器 + 双 `NS4150B` (`C189961`) 3 W 免滤波立体声功放**、底面直达 `I-PEX 20455-040E` 屏座 + `TPS61165` 背光升压、带 `TPS22965` 软启动的 `M.2 2280` NVMe、`M.2 2230` 无线网卡（标配 `Realtek RTL8852BE` Wi-Fi 6 / 可选 `Qualcomm WCN7850` Wi-Fi 7，原生 `A20OS` + Linux 双栈免驱） 及 `30P` 键盘 / `8P` I2C 玻璃触控板 / `8P` 物理隐私摄像头排线座。
   - [`../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro`](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)（`50.0 × 17.5 × 1.20 mm` 2 层沉金，`17` 封装 / `276` 走线 `0-DRC`，与 `Para Book` 左右共 4 仓通用同一裸板）：集成双 `GCT USB4105` Type-C、**右侧 `PJ-320D` (`C431535`) `3.5 mm` TRRS 耳机麦克风口**、**左侧双色琥珀/翠绿充电指示灯 (`C72038`)** 与 `USBLC6-2SC6` 防护，售后单板更换成本仅 `¥12.80`。
   - 台架期专项验证工程保留对照：[`pcb/core-host/A14-Core-host.kicad_pro`](pcb/core-host/A14-Core-host.kicad_pro) · [`pcb/core-3588l/A14-Core-3588L.kicad_pro`](pcb/core-3588l/A14-Core-3588L.kicad_pro) · [`pcb/DATUM-A14-RK3588.kicad_pro`](pcb/DATUM-A14-RK3588.kicad_pro) · [`prototypes/A14/USB-loader`](../prototypes/A14/USB-loader/README.md)。
2. **精细化结构 CAD 与 `$fn=120` 水密 STL**：
   - [`cad/Para_Book_Lite_Modular.scad`](cad/Para_Book_Lite_Modular.scad) · [`1:1 包络 DXF`](cad/Para_A14_308x218_6Screw_T5_Envelope_1to1.dxf) · [`水密 STL`](cad/stl) · 现货电池试排 [`cad/A14-stock-retail.scad`](cad/A14-stock-retail.scad)：补齐 `1.2 mm` `5052-H32` 四筋冲压底壳、一体式 `M2` 铜柱与钢制阻尼转轴鞍座、中置 `200.0 mm` 全包络嵌入式哑光阳极圆柱阻尼转轴筒（消除屏下天际漏光并实现 `180°` `0.00 mm` 绝对水平共面平铺）、外表面丝滑纯平无凸筋 D 壳（4 道冲压加强筋完全收纳于内腔侧）、左右 `19 × 76 × 4.4 mm` 封闭音腔与下移至 **`45°` 底斜切面的隐藏式微跑道立体声出音槽**（保持垂直侧腰 100% 完整无开孔）、左侧双 C + 充电灯、右侧双 C + `3.5 mm` 音频孔、**前缘零中央凹槽防侵权设计（`0.45 mm` 顶盖微探唇 + C 壳前上缘全宽 `0.55 mm × 38°` 隐式微导角，100% 规避局部中央指槽外观特征并保持正面笔直腰线）**、**展开后 100% 全宽纯平无缺口屏幕下边框（`40P eDP` 与摄像头同轴线走顶盖内部 `Z = 0.95..2.65 mm` 封闭盲槽）**、直边对位 `AH1806` 霍尔槽及顶盖 `1080p` 摄像头 `4.5 mm` 行程机械物理隐私遮片滑槽。
3. **固件、设备树与量产供应链专章**：
   - 设备树与裸机 EC（支持 `43.0 °C` 肤温闭环、`AH1806` 合盖 S3 睡眠与双色充电灯）：[`firmware/para-book-lite-rk3588.dts`](firmware/para-book-lite-rk3588.dts) · [已编译 `.dtb`](firmware/para-book-lite-rk3588.dtb) · [`../firmware/para-ec/ec_main.c`](../firmware/para-ec/ec_main.c)。
   - **完整面板/键盘/电池/结构寻源与分阶梯 BOM 核算**：详见 **[`../docs/Laptop_Supply_Chain_and_Sourcing.md`](../docs/Laptop_Supply_Chain_and_Sourcing.md)**。
