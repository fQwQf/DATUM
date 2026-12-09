# A14 可拆计算载板与首启接线

平底 A14 的 Core-3588L 备选路线已有独立 KiCad 工程。现版提供与机身 CAD 对齐的板边、可加工圆角开窗、4 V 台架入口、负载端独立测压点、调试串口铜线和独立 USB 烧录接口。核心板 U1 目前只有启动相关的 20 个逻辑焊端。尚缺同版 506 针 LGA 的封装、所有地与电源的扇出、机内可拆连接与固定、机内电源和外设。本版适合核查与裸板测量，整机尚未放行。[KiCad 工程](../../A14/pcb/core-3588l/A14-Core-3588L.kicad_pro) · [原理图](../../A14/pcb/core-3588l/A14-Core-3588L.kicad_sch) · [PCB](../../A14/pcb/core-3588l/A14-Core-3588L.kicad_pcb) · [机身试排](../../A14/cad/core-module-fit.scad)

![从载板原始铜层导出的俯视图。左侧为供电与测压，右侧为控制、串口和地。左下为 USB 工装接口，中央为铣窗](a14-core-carrier.png)

## 封装版本是当前的投板条件

Firefly 商规 Core-3588L 有两份标为 V1.0 的原厂规格书。按每行第一列的模块端编号去重，2025-01-08 版列出 **506** 个。2025-08-25 版的中、英文针表均有 **585 行、556 个不同编号**，特性页仍写 506 Pin。与一月版相比，多出的 50 个编号恰为 **H15–H64**，都在地线表内。本页列出的主电源与串口信号编号可交叉核对，机械图给出了模块侧焊盘 1.00 × 0.60 mm。公开图未把这 50 个编号定位到可核准的载板铜盘。必须取得拟采购模块的硬件版次、同版载板焊盘库、针一方向、背面器件禁布图和钢网图，再把 U1 纳入生产。原规格第一页日期比同名的 V1.0 更能区分这两份文件。[一月版英文规格](https://download.t-firefly.com/%E4%BA%A7%E5%93%81%E8%A7%84%E6%A0%BC%E6%96%87%E6%A1%A3/%E6%A0%B8%E5%BF%83%E6%9D%BF/Core-3588L_8K%20artificial%20intelligence%20core%20board_Specification.pdf?v=1702604713) · [八月版英文规格，第 5–7、11–44 页](https://download.t-firefly.com/Spec/CoreBorads/Core-3588L_Core-3588JL_Core-3588ML_Specification_EN.pdf) · [八月版中文规格](https://download.t-firefly.com/Spec/CoreBorads/Core-3588L_Core-3588JL_Core-3588ML_Specification_CN.pdf)

## 板面与电池空间

载板为 62 × 45 × 0.80 mm，本次服务电路采用四层板，内层提供 USB 参考地和局部供电。F.Cu 朝键盘；B.Cu 为模块安装面，处理器朝底盖。中央按模块背面 22 × 26 mm 器件包络留窗。若沿用初排的每边 0.20 mm 且用 Ø1.00 mm 刀铣直角，包络角点到 R0.50 圆角仅余 0.076 mm。因此把开窗从 22.40 × 26.40 扩至 **22.60 × 26.60 mm**，直边名义余 0.30 mm，角点最小余 **0.217 mm**。实际禁布、铣边公差、焊接偏位会消耗这笔余量，LGA 的最终布线层数也取决于原厂扇出。

串口两颗电阻位置在右侧安装边的下方，按含焊料的 0.65 mm 高度包络复核。原 1.60 mm 板间距在此处名义还余 **0.95 mm**。载板顶面至键盘托板 0.60 mm，处理器包络至底盖内表面 0.30 mm。电池舱和键盘均沿用现有尺寸。这两个热、机械间隙仍须在样件上量公差和受压状态。测点供载板取出或开放台架时访问。[原始装配与热路径](core-module-fit.md)

## 首件台架接法

| 测点 | 接线和核验 |
|---|---|
| TP1 正、TP2 地 | 4.00 V 限流台源；5 V USB／12 V 适配器不可直连。商规模块规格为 4 V ±5%、最高 3 A。 |
| TP3 正、TP4 地 | 接电子负载。先查空板极性、通断，再分 0.1、1.0、3.0 A 加载，记录台源与入口电压、电流、线尾和铜线温升。 |
| TP5 正、TP6 地 | 万用表或差分探头就近取样；测压支线从 TP3/4 引出。按 35 µm 铜、20 °C、两根各 24 mm × 1.80 mm 估算，输入至负载回路约 13.1 mΩ，3 A 约降 **39 mV**。这一结果未含线缆、夹具与未来 LGA 扇出。装上模块后还须在模块脚验证 3.80–4.20 V。 |
| TP7、TP8 | 分别给 DD3 的 PMIC 偏置与 DD4 的自动开机信号留独立网。DD3 厂表列 4/5 V，原文要求供电优先级不低于 VCC4V0_SYS，允许的时序差须以同版参考设计核准；DD4 为 3–5 V 高有效。先在配套 AIO-3588L 上定位对应的电源节点与测试点，同步量取这两路和主电源波形，再定机内接法。 |
| TP9、TP10 | 分别为 DC29 手动开机低有效与 BD15 的 1.8 V 复位输入。断开自动开机路径测试按键时，用瞬时干接点将 TP9 接地，TP10 仅作高阻观察。 |
| TP11、TP12、TP15 | 模块 AB10 是 3.3 V UART2_TX_M0，TP11 经 R2（100 Ω）至 TP12。首次只接 USB-TTL 的接收端至 TP12，地接 TP15，适配器电源悬空，参数 1500000、8N1、无流控。 |
| TP13、TP14 | 模块 AC8 是 UART2_RX_M0，TP13 经 R1 至适配器发送端 TP14。R1 默认空焊，确认电平、方向和上电顺序后再装。 |

原理图覆盖 DA31、DA32、DA33、DB31、DB32 五个 4 V 端。地先列 A1、AA2、AA7 三个定位用编号；正式板要按核准版表接全回流端。串口电路默认装可与 Box 共用的 R2，Yageo RC0603FR-07100RL，贸泽中国当次单件 ¥0.99。该价仅为串口电阻，核心板、载板、焊接和工装另计。试板几何 DRC、已放器件的未布线数及局部原理图 ERC 均为零；板图与原理图比较仍报告缺少 U1。未制作或通电。[人民币采购依据](https://www.mouser.cn/c/?q=RC0603FR-07100RL)

USB 接口的针序、TP16 至 TP19 测法、人民币器件预算及工装生产包见 [A14 USB 烧录与恢复](a14-usb-loader.md)。

## 首启与测量资料

先以同款核心板的 AIO-3588L 原配板录下从冷启动至 Linux 的串口日志、设备树标识和电源波形。Firefly SDK 列有 `firefly_rk3588_aio-3588l_debian_defconfig`。记录实际 SDK 版本、镜像哈希、模块版号和内存配置，用作自研载板首次启动的对照。已取得 AIO-3588L 的原厂 Debian 12.15 完整镜像，离线核对了独立板型标识、UART2 M0 和 eMMC 配置。自研板适配及实机启动待验。[下载、校验和带载记录](a14-reference-boot.md)随后在自研板核对实际 LGA 供电、PMIC 偏置先后、开机触发与串口输出，验证内存、eMMC 和实际外设。装壳后从冷启动持续带载至温度稳定，记录底面温度、核心温度、频率和复位情况。[原厂编译说明](https://community.t-firefly.com/en/docs/products/system-on-modules/Core-3588L/software-development/linux/linux-compile) · [原厂调试串口](https://community.t-firefly.com/en/docs/products/system-on-modules/Core-3588L/hardware-usage/usb-to-ttl) · [项目首启记录工具](../../tools/verification/capture_first_boot.py)

仓库根目录用 KiCad 9、OpenSCAD 和项目 CAD Python 环境运行。第一条命令导出两页原理图、网表、ERC/DRC 报告，并复核模块、板面、铣窗、元件高度和二十个已连接网络。第二条复核与外壳及邻件的装配。

~~~sh
python tools/verification/check_a14_core_carrier.py build/evt/a14-core-3588l
python tools/fit/check_core_modules.py
~~~
