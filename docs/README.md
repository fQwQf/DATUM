# Para 家族文档中心导航（`docs/`）

本目录按**「现行统一总规范 → 子系统实算工程笔记 → 历史版本归档」**三级清晰组织：

## 1. 现行家族总规范与供应链主模型（统一命名版）
- **[`Para四机型模块化架构与工程总规范.md`](Para四机型模块化架构与工程总规范.md)**：双核四壳、制程分级、单工具快拆架构总览及 EVT/MP 成熟度边界说明。
- **[`Para_Family_Engineering_and_Manufacturing_Spec.pdf`](Para_Family_Engineering_and_Manufacturing_Spec.pdf)**：8 页排版级工程架构、三维 CAD、PCB 拓扑与量产差距审计总规范 PDF。
- **[`engineering/Para_Family_Master_BOM_and_CPL.xlsx`](engineering/Para_Family_Master_BOM_and_CPL.xlsx)**：6 工作表动态公式主 BOM、跨四机共享零件池（CPL）集采测算与工程成熟度门禁表。

## 2. 子系统实算与首件试制笔记（`docs/engineering/`）
- **跨机型总体与采购**：[四机型小批试制记录](engineering/pilot-build.md) · [计算平台路线与台架对比](engineering/compute-platforms.md) · [核心模块机内试排](engineering/core-module-fit.md) · [首批试装 PCB 组合](engineering/pcb-pilot-set.md) · [大陆现货与定制采购](engineering/china-pilot.md) · [未来定制电池包预留](engineering/future-battery.md)
- **Para Book Lite（目录 `A14/`）**：[可拆计算载板与铣窗](engineering/a14-core-carrier.md) · [4V 短主板供电](engineering/a14-host-power.md) · [独立 USB 烧录工装](engineering/a14-usb-loader.md) · [参考固件启动与负载记录](engineering/a14-reference-boot.md) · [现货电池试排](engineering/a14-stock-retail.md) · [电池舱维修布局](engineering/a14-service-layout.md) · [八区电池来料检具](engineering/a14-pack-inspection.md) · [10L 主板内存逐网布线状态](engineering/a14-memory-routing.md)
- **Para Book（目录 `P15/`）与双笔记本共用结构**：[屏幕公差与时序上限](engineering/laptop-panel-fit.md) · [屏线座移位与走线](engineering/p15-display-lead.md) · [双 2280 换盘试片](engineering/p15-storage.md) · [单槽与双槽 3.35V 供电压降](engineering/p15-ssd-power.md) · [双槽共轨](engineering/p15-ssd-bus.md) · [6 颗 T5 防脱底盖](engineering/laptop-cover-retention.md) · [主板支座剖面](engineering/laptop-board-service.md) · [电池出线核验](engineering/laptop-battery-leads.md)
- **Para Cube（目录 `Cube/`）**：[双 SATA 抽屉与锁扣](engineering/cube-sata.md) · [单仓 eFuse 保护与关断泄放](engineering/cube-bay-power.md) · [20V 上游共轨与起转冲击](engineering/cube-spinup.md) · [双盘 5V 台架测试](engineering/cube-sata-power.md)
- **Para Box（目录 `Box/`）**：[Q38 核心板启动与堆叠](engineering/box-q38-boot.md) · [5V 核心供电试板](engineering/box-core-supply.md) · [后置 USB-C 供电小板](engineering/box-rear-power.md) · [后排接口与短 SSD 试排](engineering/box-rear-io.md) · [双千兆网口试排](engineering/box-dual-lan.md) · [7 位现场端子与隔离台架](engineering/box-seven-field.md)

