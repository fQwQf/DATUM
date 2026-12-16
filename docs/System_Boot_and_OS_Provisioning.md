# Para 全家族系统引导、免驱安装与成本受控内置救急系统规范（ParaBoot 16MB Architecture）

> **适用范围**：覆盖 Para 开源硬件家族全部五款计算主机 —— **[`Para Card`](../Card/README.md)**（`RK3572`）、**[`Para Box`](../Box/README.md)**（`RK3572`）、**[`Para Book Lite`](../A14/README.md)**（`RK3588`）、**[`Para Cube`](../Cube/README.md)**（`CIX P1 CD8180`）与 **[`Para Book`](../P15/README.md)**（`CIX P1 CD8180`），配套编译实现位于 **[`firmware/`](../firmware/README.md)**。

## 一、核心工程决策：内置救急操作系统（`ParaInstaller`）是否必要？如何严控在 `≤ ¥15` 成本红线内？

### 1. 必要性评估：为什么五款 ARM64 主机需要板载救急系统？
与传统 x86 PC 自带通用 BIOS + 微软/Linux 统一 ISO 生态不同，ARM64 设备若**没有**板载独立引导与救急系统，一旦机内 `eMMC / NVMe` 为空白盘或分区损坏，用户将面临三大痛点：
- **无屏软路由/网关盲装死锁**：`Para Card` 或 `Para Box` 当作无头软路由部署时没有接显示器，传统方式只能在另一台 Windows 电脑装私有驱动运行 `RKDevTool`，或拆机接串口刷机；
- **非标准刷机包门槛**：普通用户无法直接用浏览器网页、手机热点或任意标准 ARM64 `.iso` U 盘一键写盘；
- **断电变砖风险**：把 Bootloader 放在用户系统盘（`eMMC / TF`）上时，`dd` 误操作或升级断电会直接导致设备无法开机。

### 2. 2026 年 QSPI NOR Flash 真实供应链核价与 `16 MB` 降维裁决（严格 `< ¥15`！）
经核查 2026 年第四季度立创商城（LCSC）/ 嘉立创 SMT 真实库存单价，原初规划的 `32 MB (256 Mbit)` `W25Q256JVEIQ` 因大容量 NOR 涨价已达 **`$3.1208`（约 `¥22.50`）** 且属嘉立创扩展库（另收 `$3` 换料费），**超出了 `¥15` 成本上限，应当果断舍弃**。  
但与此同时，**`16 MB (128 Mbit)` `SOIC-8 208mil` QSPI NOR** 不仅价格全部远低于 `¥15`，而且因为每台 ARM 主机本就**必须**配备至少一颗 `4 MB` SPI NOR 存放 UEFI / U-Boot 才能支持标准 U 盘/NVMe 引导，从 `4 MB` 升级到 `16 MB` 以额外装下救急系统的**真实边际增量成本仅为 `¥0 ~ ¥5.10`（甚至在嘉立创小批打样时因基础库免收 `$3` 换料费而比 `4 MB` 扩展库更便宜！）**：

| QSPI NOR 容量与型号 | 封装与立创编号 | 嘉立创 SMT 库别 | 100 片真实单价（USD / CNY） | 相比必选 `4MB` 纯引导芯片的增量成本 | 工程裁决 |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **`4 MB` `W25Q32JVSSIQ`**（仅够放 U-Boot/UEFI，无救急 OS） | `SOIC-8` | 扩展库 (`+$3`/次) | `$1.0736`（**约 `¥7.75`**） | 基准必选（`+¥0`，但小批需付换料费） | 仅能引导好盘，空盘无网页自救能力 |
| **`16 MB` `Winbond W25Q128JVSIQ`** | `SOIC-8 208mil` · **`C97521`** | **基础库 Basic（`¥0` 换料费！）** | `$1.7806`（**约 `¥12.85` ≤ `¥15`**） | **名义 `+¥5.10`，EVT 打样免换料费实际净省 `¥16+`** | **EVT 首样与嘉立创直投首选** |
| **`16 MB` `GigaDevice GD25Q128ESIGR`** | `SOIC-8 208mil`（同焊盘直替） | 充足现货 (`26,620+`) | `$0.9672`（**约 `¥6.98` ≤ `¥15`**） | **比华邦 `4MB` 还便宜 `-¥0.77`！** | **100u–1k 批量主力型号** |
| **`16 MB` `Zetta ZD25Q128CSIGT`** | `SOIC-8 208mil`（同焊盘直替） | 充足现货 (`10,886+`) | `$0.6448`（**约 `¥4.65` ≤ `¥15`**） | **`1k` 量产整颗仅 `~¥4.30`** | **千台量产高性价比二供** |
| ~~`32 MB` `Winbond W25Q256JVEIQ`~~ | `WSON-8 8×6mm` · `C97522` | 扩展库 (`+$3`/次) | `$3.1208`（**约 `¥22.50` > `¥15`**） | `+¥14.75`（超出 `¥15` 预算红线） | **已淘汰，全仓降维至 `16 MB`** |

