# A20OS × Para 软硬件一体协同开发总架构规范

> **工程准则**：绝不为迁就操作系统既有驱动缺口而妥协或阉割任何一项 `Para` 硬件能力；缺失的内核驱动、用户态固件代理、异构集群 MCU 固件与板载装机工具全部在 **[`A20OS`](https://github.com/fQwQf/A20OS)** 与 **[`Para` (`DATUM`)](https://github.com/fQwQf/DATUM)** 双仓直接正向开发完成。唯一允许的硬件变更为**架构更纯粹、零模具浪费或零成本同封装性能严格更优**的软硬件一体升级。

## 一、零硬件妥协驱动矩阵（`A20OS` 21 个 `.a20drv` Early DriverStore 全量内置）

为确保五款主机与三款拓展坞在目标 `eMMC / NVMe / SATA` 完全空白时即可单镜像自举，`A20OS` 将全部 **21 个 `.a20drv` 模块**直接封装进内核 Early DriverStore，配合 `xz -9` 高压缩率装入板载 `16 MB QSPI NOR` 的 `a20os_parainstaller_fit` 分区（`0x280000`）：

| Para 硬件设计特征 | 物理芯片与总线 | A20OS 对应内核/用户态实现 | 实测指标与协同收益 |
| :--- | :--- | :--- | :--- |
| **[`Para Card`](../Card/README.md)** 方案 A **`C3` 全功能 Type-C `4K@60Hz` 零缺口输出** | `RK3572 eDP 1.3 TX` + `TI HD3SS460RHRR / VIA VL171` + `FUSB302B` (`I2C1 0x22`) | `para-pmu-ec` (`para_pmu_ec.c` VESA `SVID 0xFF01` 结构化 VDM 状态机 + `AMSEL/POL` 控制) | 彻底取消侧边偏心 `Mini-HDMI` 与上下壁缺口；插 **[`Para Line HDMI`](../Link/README.md)** / C 口屏自动切入 **4-Lane `4K@60Hz`**（Pin Assignment `C`），插 **[`Para Hub`](../Hub/README.md)** 自动切入 **2-Lane `DP + 5Gbps USB3`**（Pin Assignment `D`） |
| **[`Para Card`](../Card/README.md)** `6.80 mm` `-Z 0.50 mm` 微缝无线 | `AIC8800D80` (`SDIO 3.0`, `c8a1:0082`) | `aic8800-sdio` (`aic8800_broker.c`) + `/bin/aic8800d` (`77,544 B`) | 100% 保留超薄全铝微缝天线；冷启动自动开启 `Para-Setup-XXXX` (`192.168.4.1`) 网页装机热点 |
| **[`Para Card`](../Card/README.md)** `C1` 一线通装机与 **[`Para Hub`](../Hub/README.md)** `2.5GbE` | `RK3572 USB OTG` + `RTL8156BG` | `usb-cdc-ncm` (`usb_cdc_ncm.c`) + `xhci-platform` | `C1` 插电脑即枚举免驱 `192.168.7.1` 虚拟网卡；插 `Para Hub` 即获 `2.5GbE` 高速网口装机 |
| **[`Para Box`](../Box/README.md)** 双网口软路由与 `0ms` UPS | `RK3572` EQOS RGMII / `RTL8125BG` + `BQ25798` | `dwmac-rk` (`dwmac_rk.c`) + `r8169` + `para-pmu-ec` | 原生驱动双路千兆 RGMII 与 PCIe `2.5GbE`，实时监控 `2S 18650` `0ms` 掉电切换 |
| **[`Para Cube`](../Cube/README.md)** 桌面混闪 NAS 双盘错峰 | `CIX P1 CD8180` + 双 `NVMe` + `ASM1166` SATA | 解锁 AArch64 `ahci`、`nvme`、`r8169` + `para-pmu-ec` | `TPS25940L` `1,400 ms` 错峰双盘上电与 `12 V` 轨欠压门控在 `A20OS` 与 Linux 下完全一致 |
| **[`Para Book Lite`](../A14/README.md)** & **[`Para Book`](../P15/README.md)** 声学/输入/无线 | `ES8388` I2S + `I2C-HID` 触控板 + `RTL8852BE / WCN7850` | `es8388-codec` + AArch64 `i2c-designware` / `i2c-hid` / `rtw89-pci` | 内屏 `GOP fbcon`、精准触控板、立体声音频与 `M.2 2230` Wi-Fi 6/7 开箱即用 |

## 二、零成本同封装硬件升级：`STM32G431GBU6` 异构集群笔记本 EC

在 **[`Para_A14_Perimeter_Host_4L`](../A14/pcb/perimeter-host/Para_A14_Perimeter_Host_4L.kicad_pro)** 与 **[`Para_P15_Perimeter_Host_6L`](../P15/pcb/perimeter-host/Para_P15_Perimeter_Host_6L.kicad_pro)** 两张母板上，原 `STM32G071GBU6N` (`64 MHz` Cortex-M0+, 立创 `C529336`, `¥5.80`) 同焊盘原位升级为 **`ST STM32G431GBU6`**（`UFQFPN-28 4×4 mm` `Para_Lib:QFN28_4x4mm_P0p4_EP`，立创 **`C529463`**，零售 `¥5.80` / 千片 `¥5.50`，**零走线改动、`18/18` 板卡 `0-DRC` 保持不变**）：

1. **主控与 EC 运行同一个操作系统**：`STM32G431GBU6` 具备 `170 MHz` `ARMv7E-M` Cortex-M4F 内核、`128 KiB` 单体 ECC Flash 与 `32 KiB` SRAM，直接运行 **`A20OS PROFILE=mcu` (`ARCH=armv7m BOARD=para-ec`)**，实测编译产物 [`firmware/para-ec/para_ec_a20os_mcu.bin`](../firmware/para-ec/para_ec_a20os_mcu.bin) 仅为 **`64,716 Bytes`（`63.20 KiB`）**，仅占 `124 KiB` 可用代码区的 **`51.0%`**，并在末尾 `0x0801F000–0x0801FFFF` 预留 `2 × 2 KiB` 64-bit ECC 双字原子纪元账本。
2. **`USART2 115200 8N1 SLIP` 异构集群 Leaf 节点 (`"para.ec.ctrl"`)**：EC 通过硬件 `96-bit UID` 与单调启动纪元接入主 SoC `A20OS` 集群，暴露 `"PEC1"` 12 字节定长 RPC 服务槽，硬件级闭环执行 **Para Book Lite** `43.0 °C` 均热板肤温 `8–18 W` PL1 调功、**Para Book** `25 kHz` 超声波双涡轮风扇转速曲线（`35 W` PL1）、`Fn+R` (`A20OS` 救急) / `Fn+U` (`Tow-Boot UMS` 暴露机身磁盘) 冷启动热键锁存，以及 `SW_PWRON` 30 秒物理在场确认防误刷门控。

## 三、`16 MB QSPI NOR` 实测镜像预算与 `ParaBoot` 双系统无缝引导

| 分区偏移与容量 | 分区名 | 驻留固件与实测体积 | 协同机制说明 |
| :--- | :--- | :--- | :--- |
| `0x000000` (`256 KiB`, RO `WP#`) | `idblock_spl` | SoC BootROM TPL/SPL + LPDDR4X/5 训练参数 | 硬件写保护永不覆写 |
| `0x040000` (`512 KiB`, RO `WP#`) | `tfa_optee` | `ARM Trusted Firmware-A (BL31)` + `OP-TEE` | PSCI 多核电源管理 |
| `0x0C0000` (`1,792 KiB`, RO `WP#`) | `paraboot_uefi_uboot` | `U-Boot v2025.10` (`Retained-Handoff` + `EFI_DTB_FIXUP` + `Tow-Boot UMS`) | ① 保持 RGMII/USB3/eDP-DP/GOP 时钟不断电移交 `A20OS`；② 自动向 UEFI 配置表注入统一 DTB，无缝引导 `A20OS` 与主流 Linux 发行版；③ `Fn+U` / 长按 6 秒直接把机身 `eMMC/NVMe` 变成免驱 U 盘 |
| `0x280000` (**`13.00 MiB`**) | `a20os_parainstaller_fit` | **`para-rk` FIT: `2,572,560 B` (`2.45 MiB`)**<br>**`aarch64-efi` FIT: `4,156,516 B` (`3.96 MiB`)** | 内含完整 `A20OS` 内核 + `.a20drv` Early DriverStore（含 `C3 DP Alt-Mode` 状态机）+ BusyBox + `/bin/parainstaller` (`152,184 B`) + `/bin/aic8800d` (`77,544 B`)；**`para-rk` 分区内富余达 `10.55 MiB`（`81.1%` 空闲余量），`aarch64-efi` 富余 `9.04 MiB`（`69.5%`）** |
| `0xF80000` (`512 KiB`) | `nvram_ab_state` | 双扇区 CRC32 `A/B` 槽位状态与看门狗计数 | 连续 3 次启动失败自动回滚或切入 `A20OS ParaInstaller` |

全栈构建产物摘要与 `SHA-256` 锁定清单详见 [`firmware/a20os-manifest.json`](../firmware/a20os-manifest.json)。
