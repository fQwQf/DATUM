# DATUM A14 / P15

这是两款笔记本的统一 Git 工作目录。打开本目录即可继续设计。硬件冻结点为 `v33`，A14 参考主板为第 33 版，A14 整机结构为第 31 版，P15 结构与屏口为第 27 版。两款整机均未放行投板或开模。[项目交接](项目交接.md) · [重大设计决定](重大设计决定.md)

| 常用工程 | 编辑入口 |
|---|---|
| A14 电气 | [KiCad 主工程](A14/DATUM-A14-RK3588.kicad_pro) |
| A14 结构 | [OpenSCAD 参数源](Mechanical/DATUM_A14_31.scad) · [装配 STEP](Mechanical/A14-31-assembly-105deg.step) |
| P15 电气 | [KiCad 屏口工程](P15/CD8180-Display-27/P15-CD8180-Display.kicad_pro) |
| P15 结构 | [OpenSCAD 参数源](Mechanical/DATUM_P15_27.scad) · [装配 STEP](Mechanical/P15-27-assembly-105deg.step) |

## 查看历史

`main` 是日常工作分支。已有的 `v04` 至 `v33` 分别对应当时实际交付的工程包。标签按包内相对路径、文件内容及可执行位导入，仅去掉各交付包最外层的版本目录。早期各包的交付范围曾变化，因此比较两个标签时，文件移出交付包也会显示为删除。历史提交的作者与时间记录本次档案导入，设计决策及原始证据保留在对应版本的文件里。

```sh
# 查看各版主题
git log main --oneline --decorate

# 查看第 32 至 33 版主板的改动规模
git diff --stat v32 v33 -- A14/

# 读取第 32 版决策，当前工作目录保持原样
git show v32:重大设计决定.md
```

最早的设计规格与 CAD／PCB 使用标签 `input-baseline`。其后的初评图、P15 拨片修订、P15 R3 与 A14 联合草案依次使用 `initial-review`、`p15-r2`、`p15-r3-a14-draft`。单项试制包、专项开发包和交付包之外的工程文件收在 `legacy-assets`，可用 `git ls-tree -r --name-only legacy-assets` 查看。Git 直接保存本项目的 STEP、渲染图和 CAM 文件。

## 继续开发与交接

继续修改时直接编辑当前工程，检查 `git status` 与 `git diff`，把同一次设计修改、决定理由和相应验证结果一并提交。阶段冻结后，在已验证提交上使用下一个版本标签，例如 `git tag -a v34 -m "第 34 版冻结"`。标签名称表示项目版本，具体投板、试制或开模范围由该版本的交接记录说明。

拿到离线文件 `DATUM-history.bundle` 后，在新的位置执行以下命令即可还原工程及全部历史标签。

```sh
git clone --tags -b main DATUM-history.bundle DATUM
git -C DATUM fetch origin 'refs/tags/*:refs/tags/*'
git -C DATUM tag --list
```
