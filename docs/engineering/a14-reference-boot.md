# Para Book Lite (A14) 的 AIO-3588L 原配板固件与带载验收

用于验证 A14 的 Core-3588L 备选平台。已从 Firefly 的 Core-3588L 下载目录取得完整 Debian 镜像，解包读取启动分区、系统分区和设备树，并核对包尾校验。此版本供 **AIO-3588L 原配板**建立实测基准。A14 自研计算载板的 LGA 配对、机内供电、外设和相应设备树仍待完成，尚无原配板或 A14 实机带载日志。[计算载板与电气边界](a14-core-carrier.md)

## 工厂领取与写入

进入原厂 **Core-3588L → Firmwares → Debian firmware → Debian12**，选择 `AIO-3588L_Debian12-Xfce-r1275_v1.3.0g_260901.7z`。原厂公布的百度网盘提取码是 `1234`。本次取样使用同一下载项的 Google Drive 镜像。压缩包为 955,554,036 字节，统一镜像为 4,470,114,890 字节，解压目录需支持大于 4 GiB 的单文件。工程仓库保存提取依据与校验清单。[Firefly 官方目录](https://community.t-firefly.com/en/doc/download/224) · [大陆下载](https://pan.baidu.com/s/1rY6H2zYGd7_PJ7OgHAi4pg) · [原厂镜像文件](https://drive.google.com/file/d/1zq5pscLuTElzKdQM7Vhsb1QOVaw_hi_S/view) · [三项 SHA-256](../../A14/firmware/aio-3588l-reference.sha256)

将校验清单与原始 7z 放在同一目录，在 x86-64 Linux 写入主机执行。清单的前一项验证原压缩包，全部三项分别验证压缩包、统一镜像和随附 Linux 工具包。这些 SHA-256 是本项目对从原厂目录取得的文件计算的指纹。统一镜像另附 RKFW 包尾 MD5，已与前面全部字节的计算结果比对相符。

~~~sh
bundle=AIO-3588L_Debian12-Xfce-r1275_v1.3.0g_260901
head -n 1 aio-3588l-reference.sha256 | sha256sum -c - &&
7z x "$bundle.7z" &&
sha256sum -c aio-3588l-reference.sha256
~~~

三项通过后，从 `tools/linux/upgrade_tool_v2.44_for_linux.zip` 解压出 `upgrade_tool`。原配 AIO 底板使用配套 12 V 电源。用可传数据的 USB 线连接其 OTG 口和写入主机，按板上 RECOVERY 丝印进入 Loader 模式，用 `sudo ./upgrade_tool ld` 核对目标设备。只有确认可以清空目标原配板的 eMMC 后，才在主机执行 `sudo ./upgrade_tool uf /实际路径/完整镜像.img`。统一镜像会改写分区及其数据。本次仅作离线检查，未连接设备写入。裸 Core-3588L 的主输入是 **4 V ±5%**。[原厂 Loader 和整包写入说明](https://community.t-firefly.com/en/docs/products/system-on-modules/Core-3588L/getting-started/firmware-upgrade/upgrade-firmware) · [载板供电与调试测点](a14-core-carrier.md)

自研载板的专用维修接口已完成原理图、局部布线及独立工装。Core-3588L 针表给出 CD17／CD18 为 TYPEC0 USB2 OTG 的 D+／D−，CC18 为 3.3 V 域的 VBUS 检测输入，CD11 为 1.8 V 域的 Recovery ADC。同版模块的 LGA 扇出、实物枚举、按键门限及写入读回仍待验证。[工装及验收步骤](a14-usb-loader.md) 当前载板上的 3.3 V 串口只用于观察和交互，不能执行上述 USB Loader 写入。[原厂电气针表](https://download.t-firefly.com/Spec/CoreBorads/Core-3588L_Core-3588JL_Core-3588ML_Specification_EN.pdf)

## 实际镜像的识别依据

| 检查项 | 从本次下载的镜像读取的值 |
|---|---|
| 引导配置 | ext4 启动分区的 `/extlinux/extlinux.conf` 选择 `/Image-6.1.118`、`/initrd-6.1.118` 和 `/rk-kernel.dtb`。后者是指向 `rk3588-firefly-aio-3588l.dtb` 的符号链接。 |
| 设备树 | `model = Firefly AIO-3588L`，`compatible` 顺序是 `rockchip,aio-3588l`、`rockchip,rk3588`。镜像中 DTB 的 SHA-256 为 `02341582b9b5c7fa2a745e8baf7002a54ee9c6f2a1a7c5f4c12d4ce8fc87abc6`。 |
| 启动日志 | 引导参数选择 `earlycon=uart8250,mmio32,0xfeb50000` 和 `console=ttyFIQ0`。已启用的 FIQ 调试节点选择 UART2、M0 针组、1,500,000 波特，与 A14 载板 TP12 串口输出对应。 |
| eMMC | `mmc0` 指向已启用的 `mmc@fe2e0000`，配置 8 位、不可拔、1.8 V HS400。实际容量、工作速度和冷启动必须在实物读取。 |
| 根文件系统 | 根分区声明为 `PARTLABEL=rootfs`，另有 `userdata` 可写层。读取根文件系统确认 Debian 12.15（bookworm），含 Python 3.11 和 `stress-ng`。 |

## 首次开机与带载

1. USB-TTL 选择 3.3 V、1500000、8N1、无流控，先接参考板 TX 至适配器 RX 并共地，适配器电源线悬空。记录板卡与模块丝印、内存/eMMC 配置、环境温度和供电。先打开串口记录，再从完全断电状态上电，保留 BootROM 后能观察到的最早输出、U-Boot 和 Linux 日志。[原厂串口说明](https://community.t-firefly.com/en/docs/products/system-on-modules/Core-3588L/hardware-usage/usb-to-ttl)
2. 把下面两份 Python 文件放入目标板同一目录，输出写到可持久保存的目录。工具会核对运行时 AIO 设备树标识，并记录实际 RAM、eMMC 容量、PCI 设备与本次 Linux 启动 ID。先记录空闲样本，再并发加载各 CPU 并采集温度和 CPU 策略频率。默认 20 分钟、每 5 秒一次，可在命令行更改。每次使用新目录，便于与串口记录配对。[带载工具](../../tools/verification/capture_a14_reference_load.py) · [首启采集](../../tools/verification/capture_first_boot.py)

~~~sh
python3 capture_a14_reference_load.py run-001 'AIO-3588L / 在此抄录实物 PCB 版号' --seconds 1200 --interval 5
~~~

3. 返回 `first-boot.json`、`samples.csv`、`stress-ng.log`、`result.json` 和同一次冷启动的串口日志。温度读数列为毫摄氏度，CPU 频率列为 kHz。断电或重启可能只留下前几个文件，完整的结果应能核对启动 ID、压力进程退出状态和实测时长。若温度仍在上升，延长下一次运行，并记录环境与实际散热配置。原配板的 CPU 结果供对照；A14 整机验收还要在实际闭壳状态下测底面触温、模块脚电压和屏幕、存储等目标外设的并发负载。
