# Para Hub — 零前螺钉三向直插功能模块家族（精简定型 3 款）

为消除桌面拓展坞 SKU 重叠并节省约 `¥22,000` 挤型与钢网 NRE，原无网口 `10 Gbps` 基础款与 `2.5GbE` 款已合并升级为单一满血信用卡等宽旗舰桌面坞 **`Para Hub`**，与工业光电隔离款 **`Para Hub Iso`**、BIOS 级无头运维款 **`Para Hub KVM`** 共同构成 **3 款职责正交的 `Para Hub` 矩阵**（全系前端 `-Z` 100% 零外露螺钉，中心高锁定 `Z_port = 4.18 mm`，通过 [`Para Bit`](../Link/README.md) 与 `Para Card C3` 实现纯平直连）：

![Para Hub 精简三剑客与 Para Link 互连硬件光追渲染图](../docs/renders/Para_Hub_and_Link_Matrix_Cycles_Render.png)

| 型号 | 尺寸 (`L × W × H`) | `0-DRC` PCB 工程 | 核心芯片与接口拓扑 | `1k` 量产 BOM |
| :--- | :--- | :--- | :--- | ---: |
| **Para Hub**（全功能 `10G + 2.5GbE` 桌面坞） | `50.00 × 53.98 × 13.00 mm` | [`pcb/hub/Para_Hub_4L.kicad_pro`](pcb/hub/Para_Hub_4L.kicad_pro)（4L，`32` 元件 / `595` 走线 `0-DRC`） | `VIA VL822-Q7` (`10 Gbps`) + `RTL8156BG` (`2.5GbE`) + `VL103R` (`DP1.4→HDMI 4K60 + 100W PD`) + `28V TPS54302`；左侧 `-X` 快插窗含 **`2× 10Gbps USB-A + 1× 10Gbps USB-C 数据口`**，后侧 `+Z` 含 **`2.5GbE RJ45 + HDMI 4K60 + 100W PD IN`** | **`¥86.50`** |
| **Para Hub Iso**（`2.5 kV` 工业现场总线模块） | `56.00 × 32.00 × 10.50 mm` | [`pcb/hub-iso/Para_Hub_Iso_2L.kicad_pro`](pcb/hub-iso/Para_Hub_Iso_2L.kicad_pro)（2L，`0-DRC`，`7.0 mm` 隔离沟） | `CH342F` + `ISO7741F` + `B0505S-1WR3` + `ADM2587E` + **`TCAN1044V-Q1` 隔离 CAN-FD / RS-485**（统一承接全系工业现场总线，后置 `7-Pin` 菲尼克斯端子） | **`¥65.00`** |
| **Para Hub KVM**（便携 BIOS 级 IP-KVM 运维舱） | `44.00 × 32.00 × 10.50 mm` | [`pcb/hub-kvm/Para_Hub_KVM_2L.kicad_pro`](pcb/hub-kvm/Para_Hub_KVM_2L.kicad_pro)（2L，`0-DRC`） | `MS2109` (`HDMI 1080p60 → UVC`) + `CH9329` (免驱硬件键鼠 HID 注入)，前端直插 `Para Card / Box`，尾端接任意被控服务器 | **`¥52.00`** |

- **三维结构 CAD 与 `$fn=120` 水密 STL**：[`cad/Para_Hub_Assembly.scad`](cad/Para_Hub_Assembly.scad) · [`cad/Para_Hub_Iso_Assembly.scad`](cad/Para_Hub_Iso_Assembly.scad) · [`cad/Para_Hub_KVM_Assembly.scad`](cad/Para_Hub_KVM_Assembly.scad) · [`cad/stl/`](cad/stl)

- **外观与装配精修定型**：全系后端盖紧固螺钉向内安全退让（`Para Hub` 为 `(±23.60, +3.35 mm)`、`Para Hub Iso` 为 `(±11.80, -2.55 mm)`、`Para Hub KVM` 为 `(±12.15, -2.55 mm)`），100% 保留外圆角倒角完整性；内部统一采用免加价哑光黑阻焊 PCB 与黑色侧窗遮光罩（零绿板外露），`Para Hub` 底面升级为 4 枚微凹 `Ø6.40 × 0.28 mm` 圆形防滑硅胶垫，[`Para Console Tail`](../Link/README.md) 升级为真实中空跑道形不锈钢 `24P` 镀金公头。
