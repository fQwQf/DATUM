# Para Book（工程目录 `P15/`）

15.3" `16:10` `120 Hz` 高性能标准 UEFI 工程工作站开发本，搭载与桌面 `Para Cube` 100% 通用的 **[`Para-Core-P1`](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)（此芯 `CD8180` 12 核 ARMv9.2 + 30 TOPS NPU + 板载 `32GB/64GB` 四通道 `LPDDR5-6400`）**，整机包络 `348 × 238 × 16.8 mm`，配备 `320 mm` 独立导航列工程背光键盘、双免工具 Gen4 `M.2 2280` NVMe、双静音 FDB 涡轮与 `1.4 mm` `5052-H32` 冲压快拆底盖（准系统 `1k` 量产 BOM **`¥1,936`**，含 `1TB` 盘与 `100W` GaN 全配 **`¥2,496`**）。

![Para Book 与 Para Book Lite 1:1 CAD 光追外观渲染图](../docs/renders/Para_Book_Lite_and_Book_Cycles_Render.png)

![Para Book 与 Para Book Lite 模块化内构与 5 块 0-DRC PCB 光追拆解图](../docs/renders/Para_Laptop_Internals_and_PCBs_Cycles_Render.png)

## 生产级 `0-DRC` 模块化板卡套件与 `+0.35 mm` 防压屏 CAD

1. **全真实封装、真实立创（LCSC）料号 `0-ERC / 0-DRC` 板卡套件**：
   - [`../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro`](../shared/pcb/para-core-p1/Para_Core_P1_CD8180_HDI.kicad_pro)（`70.0 × 52.0 × 1.20 mm` HDI 核心卡，`28` 封装 / `501` 走线 `0-DRC`）：集成 `CD8180`、4 颗 `32-bit LPDDR5-6400`（彻底省去溢价超 `¥1,100` 的 `LPCAMM2`）、`MPS MP2965 + 2× MP86945` 多相 DrMOS 供电、`16 MB` QSPI NOR（`C97521` `ParaBoot` ACPI/UEFI + `ParaInstaller`）、`BAT54C` 双源 RTC 隔离与双 `20P` 高速 `PARA-COM` 扣座，与 `Para Cube` 合并采购使芯片起订量杠杆翻倍。
   - [`pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro`](pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro)（`240.0 × 92.0 × 1.20 mm` **真实 T 型双风机避空异形 `Edge.Cuts`** 6 层标准通孔母板，`56` 封装 `0-DRC`（中轴对称盲槽 `120 Hz 40P eDP` + 直边滤波霍尔））：集成 `100 W` `BQ25798RQMR` (`C2876593`) NVDC 充管、双 `FUSB302BMPX` PD、独立 `12 V` 核心轨与 `3.35 V / 8 A` 双盘专供降压（配双路 `TPS22965DSGR` `C139042` 独立上下电防跌落）、`STM32G431GBU6` (`C529463`) `170 MHz` Cortex-M4F `A20OS` SLIP 集群 EC + 双 `4P` `5V` PWM 风机座、`AH1806-W-7` (`C126663`) 霍尔合盖传感器、`0.22 F` RTC 超级电容、`ES8388` (`C365736`) 音频 + 双 `NS4150B` (`C189961`) 立体声功放、底面单面直达的 `I-PEX 20455-040E-76` `120 Hz` 屏座（配 `SN74LVC1G17` `C7835` HPD 整形与 `TPS61165` 背光升压）及 `320 mm` 键盘 / `136×82 mm` 玻璃触控板 / 物理隐私摄像头排线座。
   - [`../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro`](../shared/pcb/quickswap-usbc/Para_Shared_USBC_Service_2L.kicad_pro)（`50.0 × 17.5 × 1.20 mm` 2 层沉金，`0-DRC`，与 `Para Book Lite` 通用）：提供左右共 4 个全功能 USB4/DP/100W PD 口、右侧 `3.5 mm` TRRS 耳机口 (`PJ-320D`) 与左侧双色充电状态灯。
   - 台架局部验证子板保留对照：[`pcb/ssd-power/P15-2280-power.kicad_pro`](pcb/ssd-power/P15-2280-power.kicad_pro) · [`pcb/display/P15-CD8180-Display.kicad_pro`](pcb/display/P15-CD8180-Display.kicad_pro)（[`屏口开发说明.md`](pcb/display/屏口开发说明.md)）。
2. **精细化机械 CAD 与 `$fn=120` 水密 STL**：
   - [`cad/Para_Book_Modular.scad`](cad/Para_Book_Modular.scad) · [`1:1 顶盖公差 DXF`](cad/Para_P15_348x238_NY1_0p35mm_Relief_1to1.dxf) · [`水密 STL`](cad/stl)：在 `4.80 mm` A 壳内侧增设 `+0.35 mm` 台阶沉槽消除 `BOE NE153QDM-NY1` `15.3"` `120 Hz` 面板厚度零余量风险；配备 `1.4 mm` `5052-H32` 四筋冲压进风底盖（6 颗 `Torx T5` 单面快拆，免拆键盘直拔屏线与双 SSD）、中置 `148.0 mm`（`X = 100..248 mm`）全包络无漏光圆柱转轴筒与双侧独立 **`360°` 封闭铝框 `13` 鳍竖向跑道后排风格栅**（`X = 64.0 / 284.0 mm`，顶梁 `2.35 mm` 完整无穿模，内衬紫铜散热鳍片）、外表面无凸筋 `5052-H32` 纯平阳极底壳 + 双列 `2×11` 精密微跑道涡轮进风阵列、下移至 **`45°` 底斜切面的隐藏式双音腔出音微槽**、**前缘零中央凹槽防侵权设计（`0.45 mm` 顶盖微探唇 + C 壳前上缘全宽 `0.55 mm × 40°` 隐式微导角，100% 规避局部中央指槽外观特征并保持正面笔直腰线）**、**展开后 100% 全宽纯平无缺口屏幕下边框（`40P 120 Hz eDP` 与摄像头同轴线走顶盖内部 `Z = 1.15..3.35 mm` 封闭盲槽）**、右侧 `3.5 mm` 耳机孔及顶盖 `4.5 mm` 行程机械物理隐私摄像头滑盖。
3. **固件、设备树与量产供应链专章**：
   - 设备树与双涡轮 PWM / 合盖睡眠 EC 固件：[`firmware/para-book-cd8180.dts`](firmware/para-book-cd8180.dts) · [已编译 `.dtb`](firmware/para-book-cd8180.dtb) · [`../firmware/para-ec/ec_main.c`](../firmware/para-ec/ec_main.c)。
   - **完整面板/键盘/电池/结构寻源与分阶梯 BOM 核算**：详见 **[`../docs/Laptop_Supply_Chain_and_Sourcing.md`](../docs/Laptop_Supply_Chain_and_Sourcing.md)**。
