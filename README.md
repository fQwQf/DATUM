# DATUM A14 / P15

两款可维修笔记本的 CAD、PCB 和试制资料。硬件设计暂停在 `v33`，两款整机均处于开发阶段。接手前请先查看[已验证范围与待办](项目交接.md)。

| | A14 · 14 英寸轻薄版 | P15 · 15.6 英寸全能版 |
|---|---|---|
| 整机外观 | [![A14 开盖外观](A14/images/overall.png)](A14/images/overall.png) | [![P15 开盖外观](P15/images/overall.png)](P15/images/overall.png) |
| 整机渲染图版本 | 第 25 版 | 第 27 版 |
| 编辑结构 | [OpenSCAD 总装](A14/cad/assembly.scad) | [OpenSCAD 总装](P15/cad/assembly.scad) |
| 查看装配 | [105° STEP](A14/cad/assembly-105deg.step) · [主板 STEP](A14/cad/mainboard.step) | [105° STEP](P15/cad/assembly-105deg.step) · [屏盖分解图](P15/images/P15-27-panel-stack.png) |
| 编辑电路 | [RK3588 参考主板](A14/pcb/DATUM-A14-RK3588.kicad_pro)，目标 RK3572 | [此芯 P1 参考屏口](P15/pcb/display/P15-CD8180-Display.kicad_pro)，目标 RK3688 |
| 工程进度 | [内存逐球连接清单](A14/verification/A14-33-memory-connections.csv) · [主板 DRC](A14/verification/A14-DRC.txt) | [屏口开发说明](P15/pcb/display/屏口开发说明.md) · [开合检查](P15/verification/P15-27-hinge-sweep.csv) |

## 试制与资料

- **做首件**　[电源验证板、转轴托座、屏模组量规与试制说明](prototypes/README.md)
- **查设计依据**　[原始规格书](docs/spec/DATUMA14P15DesignSpecification.pdf) · [最近一次重大设计决定](docs/重大设计决定.md)
- **查旧版**　[版本索引、冻结文件清单和旧版复现方法](docs/历史版本.md)

两款机型的参数源共用 [CAD 模块](shared/cad)。克隆整个仓库后，请保留 KiCad 工程随附的封装、符号、3D 模型，以及 OpenSCAD 引用的网格文件。

从 P15 屏口工程导出主板 STEP 时，请安装 KiCad 9 标准 3D 元件库；阻容和 HPD 缓冲器通过 `KICAD9_3DMODEL_DIR` 引用。
