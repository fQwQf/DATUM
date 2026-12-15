# Para Box（紧凑实机版 `102 × 92 × 23.5 mm`）— 厂商下单、线束接线与首次上电 SOP

## 一、零件组成（精简至单块自研 PCBA，收到即可组装开机）

1. **外购现货核心件（100% 现货可买，零原厂排期卡点）**：
   - `Firefly R3572A` 开源主板 × 1（`95.0 × 67.0 mm`，含 `RK3572` + 4G/8G LPDDR4X + 32G/64G eMMC + 双原生千兆 RJ45 + HDMI 2.1 + 双 USB 3.0 + Wi-Fi 6）
   - `M.2 2280 NVMe SSD` × 1（安装于 `R3572A` 底部 M.2 插槽）
   - `CS-CAS310SL.1`（或同尺寸 `435495` `3.85 V / 15.02 Wh` 带保护板与 `10 kΩ NTC` 软包锂电池，配 `JST-PH 2.0mm 3P` 插头）× 1
2. **嘉立创 PCBA 一站式贴片件（仅需 1 块板！直接上传 `Box/pcb/ups-power/` 下三件套）**：
   - `Para_Box_UPS_Power_4L`（**`90.0 × 27.0 × 1.20 mm`**，较旧版缩减 29% 面积，进入嘉立创 `≤100×100 mm` 4 层特价档；板载 `CH224K` 36W PD 诱骗 + 29 脚 `BQ25798RQMR` 零毫秒硬件 NVDC UPS + `TPS61089` `12.12 V` 同步升压，后沿 `J_USBC` 精准位于 `x = 40.5 mm` 使外露 C 口垂直对齐于 `HDMI 2.1` 正下方）
3. **紧凑机壳结构件（`102.0 × 92.0 × 23.5 mm`，较旧版缩减 31.1% 体积）**：
   - [`cad/stl/Para_Box_Sleeve_6063T5.stl`](cad/stl/Para_Box_Sleeve_6063T5.stl)（`L = 87.6 mm` 曜石黑 6063-T5 一体导轨铝袖套）
   - [`cad/stl/Para_Box_Front_EndCap_CNC_6061T6.stl`](cad/stl/Para_Box_Front_EndCap_CNC_6061T6.stl)（`2.2 mm` 极简无开孔前端盖）
   - [`cad/stl/Para_Box_Rear_EndCap_R3572A_CNC_6061T6.stl`](cad/stl/Para_Box_Rear_EndCap_R3572A_CNC_6061T6.stl)（`2.2 mm` 带 `0.85 mm` 阶梯止口的精确轮廓后端盖，配套 [`1:1 CNC DXF`](cad/Para_Box_R3572A_EndCaps_1to1.dxf)）
4. **（按需选配外设）[`Para Hub Iso`](../Hub/README.md) USB-C 隔离现场总线拓展坞**：
   - 仅在需要连接 `2.5 kV` 隔离 `CAN-FD / RS-485 / UART` 工业设备时选配，平时无需装入主机。

## 二、极简内部线束（砍掉 20P 排线与 3P 串口线，仅剩 2 根短线！）

将隔离凤凰端子外置为 `Para Hub Iso` 后，`Para_Box_UPS_Power_4L` 的 `I2C` 上拉直接切至 `R3572A` 原生 `1.8 V` I/O 电平，内部仅剩两条短距离防呆成品线（置于锂电后方与 UPS 板前方的 `5.3 mm` 专用理线槽内）：
1. **12 V 主供电短线（`UPS 板 J_DC12` → `Firefly R3572A J2 DC_IN`）**：双头同向 `4P 2.00 mm (JST-PH)` 成品线（长 `45 mm`，AWG24）：`Pin 1,2 = +12.12 V`，`Pin 3,4 = GND`。
2. **1.8 V 原生 UPS 状态监控短线（`UPS 板 J_I2C` → `Firefly R3572A J1` 对应 `1.8V / I2C2_SCL / I2C2_SDA / GPIO_INT`）**：`4P 2.00 mm` 杜邦/PH 转接线（长 `50 mm`）：`Pin 1 = 1.8V_IO`，`Pin 2 = I2C2_SCL (J1-13)`，`Pin 3 = I2C2_SDA (J1-10)`，`Pin 4 = INT_N (J1-20)`。

## 三、首次上电安全核验四步法

1. **UPS 单板空载验电**：未接 `R3572A` 与锂电池前，将 `12V/20V USB-C PD` 充电器插入 `UPS 板 J_USBC`，确认 `D_PDOK` 绿灯点亮；万用表实测 `J_DC12` 输出应稳定在 **`12.05 V – 12.20 V`**。
2. **零毫秒断电切换核验**：断电接入 `1S 15.02 Wh` 锂电池（核对 `J_BAT`：`1=BAT+, 2=NTC, 3=GND`），不插外部 USB-C 时确认电池经 `TPS61089` 正常建立 `12.12 V`；反复插拔外部 USB-C PD，`12.12 V` 轨应零跌落连续输出。
3. **滑入紧凑铝壳总装**：在 `R3572A` 背面装好 `M.2 2280 SSD`，将锂电池滑入铝袖套下层前舱，将 `R3572A` 与 `Para_Box_UPS_Power_4L` 分别沿上下导轨推入后舱并插好 2 根短线，用 4 颗黑色沉头 `M2 Torx T6` 螺钉锁紧后端盖。
4. **软件监控启用**：加载 [`firmware/para-box-r3572a.dts`](firmware/para-box-r3572a.dts) 并启动 [`firmware/para-ups-monitor.py`](firmware/para-ups-monitor.py)，执行 `i2cdetect -y 2` 确认 `0x6b`（`BQ25798`）在线；如需工业总线，插入 `Para Hub Iso` 即可自动识别隔离串口与 `SocketCAN`。