### 3. 为什么用 Rust + C11 重写后，`16 MB` 就能轻松装下全功能救急系统且留有 `7.2 MB` 余量？
如果用臃肿的 Python / BusyBox / glibc 拼装救援系统，动辄需要 `25–30 MB`；而我们在 [`firmware/paraboot-rs/`](../firmware/paraboot-rs/Cargo.toml) 中采用**零外部依赖 Rust 2021 (`opt-level="z"`, LTO) + C11 `libparahal.a` FFI** 直接编写单文件 PID-1 救援守护程序 **`parainstaller`**：
- 实测编译并 `strip` 后的完整可执行文件（同时包含 HTTP/1.1 网页装机后台、JSON API、`80×24` 串口/HDMI 终端 TUI、NIST SHA-256 校验器、UEFI GPT 解析器与原子块刷写器）仅有 **`338,320 Bytes`（`330.4 KB`）**！
- 通过与自研模块化操作系统 **[`A20OS`](A20OS_Para_CoDesign_Architecture.md)** 软硬件一体协同开发，包含完整 `A20OS` 内核、**21 个 `.a20drv` Early DriverStore 驱动**、`/bin/parainstaller`（`149 KB`，支持 `raw/gz/xz/zstd` 流式解压、`PARA_DATA` 无损保留数据重装与 30 秒 `SW_PWRON` 在场确认）及 `/bin/aic8800d`（`76 KB` 微缝 Wi-Fi 6 热点代理）的自包含 `xz -9` 救援 FIT 镜像实测仅 **`3.96 MiB`（`4,155,684 B` / `4,155,600 B`）**，放入 `16 MB` 闪存的 **`13.00 MiB` `a20os_parainstaller_fit` 分区**后富余高达 **`9.04 MiB`** 空间（同时保留 `paraboot-rs` 跨平台宿主校验实现）！

## 二、`16 MB QSPI NOR`（`0x000000 – 0xFFFFFF`）精确分区映射表

以下布局已在 [`firmware/paraboot-rs/src/flash_map.rs`](../firmware/paraboot-rs/src/flash_map.rs)、`paraboot-mkimage` 工厂镜像生成器及全家族 **6 份 `.dts/.dtb` 设备树**中 100% 锁定并强制执行 4KB 扇区对齐校验：

| SPI NOR 地址区间 | 精确容量 | 分区标签 (`DTS / Rust`) | 硬件写保护与驻留内容 | 核心职责 |
| :--- | :---: | :--- | :--- | :--- |
| `0x000000 – 0x03FFFF` | **`256 KB`** | `idblock_spl` | **`SRP/WP#` 硬件只读**：SoC IDBlock + LPDDR4X/5 初始化 + TPL/SPL | 上电首跳，校验后续固件摘要并初始化内存与看门狗 |
| `0x040000 – 0x0BFFFF` | **`512 KB`** | `tfa_optee` | **`SRP/WP#` 硬件只读**：`ARM Trusted Firmware-A (BL31)` + `OP-TEE` | PSCI 多核电源管理、安全监控与硬件随机数服务 |
| `0x0C0000 – 0x27FFFF` | **`1,792 KB`** | `paraboot_uefi_uboot` | **`SRP/WP#` 硬件只读**（前三区合计 **`2.50 MB`**）：`U-Boot v2025.04 EFI` / `EDK2 UEFI` | 提供标准 **UEFI SystemReady (`EFI Stub / GRUB2`) 与 `extlinux.conf`** 双协议引导，点亮 `HDMI/eDP` 与 `1.5 Mbps` 串口菜单 |
| `0x280000 – 0xF7FFFF` | **`13.00 MB`**<br>(`13,312 KB`) | `a20os_parainstaller_fit` | **`A20OS` 自包含 `ParaInstaller` 救急系统**（**`3.96 MiB`** `xz -9` 内核 + 21 个 `.a20drv` + `parainstaller` + `aic8800d`，**富余 `9.04 MiB`**） | 机内空盘、连续 3 次启动失败回滚、或按键触发时 `2.5 秒` 内载入内存运行，零外设网页/串口/U盘原子装机 |
| `0xF80000 – 0xFFFFFF` | **`512 KB`** | `nvram_ab_state` | **双冗余 `A/B` CRC32 状态扇区**（`Slot A @ 0xF80000`，`Slot B @ 0xFC0000`） | 保存 `active_slot`、`remaining_tries` 看门狗回滚计数、出厂 MAC/SN 与 `force_rescue_once` 标志 |

