# Para Hub — 零前螺钉纯轴向对称功能模块家族（精简定型 3 款）

为消除桌面拓展坞 SKU 重叠（立省约 `¥22,000` 挤型与钢网 NRE）并彻底根治传统单侧出线扭拽与立面贴底失衡，旗舰桌面坞 **`Para Hub`** 升级为**方案 A（前后双端面纯轴向对称 · 左右两侧挤型壁 100% 零开孔 · 接口在 `13.00 mm` 立面上 `Y = 0.00 mm` 绝对垂直居中）**，与工业光电隔离款 **`Para Hub Iso`**、BIOS 级无头运维款 **`Para Hub KVM`** 共同构成 **3 款职责正交的 `Para Hub` 矩阵**：

![Para Hub 精简三剑客与 Para Link 互连硬件光追渲染图](../docs/renders/Para_Hub_and_Link_Matrix_Cycles_Render.png)

| 型号 | 尺寸 (`W × L × H`) | `0-DRC` PCB 工程 | 核心芯片与纯轴向接口拓扑 | `1k` 量产 BOM |
| :--- | :--- | :--- | :--- | ---: |
| **Para Hub**（全功能 `10G + 2.5GbE` 纯轴向对称桌面坞） | `68.00 × 42.00 × 13.00 mm`（`1.619:1` 黄金比例） | [`pcb/hub/Para_Hub_4L.kicad_pro`](pcb/hub/Para_Hub_4L.kicad_pro)（`64.6×38.4 mm` 4L，`32` 元件 / `638` 走线 `0-DRC`） | `VIA VL822-Q7` (`10 Gbps`) + `RTL8156BG` (`2.5GbE`) + `VL103R` (`DP1.4→HDMI 4K60 + 100W PD`) + `28V TPS54302`；**左右两侧壁零开孔**（免除侧铣二次装夹，单壳省 `¥9–¥12`），**前端 `-Z` 零螺钉镜像对称 `2× 10G USB-A + 中置 10G USB-C + 居中状态灯`**，**后端 `+Z` 对称排布 `USB-C Host + 2.5GbE RJ45 + HDMI 4K60 + 100W PD IN`**，全接口 `Y = 0.00 mm` 立面正中，配 [`120 mm Para Line`](../Link/README.md) 连接全系主机 | **`¥78.50`** |
| **Para Hub Iso**（`2.5 kV` 工业现场总线模块） | `32.00 × 56.00 × 10.50 mm` | [`pcb/hub-iso/Para_Hub_Iso_2L.kicad_pro`](pcb/hub-iso/Para_Hub_Iso_2L.kicad_pro)（2L，`0-DRC`，`7.0 mm` 隔离沟） | `CH342F` + `ISO7741F` + `B0505S-1WR3` + `ADM2587E` + **`TCAN1044V-Q1` 隔离 CAN-FD / RS-485**（统一承接全系工业现场总线，后置 `7-Pin` 菲尼克斯端子） | **`¥65.00`** |
| **Para Hub KVM**（便携 BIOS 级 IP-KVM 运维舱） | `32.00 × 44.00 × 10.50 mm` | [`pcb/hub-kvm/Para_Hub_KVM_2L.kicad_pro`](pcb/hub-kvm/Para_Hub_KVM_2L.kicad_pro)（2L，`0-DRC`） | `MS2109` (`HDMI 1080p60 → UVC`) + `CH9329` (免驱硬件键鼠 HID 注入)，前端直插 `Para Card / Box`，尾端接任意被控服务器 | **`¥52.00`** |

- **三维结构 CAD 与 `$fn=120` 水密 STL**：[`cad/Para_Hub_Assembly.scad`](cad/Para_Hub_Assembly.scad) · [`cad/Para_Hub_EndCaps_1to1.dxf`](cad/Para_Hub_EndCaps_1to1.dxf) · [`cad/Para_Hub_Iso_Assembly.scad`](cad/Para_Hub_Iso_Assembly.scad) · [`cad/Para_Hub_KVM_Assembly.scad`](cad/Para_Hub_KVM_Assembly.scad) · [`cad/stl/`](cad/stl)
- **外观与装配精修定型**：全系后端盖紧固螺钉向内安全退让（`Para Hub` 为 `(±30.80, +3.20 mm)`、`Para Hub Iso` 为 `(±11.80, -2.55 mm)`、`Para Hub KVM` 为 `(±12.15, -2.55 mm)`），100% 保留外圆角倒角完整性；内部统一采用免加价哑光黑阻焊 PCB（零绿板外露），`Para Hub` 内部 PCB 抬升至 `Y_top = -1.58 mm` 实现全接口 `Y = 0.00 mm` 垂直居中，底面配备 4 枚微凹 `Ø6.40 × 0.28 mm` 圆形防滑硅胶垫。
