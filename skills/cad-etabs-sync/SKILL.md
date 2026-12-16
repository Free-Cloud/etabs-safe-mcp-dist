---
name: cad-etabs-sync
description: >-
  Offline ETABS (.e2k / .$et) and AutoCAD (.dwg / .dxf) wall/column, slab, and
  beam plan export and XREF/XCLIP-aware geometry auditing. Use when exporting a
  story wall/column, slab thickness/opening, or beam plan DWG from an offline
  ETABS model, auditing wall pier lengths, slab thicknesses/openings, or beam
  locations/sections against a CAD drawing with nested XREFs and XCLIP
  boundaries, or generating a clean color-coded overlay comparison DWG. Falls
  back automatically to DXF if AutoCAD Core Console is unavailable.
---

# CAD–ETABS 墙柱/楼板/梁平面导出与图模校对联动 (`cad-etabs-sync`)

更新时间：2026-12-16。

## Overview

本技能聚焦 **ETABS 离线文本模型（`.e2k` / `.$et` 或同目录 `.edb` 对应文本）** 与 **AutoCAD 结构墙柱/楼板/梁图纸（支持单图及多层嵌套 XREF + `XCLIP` 裁剪）** 的双向几何联动：

1. **按楼层导出墙柱、楼板、梁平面图 DWG**：自动解析楼层标高、轴网、框架柱、垂直剪力墙（取顶节点 `soff=0` 并在转角按相邻墙半厚延伸合并）、墙壳连梁 Spandrel、楼板厚度分区/开洞及双线梁宽与截面标注，输出带轴网气泡、尺寸标注、剖面填充及构件统计表的 DWG（未检测到本机 `accoreconsole.exe` 时自动降级输出 `.dxf`，绝不改扩展名冒充 DWG）。默认写入源 E2K 同目录（传入 `output_path` 可指定模型目录外路径）。
2. **含嵌套 XREF / XCLIP 的 CAD 图模校对与叠图 DWG**：只读复制宿主图与网络共享 XREF 到本地纯 ASCII 临时目录，采用标准 2D 仿射矩阵与 `XClip` WCS 路径递归展开多层 `INSERT`（含非零插入点、旋转、缩放与反向裁剪 `SPATIAL_FILTER`），逐项比对墙肢长度/墙厚/柱截面、楼板厚度标注与开洞、以及梁位/梁宽/梁截面文字，固定默认去掉原图云线/圈注（`include_revclouds=False`），输出分层叠图 DWG、差异报告 JSON 与预览 PNG。

## Dependencies

- **`etabs-workflow`**：当没有离线 `.e2k`/`.$et` 文件需联机读取运行中 ETABS 实例、追踪施工阶段替换/工况收敛，或进入受控副本改模时引用。
- **`etabs-model-auditing`**：当校对发现墙肢差异并需进一步按照 TCVN / Eurocode / ACI 规范校核剪压比、轴压比或抗剪配筋时引用。

## Quick Start

### 方式 A：直接调用 ETABS MCP 工具（推荐）

先调用 `etabs_read_workflow(name="cad-wall-plan-sync")` / `"cad-slab-plan-sync"` / `"cad-beam-plan-sync"` 确认步骤，再直接调用纯离线工具（不挂接 ETABS 进程，无互斥锁冲突）：

1. **墙柱平面导出与墙肢校对**：
   - `etabs_export_story_wall_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_wall_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-WALL-05A.dwg", tolerance_mm=50.0)`
2. **楼板厚度与开洞平面导出与校对**：
   - `etabs_export_story_slab_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_slab_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-SLAB-05A.dwg")`（省略 `slab_layers` 时默认覆盖 `["S-SLAB*", "S-OPEN*", "S-THIN", "S-NUMS", "*S-BDER"]` 全部 5 类图层，避免漏掉洞口/降板区）
3. **梁位与梁截面平面导出与校对**：
   - `etabs_export_story_beam_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_beam_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-BEAM-05A.dwg", beam_layers=["S-BEAM*"])`

### 方式 B：离线 CLI 脚本（脱离 MCP 或批量脚本运行）

```powershell
uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py export-plan --source "<模型目录>\A-20261209.e2k" --story 6F --output "summary.json"
```

> CLI 脚本按 `ETABS_SAFE_MCP_REPO` 环境变量 → 脚本所在仓库上级目录 → 当前工作目录的顺序定位 `etabs_mcp/cad_sync.py`；在仓库外运行时请设置 `ETABS_SAFE_MCP_REPO` 指向仓库根目录。

