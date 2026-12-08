# DATUM A14 / P15

两款可维修笔记本的 CAD、PCB 和试制资料。硬件设计暂停在 `v33`，两款整机均处于开发阶段。接手前请先查看[已验证范围与待办](项目交接.md)。

| | A14 · 14 英寸轻薄版 | P15 · 15.6 英寸全能版 |
|---|---|---|
| 整机外观 | [![A14 开盖外观](A14/images/overall.png)](A14/images/overall.png) | [![P15 开盖外观](P15/images/overall.png)](P15/images/overall.png) |
| 整机渲染图版本 | 第 25 版 | 第 27 版 |
| 编辑结构 | [OpenSCAD 总装](A14/cad/assembly.scad) | [OpenSCAD 总装](P15/cad/assembly.scad) |
| 查看装配 | [105° STEP](https://github.com/fQwQf/DATUM/releases/download/cad-105-v33/DATUM-A14-assembly-105deg.step) · [主板 STEP](A14/cad/mainboard.step) | [105° STEP](https://github.com/fQwQf/DATUM/releases/download/cad-105-v33/DATUM-P15-assembly-105deg.step) · [屏盖分解图](P15/images/P15-27-panel-stack.png) |
| 编辑电路 | [RK3588 参考主板](A14/pcb/DATUM-A14-RK3588.kicad_pro)，目标 RK3572 | [此芯 P1 参考屏口](P15/pcb/display/P15-CD8180-Display.kicad_pro)，目标 RK3688 |
| 工程进度 | [内存逐球连接清单](A14/verification/A14-33-memory-connections.csv) · [主板 DRC](A14/verification/A14-DRC.txt) | [屏口开发说明](P15/pcb/display/屏口开发说明.md) · [开合检查](P15/verification/P15-27-hinge-sweep.csv) |

## 下载或重新生成 105° 整机 STEP

[冻结快照 Release](https://github.com/fQwQf/DATUM/releases/tag/cad-105-v33) 附有两款整机的 STEP 和 `SHA256SUMS.txt`。A14 对应机械第 31 版，P15 对应机械第 27 版。下载两份 STEP 和校验表后，在下载目录运行 `sha256sum --check SHA256SUMS.txt` 即可核对原始附件。

**从源码导出。** 要重建本次冻结版，请在标签 `cad-105-v33` 对应的工程根目录执行以下命令。要导出后续修改，则在相应工作目录执行。以下示例适用于 Debian 13。使用 OpenSCAD 2021.01、FreeCAD 1.0（含可由 Python 导入的 `FreeCAD`、`Part`、`Import` 模块）、NumPy 和 manifold3d。铭牌文字使用 DejaVu Sans。

```sh
sudo apt install openscad freecad-python3 python3-numpy python3-venv fonts-dejavu-core
/usr/bin/python3 -m venv --system-site-packages build/step-env
build/step-env/bin/python -m pip install manifold3d==3.5.5
build/step-env/bin/python tools/step/export_assembly.py A14
build/step-env/bin/python tools/step/export_assembly.py P15
```

结果为 `build/step/DATUM-A14-assembly-105deg.step` 和 `build/step/DATUM-P15-assembly-105deg.step`。每次可单独导出一款。FreeCAD 安装在其他位置时，可用 `FREECAD_LIB` 指向该 Python 解释器可加载的 FreeCAD 模块目录。

[导出脚本](tools/step/export_assembly.py) 按机型清单从 `cad/assembly.scad` 逐组生成几何，读取工程内的托座 STEP，以及 A14 的板级几何与元件网格，再按铰链基准组装。新增或替换零件组时同步更新 [A14 清单](A14/cad/step-parts.json) 或 [P15 清单](P15/cad/step-parts.json)。导出结束后，脚本重新读取 STEP，检查实体数量、有效性和总体积。Release 校验表用于下载文件；重新导出的 STEP 可能因时间戳和实体编号不同而具有不同的文件哈希。

## 试制与资料

- **做首件**　[电源验证板、转轴托座、屏模组量规与试制说明](prototypes/README.md)
- **查设计依据**　[原始规格书](docs/spec/DATUMA14P15DesignSpecification.pdf) · [最近一次重大设计决定](docs/重大设计决定.md)
- **查旧版**　[版本索引、冻结文件清单和旧版复现方法](docs/历史版本.md)

两款机型的参数源共用 [CAD 模块](shared/cad)。克隆整个仓库后，请保留 KiCad 工程随附的封装、符号、3D 模型，以及 OpenSCAD 引用的网格文件。

从 P15 屏口工程导出主板 STEP 时，请安装 KiCad 9 标准 3D 元件库；阻容和 HPD 缓冲器通过 `KICAD9_3DMODEL_DIR` 引用。
