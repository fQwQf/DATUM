# Box 的 RK3572 核心板首启电路

Box 的短盘样机有了独立的 [KiCad 主板工程](../../Box/pcb/q38/Box-Q38-carrier.kicad_pro)。原理图定义了 ICORE-3572Q38 的 5 V 供电、开机键、复位观察点及 3.3 V 调试串口。PCB 已画入开机键、电阻、十个首启探点和服务用铜线；后排供电新增板座 J1、R3/R4 及独立测点 TP11。**核心板的两个 100 针配对座尚无核准封装，当前不能投板装机。** 现有六层、1.20 mm 载板与上一轮短盘 CAD 使用相同板边和四个固定孔。HDMI、M.2 等接口的端子、槽孔及相应布线还需随实际封装移入此电气工程。[原理图](../../Box/pcb/q38/Box-Q38-carrier.kicad_sch) · [PCB](../../Box/pcb/q38/Box-Q38-carrier.kicad_pcb) · [整机内构](box-rear-io.md)

![原生 PCB 的板边和服务区。线条表示铜线中心，方形阴影为核心板预留区](box-q38-boot.png)

后排 USB-C 原始输入仅接到 TP11；两根 CC 分别接 5.1 kΩ 下拉。原始输入至 SOM_5V 的稳压、限流和电池切换仍待集成。[六芯针序、后板与首件测试](box-rear-power.md)

## 原配参考板选择