## Utility Scripts

CLI 脚本位于仓库路径 `skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py`（共 7 个子命令），所有子命令均默认将完整 JSON 结果写入文件，stdout 仅输出简短状态摘要与路径：

1. **`export-plan`**：导出指定楼层墙柱/墙肢平面图 DWG（或自动降级 DXF）
   ```powershell
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py export-plan --source "H:\model\A.e2k" --story "39MF" --dwg-out "" --output "export_39mf.json"
   ```
   - `--dwg-out` 留空时默认写源 `.e2k` 同目录 `<模型名>_<楼层>_墙柱平面图.dwg`（0 根框架柱时自动命名为 `_墙肢平面图.dwg`）。

2. **`compare-walls`**：校对 CAD（含 XREF/XCLIP）与 ETABS 楼层墙肢长度并输出叠图 DWG
   ```powershell
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py compare-walls --source "H:\model\A.e2k" --story "6F" --cad "D:\SX-A-WALL-05A.dwg" --tolerance-mm 50 --wall-layers S-WALL --output "compare_6f.json"
   ```
   - 默认固定去掉原图 `G-Rvcd*` 修改云线与圈注；如需保留可加 `--include-revclouds`。
   - 可选 `--dx` / `--dy` 手动指定 CAD→ETABS 平移量（mm）；留空时自动基于独立墙柱中位数偏移配准，并在局部轴线极差 `> 100 mm` 时在结果 `warnings` 中标注。

3. **`export-slab` / `compare-slabs`**：导出楼板厚度分区与开洞平面图 DWG，或校对 CAD 楼板厚度标注与开洞
   ```powershell
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py export-slab --source "H:\model\A.e2k" --story "6F" --output "slab_6f.json"
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py compare-slabs --source "H:\model\A.e2k" --story "6F" --cad "D:\SX-A-SLAB-05A.dwg" --output "compare_slab_6f.json"
   ```

4. **`export-beam` / `compare-beams`**：导出梁平面布置图 DWG，或校对 CAD 梁位/梁宽与梁截面标注
   ```powershell
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py export-beam --source "H:\model\A.e2k" --story "6F" --output "beam_6f.json"
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py compare-beams --source "H:\model\A.e2k" --story "6F" --cad "D:\SX-A-BEAM-05A.dwg" --output "compare_beam_6f.json"
   ```

5. **`inspect-xrefs`**：仅只读检查 DWG 外部参照挂载树、XCLIP 裁剪与缺失路径
   ```powershell
   uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py inspect-xrefs --cad "D:\SX-A-WALL-05A.dwg" --output "xref_tree.json"
   ```

## Error Handling & Fallbacks

- **无 `accoreconsole.exe` 或 DWG 转换失败**：自动降级输出同名 `.dxf` 文件，并在返回 JSON 中标明 `"format": "dxf"` 与 `fallback_reason`（不以 DXF 改扩展名冒充 DWG）。
- **外部参照不可访问 / 缺失**：只读解析阶段跳过缺失文件并在 `missing_xrefs` 中显式列出，基于其余可见图层继续完成比对并提醒缺口。
- **非正交斜墙 / 顶底错位**：自动在 `warnings` 中提示斜墙角度及 `soff=0` 顶节点取数提示；详细几何规范与 XREF 解析机制见 [references/cad-xref-and-alignment.md](references/cad-xref-and-alignment.md)。

## Common Mistakes

1. **直接对 DWG 忽略 XREF 或忽略 `XCLIP` 边界**：`SX-A-WALL-05A` 类宿主图往往只画局部修改，其余墙体来自一/二级外部参照且经两级 `SPATIAL_FILTER` 遮罩；未应用嵌套 `XCLIP` 会导致大量幽灵墙肢或误报覆盖。
2. **用转角单段中心线长度直接对比 CAD 外包长度**：ETABS 节点在墙中心线交点，比 CAD 外包面少半个垂直墙厚；组合墙肢必须先做转角半墙厚延伸合并（`build_wall_union`）再按外包尺寸或门洞形态核对。
3. **直接向含中文路径或网络共享 UNC 路径调用 `accoreconsole.exe`**：AutoCAD 2016 Core Console 脚本对非 ASCII 路径易截断且不应直连协同共享目录；所有转换均须先只读复制到本地纯 ASCII 临时目录执行。
