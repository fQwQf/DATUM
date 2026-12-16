# Para 开源硬件家族全栈固件工程（Hybrid C11 + Rust 2021 + STM32G431 Cortex-M4F A20OS EC + DeviceTree）

> **A20OS × Para 软硬件一体协同开发升级**：本目录现已与 [`fQwQf/A20OS`](https://github.com/fQwQf/A20OS) 完成全栈对齐（架构规范见 [`../docs/A20OS_Para_CoDesign_Architecture.md`](../docs/A20OS_Para_CoDesign_Architecture.md)，编译产物校验清单见 [`a20os-manifest.json`](a20os-manifest.json)）：
> - **板载 `16 MB QSPI NOR` `a20os_parainstaller_fit` (`0x280000`)**：驻留 **`3.96 MiB`** `xz -9` 自包含 `A20OS` 救援镜像（内置 21 个 `.a20drv` Early DriverStore + `/bin/parainstaller` `152,296 B` + `/bin/aic8800d` `77,528 B`，富余 **`9.04 MiB`**），并由 `ParaBoot` (`U-Boot v2025.10` `Retained-Handoff` + `EFI_DTB_FIXUP` + `Fn+U` `Tow-Boot UMS`) 统一引导 `A20OS` 与主流 Linux。
> - **零改板同封装 `STM32G431GBU6` (`UFQFPN-28`, `C529463`) 异构集群 EC**：直接运行 **`A20OS PROFILE=mcu` (`BOARD=para-ec`)**，实测固件 [`para-ec/para_ec_a20os_mcu.bin`](para-ec/para_ec_a20os_mcu.bin) 为 **`64,716 B`**，通过 `USART2 115200 8N1 SLIP` (`"para.ec.ctrl"`) 与主控协同。


> **设计原则**：拒绝空头架构文档——本目录下的每一行固件与设备树代码均经过真实交叉编译器、QEMU ARM64 指令级仿真、裸机链接器与加密哈希单元测试验证。通过 **`make -C firmware check`** 或仓库统一门禁 **`python3 tools/verification/verify_para_repo.py`** 即可一键复现全部编译与自检。

## 一、为什么采用「C11 寄存器层 + Rust 引导/装机层 + 裸机 C11 EC」混合固件策略？

针对嵌入式底层固件在 **C、Rust 与 Zig** 三种语言间的工程权衡，Para 家族按**硬件耦合度与故障爆炸半径**切分为两层，兼取确定性与内存安全：

| 固件子层 | 选用语言与工具链 | 为什么不选纯 C / 纯 Zig / 纯 Rust 单一方案？ | 真实编译产物与实测体积 |
| :--- | :--- | :--- | :--- |
| **底层寄存器 HAL、板级守护与笔记本裸机 EC**<br>（[`hal-c/`](hal-c/include/para_hal.h)、[`para-ec/`](para-ec/ec_main.c)） | **ISO C11 (`-Wall -Wextra -Werror`)**<br>`aarch64-linux-gnu-gcc` + `arm-none-eabi-gcc (-ffreestanding -nostdlib)` | SoC `BUS_IOC` `HIWORD_UPDATE` 位掩码、`FUSB302B` BMC PDO 寄存器、以及 `32 KB` Flash 的 **STM32G431GBU6 Cortex-M4F 笔记本 EC** 与原厂 TRM / U-Boot / TF-A 头文件 1:1 对应；C11 零运行时、零异常栈开销，裸机寄存器 HAL 仅占 **`768 Bytes`**，完整 `A20OS PROFILE=mcu` SLIP 集群固件占 **`64,716 Bytes`**（`128 KB` ECC Flash 富余近半）（而 Zig 0.13/0.14 自举编译器版本间标准库 API 仍在演进，不利于 5–10 年工业硬件 LTS 锁定）。 | `para_ec_a20os_mcu.bin`：**`64,716 B`**（`A20OS PROFILE=mcu`，裸机寄存器 HAL 核验层 `768 B`）<br>`para-board-daemon`：**`qemu-aarch64` 实测通过** |
| **引导分区引擎、`GPT` 解析与内置救援系统 `ParaInstaller`**<br>（[`paraboot-rs/`](paraboot-rs/Cargo.toml)） | **Rust 2021 (`opt-level="z"`, LTO, 零外部第三方 Crate)** + `build.rs` 静态链接 C11 `libparahal.a` | 解析不可信外部 U 盘/TF 卡的 **UEFI GPT 分区表**、暴露局域网 **HTTP/1.1 网页装机服务**、校验 **FIPS 180-4 SHA-256** 流式块刷写以及维护 **`16 MB` SPI NOR 双冗余 `A/B` CRC32 NVRAM** 是最易出现缓冲区溢出与断电半砖的高危区；Rust 在零外部依赖下彻底消除内存越界，并通过 C ABI FFI 无缝调用 `libparahal.a`。 | `parainstaller`（strip 后）：**`338,320 B` (`330.4 KB`)**<br>`paraboot-mkimage`：**`297,360 B`** |
| **五款主机硬件拓扑描述**<br>（各主机 `firmware/*.dts`） | **Linux 主线 DeviceTree (`dtc`)** | 统一声明全系 **`16 MB` (`0x01000000`) QSPI NOR** 五分区表、`C1/C2 SBU` 正反插保护、`AIC8800D80` 微缝 Wi-Fi 6、`BQ25798` 0ms UPS 及 `Para Cube` 双盘 `1,400 ms` 错峰上电参数。 | 全部 **6 份 `.dtb`**（`1.2 KB – 2.8 KB`）`dtc` 零错误编译入库 |

## 二、目录结构与核心模块职责

1. **[`hal-c/`](hal-c/include/para_hal.h) — 跨平台 C11 硬件抽象层与 ARM64 板级守护进程**：
   - [`src/sbu_mux_hal.c`](hal-c/src/sbu_mux_hal.c)：实现 [`Para Card`](../Card/README.md) `C1 / C2` 口 `TI TLV7032` 非对称 `CC`（`5.1 kΩ / 2.2 kΩ`）`0° / 180°` 极性窗口判决、`TI TPD2S300` `24V` VBUS 短路硬锁断（`FLT_N=0` 时强制 `TMUX136` 高阻隔离）、以及 `RK3572 BUS_IOC`（`0xFD5F8000`）`UART2_M0 (1.5 Mbps)` 与 `CAN0_M0 (8 Mbps CAN-FD)` 原子 `HIWORD_UPDATE` 寄存器值计算。
   - [`src/fusb302_pd.c`](hal-c/src/fusb302_pd.c)：实现 `FUSB302B` USB-PD 3.0 Fixed Supply PDO 电压/功率筛选与 32 位 `RDO`（含 `Capability Mismatch` 标志）报文构造，确保 `Para Card` / `Para Box` 严格钳位 `≤ 12V` 输入、`Para Cube` / 笔记本协商 `20V`。
   - [`src/ups_sata_pwr.c`](hal-c/src/ups_sata_pwr.c)：实现 `TI BQ25798` `2S` 锂电 `0 ms` 掉电接管、`≤ 12%` 电量安全关机触发，以及 [`Para Cube`](../Cube/README.md) 双 `TPS25940L` **`1,400 ms` 错峰 SATA 启动门控**（`12V` 母线跌落小于 `4%` 方允许第二盘起转，防止双盘启动浪涌拉垮 `65W` PD 电源）。
   - [`src/board_daemon_main.c`](hal-c/src/board_daemon_main.c)：ARM64 Linux 静态守护进程入口，交叉编译后直接在 `qemu-aarch64` 下执行 `--self-test` 输出寄存器校验 JSON。
2. **[`para-ec/`](para-ec/ec_main.c) — 笔记本STM32G431GBU6 Cortex-M4F 嵌入式控制器固件（裸机 HAL 自检 `768 B` + `A20OS PROFILE=mcu` SLIP Leaf `64,716 B`）（服务 [`Para Book Lite`](../A14/README.md) 与 [`Para Book`](../P15/README.md)）**：
   - [`linker.ld`](para-ec/linker.ld) & [`startup_cm4.c`](para-ec/startup_cm4.c)：`32 KB` Flash / `8 KB` SRAM 裸机中断向量表与 `1 kHz` `SysTick` 节拍器。
   - [`ec_main.c`](para-ec/ec_main.c) & [`para_ec_a20os_mcu.bin`](para-ec/para_ec_a20os_mcu.bin)：`S5 → S3 → S0` 四级电源轨时序、`8×12` 键盘矩阵消抖及开机 **`Fn + R` / `F12` 长按 `400 ms` 硬件拉起 `ParaInstaller` 救援标志**；内置双机型温控策略——`Para Book Lite`（无风扇底壳肤温 `≤ 43.0°C` 线性调节 `8W–18W` `PL1`）与 `Para Book`（`48°C` 以下零转速静音，`48–82°C` Q11 定点无除法双涡轮线性调速维持 `35W` 满血释放）。
3. **[`paraboot-rs/`](paraboot-rs/Cargo.toml) — Rust 2021 `16 MB` SPI NOR 引导引擎与 `330 KB` 级 `ParaInstaller` 内置救援装机系统**：
   - [`src/flash_map.rs`](paraboot-rs/src/flash_map.rs)：精确定义成本低于 `¥15` 红线的 **`16 MB` (`0x0100_0000`) QSPI NOR** 五分区映射与双扇区 `A/B` CRC32 NVRAM（连续 3 次内核未清零启动计数自动回滚至备份槽或拉起 `ParaInstaller`）。
   - [`src/gpt_boot.rs`](paraboot-rs/src/gpt_boot.rs)：纯 Rust IEEE 802.3 CRC32 + UEFI `EFI PART`（LBA 1）及分区数组校验器，执行全家族统一引导顺序（外置 TF/USB `ESP` → 机内 NVMe/eMMC `ESP` → `16 MB` NOR `ParaInstaller`）。
   - [`src/sha256_flasher.rs`](paraboot-rs/src/sha256_flasher.rs)：通过 NIST FIPS 180-4 标准向量验证的纯 Rust SHA-256 与**防断电原子刷写器**（先抹除旧 LBA0/LBA1，按 `64 KB` 块流式写入 LBA 2..N，**最后一步原子提交 LBA 0 保护 MBR 与 LBA 1 GPT 头并做全盘回读 SHA-256 校验**，刷写中途拔电永不产生半砖脏分区）。
   - [`src/bin/parainstaller.rs`](paraboot-rs/src/bin/parainstaller.rs) & [`src/bin/paraboot_mkimage.rs`](paraboot-rs/src/bin/paraboot_mkimage.rs)：strip 后仅 **`330.4 KB`** 的救援系统主程序（同时内置零依赖 HTTP/1.1 Web 装机控制台、`/api/v1/status` 硬件 FFI 遥测接口、`POST /api/v1/flash` 原子刷机接口及 `80×24` 串口/帧缓冲 TUI）与 `16 MB` 量产 SPI NOR 编程器镜像打包校验工具。
4. **全家族 6 份已编译校验的设备树（`.dts` + `.dtb`）**：
   - [`Card/firmware/para-card-rk3572.dts`](../Card/firmware/para-card-rk3572.dts)（[`.dtb`](../Card/firmware/para-card-rk3572.dtb)）
   - [`Box/firmware/para-box-rk3572.dts`](../Box/firmware/para-box-rk3572.dts)（[`.dtb`](../Box/firmware/para-box-rk3572.dtb)）& [`Box/firmware/para-box-r3572a.dts`](../Box/firmware/para-box-r3572a.dts)（[`.dtb`](../Box/firmware/para-box-r3572a.dtb)）
   - [`Cube/firmware/para-cube-cd8180.dts`](../Cube/firmware/para-cube-cd8180.dts)（[`.dtb`](../Cube/firmware/para-cube-cd8180.dtb)）
   - [`A14/firmware/para-book-lite-rk3588.dts`](../A14/firmware/para-book-lite-rk3588.dts)（[`.dtb`](../A14/firmware/para-book-lite-rk3588.dtb)）
   - [`P15/firmware/para-book-cd8180.dts`](../P15/firmware/para-book-cd8180.dts)（[`.dtb`](../P15/firmware/para-book-cd8180.dtb)）

## 三、一键构建与实机前剩余原厂 NDA 依赖说明

```bash
# 一键交叉编译 ARM64 HAL (并在 qemu-aarch64 运行自检) + 编译 STM32G431 Cortex-M4F A20OS EC 裸机固件
# + 运行 Rust/C11 FFI 单元测试 + 生成 16MB SPI NOR 工厂镜像 + 编译全部 6 份 .dtb
make -C firmware check
```

- **原厂二进制与实机 Bring-up 边界说明**：当前 `paraboot-mkimage` 生成的 `16 MB` 镜像已完整填充架构分区头、真实编译的 `330.4 KB` `parainstaller` 二进制及 CRC32 双备份 NVRAM；物理样机回板贴片前，需将 Rockchip（`rkbin` `rk3572_ddr_lp4x_2112MHz` / `rk3588_ddr`）及此芯（`CD8180` UEFI/PMU 签发固件）的 NDA DDR Training 固件填入 `0x000000..0x0BFFFF` 槽位，并与主线 `Linux 6.12` `Image.xz` 封装进 `0x280000` FIT 分区即可直接烧录贴片。
