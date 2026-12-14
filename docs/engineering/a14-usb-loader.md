# Para Book Lite (A14) 载板 USB 烧录与恢复

A14 的 RK3588 备选方案使用 Firefly Core-3588L。首件工装已画成独立 KiCad 工程，可导出四层板制造与贴装文件。计算载板已接到逻辑模块针脚；厂商同版 LGA 封装确认后才能完成最后一段铜线。尚无实物枚举、写入、读回或冷启动记录。[载板](../../A14/pcb/core-3588l/A14-Core-3588L.kicad_pro) · [工装工程](../../prototypes/A14/USB-loader/A14-USB-loader-fixture.kicad_pro) · [装配与导出](../../prototypes/A14/USB-loader/README.md)

## 空间与维修决定

把 Micro-B、ESD 和恢复按钮集中在工装上，每台机器仅保留低矮排线座及其接口电路。维修从底部取下计算载板，在台架上接排线。键盘、电池包络和外壳沿用原设计。可拆载板的机内固定及主板间连接尚待定型。

Molex 503480-0640 六针双接点座装在 6 mm 宽的载板左翼底面。原厂图闭合名义高 1.00 mm，本次装配检查按 **1.20 mm** 包络，占用原有 1.60 mm 板间距后剩 **0.40 mm**；按开锁名义高约 1.87 mm，锁扣将进入主板约 **0.27 mm**。因此只能在取下载板后开锁，复装时拔线并关锁。闭合余量仍须用样板复核板翘、焊高和锁扣公差。维修工装使用 50 mm、0.5 mm 间距的 GCT 六芯排线。按 Molex 接口图复核排线端宽 3.50 ±0.05 mm、加强端厚 0.30 ±0.05 mm、露铜长及逐针方向后试插。[连接器原厂尺寸及焊盘图](https://www.molex.com/pdm_docs/sd/5034800640_sd.pdf) · [载板装配模型](../../A14/cad/core-module-fit.scad)

## 接线与检查依据

| 排线针 | 工装端 | 计算载板端 |
|---|---|---|
| 1 | 主机 USB 5 V 驱动 Q1 栅极，Q1 仅将此线拉低 | R3 从模块 3.3 V 上拉，U2 反相输出给 CC18／VBUS_DET；USB 在场对应高电平 |
| 2、5 | USB 地及屏蔽外壳 | 两根地线分列数据对两侧 |
| 3、4 | USB D−、D+，经过 USBLC6-2SC6 | 分别经 R5、R6 的 0 Ω 电阻至 CD18、CD17，保留独占的数据通路 |
| 6 | 常开恢复键接地 | R7 串 22 Ω，CD11 由 R4 从模块 1.8 V 经 10 kΩ 上拉 |

AA3 与 AA5 分别为模块 3.3 V 和 1.8 V 输出。工装六芯与载板电源间没有 5 V 供电线。原配板设备树选择 SARADC 通道 1，Linux 的按下、释放配置分别为 17 mV、1.8 V。忽略模组内其他偏置和漏电，按键闭合时按 1.8 V、10 kΩ 和 22 Ω 计算约 **4 mV**。模块实测电压和引导阶段的按键识别须分别记录。原配板 USB 控制器使用 OTG 角色切换；A14 的 Linux 设备树还需按专用设备口复核角色。BootROM/Loader 枚举另验。[Firefly 核心板针表](https://download.t-firefly.com/Spec/CoreBorads/Core-3588L_Core-3588JL_Core-3588ML_Specification_EN.pdf) · [已核对版本的参考镜像](a14-reference-boot.md) · [反相器](https://www.ti.com/lit/ds/symlink/sn74lvc1g14.pdf) · [ESD 器件](https://www.st.com/resource/en/datasheet/usblc6-2.pdf)

工装从 Micro-B 至排线座，两根数据铜线各 19.586 mm，均在顶层，以 In1.Cu 地为参考。载板从排线座至隔离电阻两根各 5.353 mm，均在底层，以 In2.Cu 地为参考。以上来自原生 PCB，不含接头、FFC、芯片封装或尚缺的 LGA 扇出。直线段线宽 0.20 mm、净距 0.30 mm。两块板已写入供询价的四层叠层。90 Ω 差分目标要由板厂按实际叠层复核，50 mm 普通排线也要在整条链路上实测。

## 大陆渠道的单件材料预算

2026-12-09 读取贸泽中国人民币含税小量价格。工装重复使用，每块工装按一条排线估算。以下未计 PCB、贴装、运费、检测工时和 USB 数据线。

| 部位 | 组成与单件金额 | 小计 |
|---|---|---:|
| 工装板 | Molex Micro-B ¥8.2716、Molex 排线座 ¥6.7009、ST USBLC6-2SC6 ¥5.5370、BSS138-7-F ¥1.9888、100 kΩ ¥0.99214、C&K PTS810 按键 ¥4.7121 | ¥28.20 |
| 工装线 | GCT 05-06-A-0050-A-4-06-4-T-HF，50 mm | ¥10.51 |
| 每台 A14 的新增接口料 | Molex 排线座 ¥6.7009、TI SN74LVC1G14DCKT ¥6.2037、0402 零欧 ×2、0603 的 10 kΩ ×2 和 22 Ω ×1、Samsung CL10B104KB8NNNC ×1 | ¥18.78 |

一套工装含排线约 **¥38.71**。首台连同载板新增器件约 **¥57.49**；五台共用一套工装约 **¥132.59**，以未四舍五入的单价相加。核心板与整机其余物料另计。[排线座](https://www.mouser.cn/c/?q=503480-0640) · [排线](https://www.mouser.cn/c/?q=05-06-A-0050-A-4-06-4-T-HF) · [Micro-B](https://www.mouser.cn/c/?q=105017-0001) · [反相器](https://www.mouser.cn/c/?q=SN74LVC1G14DCKT) · [ESD](https://www.mouser.cn/c/?q=USBLC6-2SC6) · [按键](https://www.mouser.cn/c/?q=PTS810SJM250SMTRLFS)

## 首件验收顺序

1. 先单验工装，检查裸板短路、供电隔离、六芯线序、按键与 USB 在场检测。按工装随包说明操作。[工装检查步骤](../../prototypes/A14/USB-loader/README.md)
2. 单验**未焊 U1 的载板**。断开 4 V、模组及其他电源，确认 TP16、TP17 对地无短路后，用两路限流台源给 TP16 输入 3.30 V、TP17 输入 1.80 V，共地 TP15。观察 TP18 随主机 USB 拔插由低变高，TP19 随按键由高变低，保存实测电压。关掉两路测试电源后确认 USB 未反向维持目标供电。装有 U1 时撤去两路测试注入。
3. 在同版 U1 封装与机内电源合格后，用目标电源按已验证的 PMIC 上电顺序上电。在台架接排线，按恢复键启动，按原厂流程检查 `upgrade_tool ld` 识别的端口及模式。已有引导器的 Loader、空 eMMC 的 Maskrom 以及损坏引导器的强制恢复分别记录。空片需要匹配模块与内存配置的下载引导器，恢复键本身不能保证强制进入 Maskrom。[原厂写入说明](https://community.t-firefly.com/en/docs/products/system-on-modules/Core-3588L/getting-started/firmware-upgrade/upgrade-firmware)
4. 在获准擦写的测试机上记录镜像哈希、写入及分区读回结果、USB 实际协商速率和冷启动串口日志。最后拆除工装、装回底盖，以电池及适配器分别验证启动与持续负载，记录供电、核心频率、表面温度和复位情况。[启动与带载验收](a14-reference-boot.md)