优先用 **AIO-3572Q38 4 GB / 64 GB** 核对机内模块。厂方确认该板采用可拆 ICORE-3572Q38，并引出双千兆、2280 NVMe、USB 3.0 OTG 和三针调试口，可检查插座方向、实际开机时序，以及同一核心板在两个载板上的日志差异。与此前 R3572A 成品板相比，采用同一核心板的 4 GB 配置多约 ¥267。原配板的 Wi-Fi 使用 AP6256，Box 的第二路 PCIe 无线卡仍须在机内载板验证。[原配板组成与接口](https://community.t-firefly.com/en/docs/products/motherboard/AIO-3572Q38/product-introduction/started)

| 配置 | 原商城价 | 项目人民币折算 |
|---|---:|---:|
| AIO-3572Q38，4 GB / 64 GB，核心板及原配底板 | US$259 | ¥1,728.40 |
| ICORE-3572Q38，4 GB / 64 GB，单买模块 | US$179 | ¥1,194.53 |

两者是采购选项，台架套装已含一片模块。本次查得均可选购，采用项目汇率 1 元兑 US$0.14985，大陆含税交付、随附件及交期须按订单核价。本轮没有下单。**厂方的 12 V / 3 A 适配器接 AIO 原配底板；裸模块入口规格为 5.00 V ±5%。** [指定套装](https://www.t-firefly.com/products/icore-3572q38?variant=61723041595532) · [指定单模块](https://www.t-firefly.com/products/icore-3572q38?variant=63496520007820) · [原配底板首启](https://community.t-firefly.com/en/docs/products/motherboard/AIO-3572Q38/getting-started/quick-start)

## 载板怎样接

下表 J1、J2 均指模块规格书的针表。厂图把第二个连接器标为 J3，原配底板的三针调试口也叫 J3，三者需按实物丝印分别确认。KiCad 中 U1 的 200 个逻辑端子保留两个针表的编号，目前有 36 个端子分配了网络。

| 用途 | 模块针表 | 本板处理 |
|---|---|---|
| 5 V 输入 | J2.1 至 J2.9 共九针 | 共用 SOM_5V。TP1 / TP2 为电源及回路入口，TP9 / TP10 在预留模块边缘量电压。料号页标最大 0.7 A，针表的输入要求列到 1.5 A。以 1.5 A 给模块输入路径留预算，整机的 SSD、无线和外设负载另计。 |
| 回流 | J1 的 2、27、54、55、76、77、99 及 J2 的十五个 GND 针 | 仅纳入针表中明确的地。J1.41 和 .44 的时钟／地描述冲突，保持未接。 |
| 开机 | J2.19 PWRON_L | 内部 SW1 瞬时接地，TP8 观察键线。J2.23 VDC_EXT 单独到 TP6，J2.29 RESET_L 单独到 TP7。自动启动、上拉及复位时序待原配板对照。 |
| 串口接收 | J1.3，SoC 标为 UART0_RX_M0 | TP3 经 R1 到模块。首件 R1 空焊，隔开外部适配器的发送线。 |
| 串口发送 | J1.5，SoC 标为 UART0_TX_M0，参考功能栏又写 RX | TP4 经 R2 100 Ω 到模块。首验只接适配器 RX 和 TP5 地，记录开机波形和日志，确认发送针后再接适配器 TX。 |

厂方原配板调试说明确认 UART0 M0、3.3 V TTL、1,500,000 波特、8N1、无流控，三针顺序为模块 RX、TX、地。适配器的电源线悬空。中英文 V0.1 规格书包含相同的 TX 和连接器编号歧义，因此目前保留 U1 的逻辑连接，等待同版载板核针。[中文模块针表](https://download.t-firefly.com/Spec/CoreBorads/ICORE-3572Q38_Specification_CN.pdf) · [英文针表](https://download.t-firefly.com/Spec/CoreBorads/ICORE-3572Q38_Specification_EN.pdf) · [原配板串口接法](https://community.t-firefly.com/en/docs/products/motherboard/AIO-3572Q38/hardware-usage/usb-to-ttl)

## 铜线、成本与首件检查

TP1 至 TP9 的正线宽 1.40 mm、长 9.49 mm，TP2 至 TP10 的专用回线宽 0.90 mm、长 15.48 mm。按外层成品铜 35 µm、20 °C 铜电阻率 1.724 × 10⁻⁸ Ω·m 估算，这段回路约 11.8 mΩ，1.5 A 约降 17.7 mV。实际铜厚、探针或焊线、配对连接器和到模块的最后一段都要计入实测。系统电源或 UPS 供电时应断开外部台架电源，TP1 直接接在同一条电源网上。

SW1 选 C&K PTS810SJM250SMTR LFS，机内顶按、高 2.5 mm、操作力 1.6 N，供开盖首件与维修使用。R1/R2 共用 Yageo RC0603FR-07100RL，首件仅贴 R2。服务电路实装增量 **约 ¥5.70/台**。五台购买五个开关和十只电阻，按当次阶梯价合计 **¥24.71**，其中五只电阻可留作串口解锁或备件。未计主板、模块、板对板连接器、其他电路、贴装与税运差额。[开关厂图](https://www.ckswitches.com/media/1476/pts810.pdf) · [开关单件价](https://www.mouser.cn/c/?q=PTS810SJM250SMTRLFS) · [电阻阶梯价](https://www.mouser.cn/c/?q=RC0603FR-07100RL)

复核程序从原生网表逐针检查十二个网络，并把 PCB 板框、服务件和探针与核心板、60 mm SSD 拔出包络、无线卡、后排接口和七位前端等 CAD 实体比较。当前 PCB 几何 DRC 为零，已放置器件的铜线无未接项；原理图与 PCB 比较明确报出缺少 U1 封装。完整网表仍有 **164 个模块针未接**，ERC 仍报告未接针，尚无整机上电或带载证据。

拿到同版模块和原配载板后，先在原配板记录 PCB 版号、开机日志、供电和按键时序。断电核对插座料号、针 1、镜像关系、叠高、电源与回流针，再决定机内板的封装。待机内载板及电源树完整，先用假负载从 TP9/TP10 验电压和压降，再装模块复核冷启动。首次 Linux 记录须注明是原配板或自研板。电池切换、多外设并发和关盖热稳态列入后续整机验收。[启动记录工具](../../tools/verification/capture_first_boot.py)

在仓库根目录使用含 KiCad 9、pcbnew、OpenSCAD、NumPy 和 manifold3d 的环境运行，生成图另需 Matplotlib。

~~~sh
python tools/verification/check_box_q38_boot.py build/evt/box-q38 --drawing docs/engineering/box-q38-boot.png
~~~
