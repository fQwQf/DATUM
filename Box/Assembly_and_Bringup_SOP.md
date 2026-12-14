# Para Box EVT-1（低批量可运行实机版）— 厂商下单、线束接线与首次上电 SOP

## 一、零件组成（收到即可组装开机）
1. **外购现货核心件（无需等待芯片原厂排期）**：
   - `Firefly R3572A` 开源主板 × 1（含 `RK3572` + 4G/8G LPDDR4X + 32G/64G eMMC + 双原生千兆 RJ45 + HDMI 2.1 + 双 USB3.0 + Wi-Fi 6）
   - `M.2 2280 NVMe SSD` × 1（装于 `R3572A` 背面卡座）
   - `CS-CAS310SL.1`（或同尺寸 `435495` 3.85 V / 15.02 Wh 带保护板与 10 kΩ NTC 锂电池，配 `JST-PH 2.0mm 3P` 插头）× 1
   - `Phoenix Contact 1778887`（7 位 2.5 mm 间距绿色现场快接插头，配对板载 `1778816`）× 1
2. **嘉立创 PCBA 一站式贴片件（直接上传对应目录下 `*_JLCPCB_Direct_Upload.zip` + `BOM_JLCPCB_SMT.csv` + `CPL_PickAndPlace_mm.csv`）**：
   - `Para_Box_UPS_Power_4L`（`95.0 × 34.0 × 1.20 mm`，4 层沉金，板载 `CH224K` + 29 脚 `BQ25798RQMR` 0ms UPS + `TPS61089` 12V 同步升压）
   - `Para_Box_IsoField_2L`（`88.0 × 42.0 × 1.20 mm`，2 层沉金，带 `7.00 mm` 无铜隔离沟槽，板载 `TXS0108E` + `MCP2518FD` + `CA-IS3092W` + `ADM3053` + `CA-IS3742HW`）
3. **机壳结构件（外发 CNC 6061-T6 / 6063-T5 或嘉立创三维猴 HP MJF PA12 首样）**：
   - `Para_Box_R3572A_Sleeve_6063T5_L103mm.stl` + 前后端盖 STL 及 1:1 公差 `Para_Box_R3572A_EndCaps_1to1.dxf`

## 二、内部三条标准防呆成品线束定义（零手工飞线）
1. **12 V 主供电线（`UPS 板 J_DC12` → `Firefly R3572A J2 DC_IN`）**：双头同向 `4P 2.00 mm (JST-PH)` 成品线（长 60 mm，AWG24）：`Pin 1,2 = +12.1 V`，`Pin 3,4 = GND`。
2. **20 芯扩展排线（`Firefly R3572A J1` → `隔离板 J_EXT`）**：标准 1:1 `2×10P 2.00 mm` IDC 扁平排线（长 65 mm），直接传输 `5V / 3.3V / SPI2 (CAN-FD) / I2C2 (UPS) / UART2 (RS-485)`。
3. **UPS 状态监控与隔离串口线**：
   - `隔离板 J_TO_UPS` → `UPS 板 J_I2C`：标准 1:1 `4P 2.00 mm (JST-PH)` 线（长 50 mm，`3V3 / SCL / SDA / INT_N`）。
   - `Firefly R3572A J3` → `隔离板 J_UART0`：标准 `3P 2.00 mm` 线（长 65 mm，注意 RX/TX 交叉或按丝印对应 `1=RX, 2=TX, 3=GND`）。

## 三、首次上电安全核验四步法（必做！）
1. **先不插 `R3572A` 主板与锂电池**：将 12V/20V USB-C PD 充电器插入前置 `UPS 板 J_USBC`，确认 `D_PDOK` 绿灯点亮；用万用表测 `J_DC12` 输出应为 **`12.05 V – 12.20 V`**，`J_BAT` 空载或接电池端电压正常。
2. **断电接入 1S 15.02 Wh 锂电池（核对 `J_BAT` 极性：`1=BAT+, 2=NTC, 3=GND`）**：不插外部 USB-C 时，确认 `TPS61089` 由电池 `VSYS` 正常建立 `12.1 V` 输出；插拔外部 USB-C，`12.1 V` 应无跌落连续输出。
3. **断电装入 `Firefly R3572A`（先装背面 M.2 2280 SSD）并插好三条排线**，滑入铝袖套锁紧前后盖 `M2.5 / Torx` 螺钉，接通前置 USB-C 即可自动开机。
4. **启用隔离 CAN-FD / RS-485 与 UPS 驱动**：编译加载 `firmware/para-box-r3572a.dts`，执行 `ip link set can0 up type can bitrate 500000 dbitrate 2000000 fd on` 验证 CAN-FD，`/dev/ttyS2` 验证隔离 RS-485，`i2cdetect -y 2` 确认 `0x6b` (`BQ25798`) 在线。
