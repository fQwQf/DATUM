# Para 自动化验证、几何校核与制板导出工具链（`tools/`）

所有脚本均在仓库根目录执行：

- **[`verification/verify_para_repo.py`](verification/verify_para_repo.py)**：一键复核全家族 9 块模块化架构板 `0 DRC / 0 未连网络`、全仓库所有 Markdown 文档相对链接零断链，以及统一品牌/产品名规范检查。
- **`fit/`（三维包络与毫米级干涉回归集）**：包含笔记本内部净空（`check_internals.py`）、电池与线束行程（`check_retail.py`、`check_lemur.py`、`check_laptop_battery_leads.py`）、底盖 `Torx T5` 防脱（`check_cover_fasteners.py`）、屏幕公差（`check_laptop_panels.py`）、以及 `Para Box` / `Para Cube` 核心模块堆叠校核（`check_core_modules.py`、`check_desktops.py`）。
- **`fabrication/`（真实焊盘分立试板 CAM 导出脚本）**：一键从各分立 KiCad 试板导出 Gerber、钻孔与装配图的自动化脚本（`export_a14_core_host.py`、`export_a14_usb_loader.py`、`export_box_rear_power.py`、`export_cube_bay_power.py`、`export_p15_ssd_power.py` 等）。
- **`step/`**：整机装配 STEP 模型导出工具（[`step/export_assembly.py`](step/export_assembly.py)）。
