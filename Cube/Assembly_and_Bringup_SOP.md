# Para Cube（紧凑纯净版 `128 × 128 × 70 mm`）— 厂商下单、线束接线与首次上电 SOP

## 一、零件组成（砍掉内置 NanoKVM 冗余件，单机立省 ~¥210，收到即可组装开机）

1. **外购现货核心件（100% 现货可买，零 NDA 固件卡点）**：
   - `Radxa Orion O6N`（`120 × 120 mm` Nano-ITX，`CD8180` 32GB LPDDR5 版，含原装散热器）× 1
   - `M.2 2280 PCIe Gen4 NVMe SSD` × 1（装于 `O6N` 第一条 M.2 M-Key 槽作系统/高速缓存盘）
   - **成品预刷固件 `M.2 2280 转 SATA3 (ASM1166)` 扩展卡** × 1（装于 `O6N` 第二条 M.2 M-Key 槽）+ **10 cm 超短弯头 7P SATA3 数据线 × 2**
   - `2.5" SATA SSD / HDD` × 2（支持标准 `7 mm` 与 `9.5 mm` 2.5" 盘）
   - `利民 TL-C12015`（`120 × 120 × 15 mm` 4-Pin PWM 静音风扇）× 1
2. **嘉立创 PCBA 一站式贴片件（直接上传 `Cube/pcb/power-sata-backplane/` 下三件套）**：
   - `Para_Cube_Power_SATA_Backplane_4L`（**`104.0 × 50.0 × 1.60 mm`**，较旧版 `112×58 mm` 缩减 20% 面积，4 层沉金零 VIPPO；已移除冗余 `J_BMC_5V` 座，完整集成 `CH224K` 100W PD + 双路 `TPS56837RPAR` `12.06V / 5.081V` + 双路 `TPS25940LRVCR` `20ms / 42ms` 错峰限流 eFuse + 双 22P SATA 背板母座）
3. **紧凑机壳与磁吸快拆结构件（`128.0 × 128.0 × 70.0 mm`）**：
   - [`cad/stl/Para_Cube_O6N_Chimney_Barrel_6063T5.stl`](cad/stl/Para_Cube_O6N_Chimney_Barrel_6063T5.stl)（内部 5 颗 M3 支座在 `O6N_Y_OFF = +1.80 mm` 下严格对齐瑞莎官方 `radxa_orion_o6n_2d_dxf_v1.11` 非对称孔位，后侧预留 `±0.15 mm` 阶梯轮廓口，前壁内侧带 `J2` 盲槽）
   - [`cad/stl/Para_Cube_Magnetic_Top_Lid_CNC_6061T6.stl`](cad/stl/Para_Cube_Magnetic_Top_Lid_CNC_6061T6.stl)（齐平内嵌式磁吸无孔防尘顶盖，背面带隐藏指尖快拆斜口，一秒开盖维保 M.2）
   - [`cad/stl/Para_Cube_O6N_Magnetic_Front_Fascia_CNC_6061T6.stl`](cad/stl/Para_Cube_O6N_Magnetic_Front_Fascia_CNC_6061T6.stl)（齐平磁吸前盘仓盖板）
   - [`cad/stl/Para_Cube_Bottom_12015_Fan_Plinth_CNC_6061T6.stl`](cad/stl/Para_Cube_Bottom_12015_Fan_Plinth_CNC_6061T6.stl)（齐平内嵌底部风扇座 + 5.0 mm 内缩暗影抬高进风脚柱，配套 [`1:1 CNC DXF`](cad/Para_Cube_O6N_Plates_1to1.dxf)）
   - [`cad/stl/Para_Cube_2p5_SATA_Drawer_HP_MJF_PA12.stl`](cad/stl/Para_Cube_2p5_SATA_Drawer_HP_MJF_PA12.stl) × 2（HP MJF PA12 尼龙免工具硬盘托盘）

## 二、极简内部接线清单（零 KVM 环回线、零 SATA 供电飞线）

1. **12 V 主板供电线（`背板 J_O6N_12V` → `Orion O6N` 板载 `J7` 12V 供电座）**：`JST-VH 3.96mm 4P`（`Pin 1,2 = +12.06 V`，`Pin 3,4 = GND`，AWG18 双并线）直连 `O6N` 内部 `J7`（`Pin 1 = +12V, Pin 2/3 = GND`，注意 `J7 Pin 4` 为 5V 输出悬空不接，背面原厂 `DC 5525` 圆口隐藏在机壳盲孔内无需插线）。
2. **双 SATA3 数据短跳线**：从 `O6N` 上 `M.2 ASM1166` 卡引出 2 根 10 cm 7P SATA3 短线直插背板 `J_SH1` 与 `J_SH2`。
3. **底部静音风扇线**：底部 `12015` 风扇 4P PWM 线经右侧畅通冷风通道直插 `O6N` 板载 `CON21 (FAN)`。

## 三、首次上电与日常运维流程

1. **背板空载验电**：尚未连接 `Orion O6N` 与硬盘前，将 `100W USB-C PD` 充电器插入后置下排唯一电源口 `J_PD`，确认 `D_PDOK` 绿灯常亮；万用表实测 `J_O6N_12V` 应为 **`12.00 V – 12.15 V`**，两路 SATA 母座 `P7–P9` 应为 **`5.04 V – 5.12 V`**。
2. **装机与首次装系统**：断电锁紧 `Orion O6N` 五颗 M3 螺钉，接好 12V 线与 2 根 SATA3 短线，从正面推入两只 2.5" SATA 托盘并吸附齐平磁吸前门，扣合顶部无孔悬浮顶盖；首次装系统直接接背面原生 `HDMI / DP` 与 `USB` 键盘按 `ESC/F2` 进入标准 EDK2 UEFI 安装 Debian / Ubuntu / ProBSD，装完即可拔掉显示器只留一根 `100W USB-C` 电源线与网线长期无头静音运行（后期如需离线救砖，临时插上随身 [`Para Hub KVM`](../Hub/README.md) 即可）。
3. **双盘错峰缓启验证**：进入 Linux 执行 `lsblk` 与 `lspci`，确认 NVMe 与双 SATA 盘全部在线，双盘在 `20 ms / 42 ms` 硬件错峰缓启下 `12V / 5V` 零跌落。