## 三、全家族确定性引导优先级与四大场景无痛装机工作流

1. **统一引导扫描顺序（由 [`gpt_boot.rs`](../firmware/paraboot-rs/src/gpt_boot.rs) 实现并经单元测试验证）**：
   - **第 0 顺位（强制救援触发）**：机身 `Recovery` 键、笔记本键盘开机长按 `Fn + R` / `F12` `400 ms`（由 [`para-ec`](../firmware/para-ec/ec_main.c) 硬件采样）、或 NVRAM `force_rescue_once == 1` → 直接进入 `16 MB NOR` 内置 `ParaInstaller`。
   - **第 1 顺位（外置可移动介质）**：`MicroSD (TF)` 卡或任意 `USB-C / USB-A` U 盘 / 移动 SSD / [`Para Hub KVM`](../Hub/README.md) 虚拟光驱中存在有效 `GPT + EFI System Partition (ESP)` → 直接引导外部标准发行版安装盘或 Live OS。
   - **第 2 顺位（机内高速主盘）**：机内 `M.2 NVMe` 或板载 `64 GB eMMC 5.1` 存在有效 `GPT + ESP`（且看门狗 `remaining_tries > 0`）→ 正常引导生产系统（系统启动成功后由 `para-board-daemon` 重置 `remaining_tries = 3`）。
   - **第 3 顺位（空盘/坏盘自动自救）**：机内为空白盘、GPT CRC32 校验失败或连续 3 次启动崩溃 → **自动进入 `ParaInstaller` 救急系统**，无需任何专有 PC 刷机软件！
2. **防断电「最后提交 LBA1」原子刷写机制（由 [`sha256_flasher.rs`](../firmware/paraboot-rs/src/sha256_flasher.rs) 实现）**：
   - `ParaInstaller` 刷写 eMMC/NVMe 时，**第一步先清零目标盘 `LBA 0 + LBA 1`**，随后以 `64 KB` 对齐块流式写入 `LBA 2..N` 分区数据，最后一步才写入 `LBA 0 (Protective MBR)` 与 `LBA 1 (Primary GPT Header)` 并执行全盘回读 `SHA-256` 校验；即使刷机到 99% 突然拔电，下次上电也会因 LBA1 为空而干净重回 `ParaInstaller`，绝不进入半残废 rootfs。
3. **五款主机装机路径速查**：
   - **[`Para Card`](../Card/README.md)**：① 有屏态插 TF 卡或 U 盘 + `C3`（直连 Type-C 显示器或插 `Para Line HDMI` 转 HDMI） 一键克隆至 `64GB eMMC`；② 无屏软路由态插电后连微缝 Wi-Fi 6 热点 `Para-Setup-XXXX` 打开 `http://192.168.4.1` 网页装机，或插 [`Para Console Tail`](../Link/README.md)（`C1 SBU` 正反盲插 `1.5 Mbps` 串口线）在终端 TUI 装机；③ 侧舱 `0.9 mm` `MaskRom` 针孔兜底重刷 `16 MB SPI NOR`。
   - **[`Para Box`](../Box/README.md)** / **[`Para Cube`](../Cube/README.md)**：插网线自动 DHCP 后局域网浏览器访问 `http://para-install.local` 网页装机，或插任意 ARM64 Linux `.iso` U 盘走标准 UEFI 图形安装，亦可通过 [`Para Hub KVM`](../Hub/README.md) 远程带外挂载镜像。
   - **[`Para Book Lite`](../A14/README.md)** / **[`Para Book`](../P15/README.md)**：开机长按 `Fn + R` 或 `F12` 呼出内屏 `ParaBoot / ParaInstaller`，插 U 盘或连 Wi-Fi 在线恢复系统（体验对齐 macOS `Internet Recovery`，且 100% 开源可控）。
