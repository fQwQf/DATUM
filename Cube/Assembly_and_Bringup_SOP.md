# Para Cube EVT-1（低批量可运行实机版）— 厂商下单、线束接线与首次上电 SOP

## 一、零件组成（收到即可组装开机）
1. **外购现货核心件（100% 现货可买，零 NDA 固件卡点）**：
   - `Radxa Orion O6N`（`120 × 120 mm` Nano-ITX，`CD8180` 32GB LPDDR5 版，含原装 `8420B` 散热器）× 1
   - `M.2 2280 PCIe Gen4 NVMe SSD` × 1（装于 `O6N` 第一条 M.2 M-Key 槽作系统/高速缓存盘）
   - **成品预刷固件 `M.2 2280 转 6 口 SATA3 (ASM1166)` 扩展卡** × 1（装于 `O6N` 第二条 M.2 M-Key 槽，免除空白芯片无原厂 AHCI ROM 风险）+ **10 cm 超短弯头 7P SATA3 数据线 × 2**
   - `2.5" SATA HDD / SSD` × 2（支持 7 mm、9.5 mm 及 15 mm 厚希捷 5TB 企业级机械盘）
   - `利民 TL-C12015`（`120 × 120 × 15 mm` 4-Pin PWM 静音风扇）× 1
   - （可选带外管理）`Sipeed NanoKVM (SG2002)` 成品模块 × 1
2. **嘉立创 PCBA 一站式贴片件**：
   - `Para_Cube_Power_SATA_Backplane_4L`（`112.0 × 58.0 × 1.60 mm`，4 层沉金，零树脂塞孔 VIPPO，板载 `CH224K` 100W PD + 双路 `TPS56837RPAR` 12.06V/5.081V + 双路 `TPS25940LRVCR` 20ms/42ms 错峰限流 eFuse + 双 22P SATA 背板母座）
3. **机壳与免工具硬盘托盘（CNC 6061-T6 / 6063-T5 + 嘉立创三维猴 HP MJF PA12 尼龙打印）**：
   - `Para_Cube_O6N_Chimney_Barrel_128x128_H65_6063T5.stl`（内部 5 颗 M3 铜柱严格对齐瑞莎官方 `radxa_orion_o6n_2d_dxf_v1.11` 非对称孔位：`[3.543, 18.071]`, `[116.500, 3.496]`, `[3.543, 116.410]`, `[61.561, 116.410]`, `[116.520, 116.415]`！）
   - 磁吸顶盖 STL + 底部 12015 进风底座 STL + 1:1 `Para_Cube_O6N_Plates_1to1.dxf` + 2 只 `Para_Cube_O6N_2p5_15mm_SATA_Drawer_HP_MJF_PA12.stl`

## 二、内部接线清单（零 SATA 供电飞线）
1. **12 V 主板供电线（`背板 J_O6N_12V` → `Orion O6N DC5525 或 J7 12V 口`）**：`JST-VH 3.96mm 4P`（`Pin 1,2 = +12.06 V`，`Pin 3,4 = GND`，AWG18 双并线）转短弯头 `DC 5.5×2.5 mm` 插头（或直插 `O6N` 板载 `J7` `Pin 1=+12V, Pin 2/3=GND`，注意 `J7 Pin 4` 为 5V 输出，严禁接 12V！）。
2. **双 SATA3 数据短跳线**：从 `O6N` 上 `M.2 ASM1166` 卡引出 2 根 10 cm 7P SATA3 线直插背板上沿 `J_SH1` 与 `J_SH2`。
3. **风扇与 NanoKVM 线**：底部 `12015` 风扇 4P 线直插 `O6N` 板载 `CON21 (FAN)`；若选装 `NanoKVM`，由背板 `J_BMC_5V`（`Pin 1,2 = +5.08 V 常电`，`Pin 3,4 = GND`）供电，确保主机关机时 IP-KVM 依然在线。

## 三、首次上电验收三步法
1. **背板空载验电**：尚未连接 `Orion O6N` 与硬盘前，将 100 W USB-C PD 氮化镓充电器插入背板 `J_PD`，确认 `D_PDOK` 绿灯常亮；万用表实测 `J_O6N_12V` 应为 **`12.00 V – 12.15 V`**，`J_BMC_5V` 及两路 SATA 母座 `P7–P9` 应为 **`5.04 V – 5.12 V`**，`P1–P3`（PWDIS）为悬空高阻。
2. **装机与 BIOS 设置**：断电锁紧 `Orion O6N` 五颗 M3 螺钉，接好 12V 主线与 2 根 SATA3 短线，推入两只 2.5" SATA 抽屉；开机按 `ESC/F2` 进入 EDK2 UEFI（若运行 Debian 13 主线内核，在 BIOS 中开启 `Enable ACPI SCMI`）。
3. **双盘错峰起转与存储验证**：进入 Linux 执行 `lsblk` 与 `lspci`，确认 `NVMe SSD` 与 `ASM1166` 下挂的两块 SATA 盘全部识别，观察双机械盘在 `20 ms / 42 ms` 硬件错峰缓启下 `12V / 5V` 零复位。
