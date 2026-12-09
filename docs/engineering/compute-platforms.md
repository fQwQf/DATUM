# 四款主板的首件路线

2026-12-09。首件预算优先解决能否启动、能否识别内存和存储。A14 选友善电子完整 RK3588 开发套件作为第一套软件台架；P15 和 Cube 共用一套此芯 P1 台架；Box 已找到采用指定 RK3572 的成品首启板和 38 mm 机内模块。A14 与 Box 的现货模块试排、人民币预算和投板限制见[本次核心板记录](core-module-fit.md)。整机外壳与电池布局沿用当前 CAD。

| 机型 | 首件决定 | 影响整机的实测或待核条件 |
|---|---|---|
| A14 | 在 CM3588 原配底板上先验证 RK3588 Linux 启动、内存和 NVMe。机内短板现并行试排 Core-3588L，保留 RK3588 详细电气工程。 | 原 CM3588 核心板装入原 CPU 位置会侵入键盘托板 3.27 mm。Core-3588L 备选方案已取得同款 AIO 原配板的[可写入镜像与首启验收方法](a14-reference-boot.md)。台架内存容量和板级供电与整机有差异。 |
| P15 | 此芯 P1 启动软件可在 Orion O6N 上与 Cube 合用。机内继续定制板、双 2280 和 LPCAMM2。 | O6N 整板含上下元件厚 28.28 mm，P15 底座外高 12.00 mm。O6N 的板载 LPDDR5 与两条 PCIe Gen4 x4 M 键槽只能验证部分功能。 |
| Cube | 保留现有 142 × 142 mm 主板轮廓和双仓保护板，P1 验证与 P15 共用。 | O6N 为 12 V 输入，Cube 的 20 V PD 输入需经匹配电源转换。O6N 实体端口行需要约 17.85 mm 净高，现有后窗为 15 mm；板上器件还侵入顶扇空间。 |
| Box | 优先用 AIO-3572Q38 原配套装核对机内同款可拆模块。R3572A 可另验双网、NVMe 和 Debian。[首启主板与接法](box-q38-boot.md) | Q38 两组 100 针定义已公开，第二路 PCIe 时钟及 Type-C 的部分引脚描述冲突，后排三口已完成短盘试排，2280 待解决。[后排设计](box-rear-io.md)。[试排及原厂资料](core-module-fit.md) |

## A14 能否直接用现货核心板

按 CM3588 2309 实物版次的厂方套件 STEP，55 × 65 × 1.6 mm 核心板装在四个板对板连接器上。载板上表面至处理器顶面量得 **6.268 mm**；厂方同时公布 6.6 mm 堆叠高度。将 CPU 对齐平底 A14 既有位置（约 X136、Y166），从本仓库 CAD 量得载板顶面 Z2.75，键盘托板下表面 Z5.75，只有 **3.00 mm**。这还是未加导热界面的空间。即使把 0.8 mm 载板贴到 Z0.75 的内底面、完全取消板底间隙，此处也只有 4.20 mm，按现成堆叠仍差 2.07 mm。此次采用原配底板在机外验证，不占用电池舱。[CM3588 规格、配对连接器与接口](https://wiki.friendlyelec.com/wiki/index.php/CM3588) · [厂方 STEP](https://wiki.friendlyelec.com/wiki/images/2/21/CM3588_NAS_SDK_2309_3D_stp.zip)

## Cube 后窗与顶扇的实体检查

读入瑞莎 O6N v1.11 STEP 的 2,474 个实体。裸板为 120 × 120 mm，含突出件的总包络为 **120.00 × 126.89 × 28.28 mm**。对齐后排端口，将 PCB 下大面放在 Cube 现有支座 Z36.70，板宽居中。在 2.2 mm 厚后壁切取端口材料，中心试位比窗口下沿低 0.30 mm，比上沿高 2.55 mm。单靠上下移动仍差 2.85 mm；将板前后各移动 0.8 mm 再检查，三个位置最小缺口仍为 2.84 mm。另有元件进入顶扇内部预留区 2.70 mm。此检查针对现成板的直出接口和当前安装方向。另开外孔、移除接口或开发转接线会改变整机方案。[瑞莎 STEP](https://dl.radxa.com/orion/o6n/docs/hw/radxa_orion_o6n_3d_stp_v1.11.zip) · [原理图](https://dl.radxa.com/orion/o6n/docs/hw/radxa_orion_o6n_schematic_v1.11.pdf) · [厂方接口规格](https://docs.radxa.com/en/orion/o6n)

## 采购口径与启动验收

| 用途 | 单套配置 | 人民币预算 |
|---|---|---:|
| A14 首次启动，优先配置 | CM3588 4 GB / 64 GB eMMC，原配 NAS 底板，带风扇的机箱与电源。厂方页面列为有货，选项合计 US$149 + 35 + 29。 | **¥1,421.42** |
| A14 需要验证 32 GB 工作负载时 | CM3588 Plus 32 GB / 64 GB eMMC，原配底板、机箱与电源。页面的 16 GB 基价 US$358，32 GB 加 87，另加 35 + 29。Plus 为另一版核心板，机内厚度测量使用普通版。 | **¥3,396.73** |
| P15 / Cube 共用 | O6N 32 GB。安联新创与 Arace 对应选项均显示不可订。暂缓列入实购金额。 | 历史／页面标价折 **¥3,663.66 / ¥4,331.00** |

采用项目汇率 1 元兑 US$0.14985。以上是单套参考，税费、运费、启动介质和测试 SSD 按实际配置另计。友善电子为大陆供应商，此处使用其美元商城配置价，大陆仓与含税人民币报价仍待核。每款做五台时可共用同一个软件台架；两种 A14 套件是预算选项，不叠加。板级功耗、键盘手感、面板时序、散热和电池充电仍需在各自整机验证。[CM3588 单件商品](https://www.friendlyelec.com/index.php?route=product/product&product_id=294) · [CM3588 Plus 商品](https://www.friendlyelec.com/index.php?route=product/product&product_id=299) · [O6N 安联](https://shop.allnetchina.cn/products/radxa-orion-o6n) · [O6N Arace](https://arace.tech/products/radxa-orion-o6n) · [采购表](pilot-bom.csv)

首件使用所购板对应版本的厂商系统与原配电源。记录 PCB 丝印、镜像版本、电源配置及启动介质。进入 Linux 后执行下列采集命令，reference 表示厂方开发板，prototype 表示自研首板。记录实际报告的设备树或 DMI、Linux 可用内存、UEFI 入口、PCI 设备和链路、DRM 口状态；不同固件可提供不同的识别信息。将结果和具体硬件对应归档，结合实测连接方式判断。脚本已在云主机及模拟设备目录验证，项目尚未产生四款实机的启动记录。[A14 原厂启动步骤](https://wiki.friendlyelec.com/wiki/index.php/CM3588#Get_Started) · [P1 官方系统与固件](https://docs.radxa.com/en/orion/download)

```sh
python3 tools/verification/capture_first_boot.py A14 reference 'CM3588 / 按实际 PCB 填写版号' > first-boot.json
```

复核机械数字时分别下载上方两份原厂 STEP ZIP，在有 CadQuery、NumPy 和 OpenSCAD 的仓库环境中执行。脚本检查原始 STEP 文件摘要，使用当前 A14 和 Cube 外壳源文件重做截面与交集。

```sh
python tools/verification/check_compute_boards.py CM3588_NAS_SDK_2309_3D_stp.zip radxa_orion_o6n_3d_stp_v1.11.zip
```
