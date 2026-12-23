---
name: cad-etabs-sync
description: >-
  Offline ETABS (.e2k / .$et) and AutoCAD (.dwg / .dxf) wall/column, slab, and
  beam plan export and XREF/XCLIP-aware geometry auditing. Use when exporting a
  story wall/column, slab thickness/opening, or beam plan DWG from an offline
  ETABS model, auditing wall pier lengths, slab thicknesses/openings, or beam
  locations/sections against a CAD drawing with nested XREFs and XCLIP
  boundaries, generating a clean color-coded overlay comparison DWG, or editing
  text and adding callouts inside a live running AutoCAD document via COM
  (section sizes, concrete grades) with text-avoidance and layer discipline.
  Falls back automatically to DXF if AutoCAD Core Console is unavailable.
---

# CAD–ETABS 墙柱/楼板/梁平面导出与图模校对联动 (`cad-etabs-sync`)

更新时间：2026-12-23。

## Overview

本技能聚焦 **ETABS 离线文本模型（`.e2k` / `.$et` 或同目录 `.edb` 对应文本）** 与 **AutoCAD 结构墙柱/楼板/梁图纸（支持单图及多层嵌套 XREF + `XCLIP` 裁剪）** 的双向几何联动：

1. **按楼层导出墙柱、楼板、梁平面图 DWG**：自动解析楼层标高、轴网、框架柱、垂直剪力墙（取顶节点 `soff=0` 并在转角按相邻墙半厚延伸合并）、墙壳连梁 Spandrel、楼板厚度分区/开洞及双线梁宽与截面标注，输出带轴网气泡、尺寸标注、剖面填充及构件统计表的 DWG（未检测到本机 `accoreconsole.exe` 时自动降级输出 `.dxf`，绝不改扩展名冒充 DWG）。默认写入源 E2K 同目录（传入 `output_path` 可指定模型目录外路径）。
2. **含嵌套 XREF / XCLIP 的 CAD 图模校对与叠图 DWG**：只读复制宿主图与网络共享 XREF 到本地纯 ASCII 临时目录，采用标准 2D 仿射矩阵与 `XClip` WCS 路径递归展开多层 `INSERT`（含非零插入点、旋转、缩放与反向裁剪 `SPATIAL_FILTER`），逐项比对墙肢长度/墙厚/柱截面、楼板厚度标注与开洞、梁位/梁宽/梁截面文字。CAD `*S-BDER` 边界仅作展示。默认去掉原图云线/圈注（`include_revclouds=False`），输出分层叠图 DWG、差异报告 JSON 与预览 PNG。
3. **在活动 CAD 进程内改图与圈注**（COM）：仅在用户明确要求改写/标注/调整时进行。涉及文字定位避让、已有同类文字"有则改无则新增"、图层纪律与 COM 稳定性坑位，**动手前必读** [references/cad-live-editing-and-callouts.md](references/cad-live-editing-and-callouts.md)。默认不保存图纸；改写前必须备份原值；绝不修改已有图层的属性。

## Dependencies

- **`etabs-workflow`**：当没有离线 `.e2k`/`.$et` 文件需联机读取运行中 ETABS 实例、追踪施工阶段替换/工况收敛，或进入受控副本改模时引用。
- **`etabs-model-auditing`**：当校对发现墙肢差异并需进一步按照 TCVN / Eurocode / ACI 规范校核剪压比、轴压比或抗剪配筋时引用。

## Quick Start

### 方式 A：直接调用 ETABS MCP 工具（推荐）

按任务直接选用下列离线工具，无需先导出再校对，也不必重复检查外参。仅在步骤或参数不明确时，按需查阅 `etabs_read_workflow` 的 `cad-wall-plan-sync`、`cad-slab-plan-sync` 或 `cad-beam-plan-sync`。同一批次可复用已确认的口径。

1. **墙柱平面导出与墙肢校对**：
   - `etabs_export_story_wall_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_wall_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-WALL-05A.dwg", tolerance_mm=50.0)`
2. **楼板厚度与开洞平面导出与校对**：
   - `etabs_export_story_slab_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_slab_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-SLAB-05A.dwg")`（默认核对板厚标注与洞口。`cad_drop_zones` 仅记录 CAD `*S-BDER` 闭合边界及可选数字标注，叠图用 `CMP-CAD-DROP` 虚线展示。板厚差不等于板面高差，不据此推断降板，也不做建筑房间范围匹配。）
3. **梁位与梁截面平面导出与校对**：
   - `etabs_export_story_beam_plan(source_path="H:/模型/A.e2k", story="6F")`
   - `etabs_compare_cad_beam_plan(source_path="H:/模型/A.e2k", story="6F", cad_path="D:/图纸/SX-A-BEAM-05A.dwg", beam_layers=["S-BEAM*"])`

### 方式 B：离线 CLI 脚本（脱离 MCP 或批量脚本运行）

```powershell
uv run skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py export-plan --source "<模型目录>\A-20261209.e2k" --story 6F --output "summary.json"
```

> CLI 脚本按 `ETABS_SAFE_MCP_REPO` 环境变量 → 脚本所在仓库上级目录 → 当前工作目录的顺序定位 `etabs_mcp/cad_sync.py`；在仓库外运行时请设置 `ETABS_SAFE_MCP_REPO` 指向仓库根目录。

## Utility Scripts

CLI 脚本位于 `skills/cad-etabs-sync/scripts/cad_etabs_sync_cli.py`（7 个子命令）。省略 `--output` 时向 stdout 输出完整 JSON；指定时另存 JSON，stdout 仅提示路径。校对自动生成差异报告，不必再另存一份。

**输出只新建，不覆盖**（CLI 与 MCP）：图纸默认写入模型文本所在目录，可用 `--dwg-out` / `--overlay-out` 指定新路径（MCP 为 `output_path` / `output_overlay_path`）。指定 `.dxf` 可直接输出 DXF。请求 `.dwg` 时，目标和同名降级 `.dxf` 都须空闲。预览启用时还会检查 `<图名>_preview.png`，校对另检查 `<图名>_report.json`。`--output` 不得与输入或任何成果重名。冲突时换新文件名或目录，不删除、覆盖或重复生成已有成果。无需预览可传 `--no-preview` 或 `render_preview=False`。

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

### 方式 C：在活动 CAD 进程内改图与圈注（COM，非 CLI）

CLI 与 MCP 工具**只读输入、另写新成果**，不修改原图。仅在用户明确要求改写底图文字或新增圈注时走 COM（`win32com.client.GetActiveObject("AutoCAD.Application")`），流程与口径见 [references/cad-live-editing-and-callouts.md](references/cad-live-editing-and-callouts.md)。

要点：默认不保存；改写前把原值写入新的备份 JSON；`Rotation` 是弧度须转角度；Y 向文字只配 Y 向梁；按外框定位并避让原图文字 + 梁线 + 本轮新增标注；标注角度按**所属梁走向**定，不跟随最近截面文字的角度；"原图已有"基准必须取自从未改动的磁盘原件；绝不修改已有图层属性，新增文字放文字图层而非梁线图层；按批次回读校验并如实报告差异，有疑问再独立复核。

## Error Handling & Fallbacks

- **仅输出可降级**：未找到 `accoreconsole.exe`、DWG 输出转换失败或文件头异常时，改为新建同名 `.dxf`，返回 `"format": "dxf"` 与 `fallback_reason`。冲突时不降级绕过。读取 DWG 宿主或外参仍需 Core Console；无此工具时请提供 DXF。
- **外部参照不可访问 / 缺失**：只读解析阶段跳过缺失文件并在 `missing_xrefs` 中显式列出，基于其余可见图层继续完成比对并提醒缺口。
- **非正交斜墙 / 顶底错位**：自动在 `warnings` 中提示斜墙角度及 `soff=0` 顶节点取数提示；详细几何规范与 XREF 解析机制见 [references/cad-xref-and-alignment.md](references/cad-xref-and-alignment.md)。

## Common Mistakes

1. **直接对 DWG 忽略 XREF 或忽略 `XCLIP` 边界**：`SX-A-WALL-05A` 类宿主图往往只画局部修改，其余墙体来自一/二级外部参照且经两级 `SPATIAL_FILTER` 遮罩；未应用嵌套 `XCLIP` 会导致大量幽灵墙肢或误报覆盖。
2. **用转角单段中心线长度直接对比 CAD 外包长度**：ETABS 节点在墙中心线交点，比 CAD 外包面少半个垂直墙厚；组合墙肢必须先做转角半墙厚延伸合并（`build_wall_union`）再按外包尺寸或门洞形态核对。
3. **直接向含中文路径或网络共享 UNC 路径调用 `accoreconsole.exe`**：AutoCAD 2016 Core Console 脚本对非 ASCII 路径易截断且不应直连协同共享目录；所有转换均须先只读复制到本地纯 ASCII 临时目录执行。
4. **把 `Rotation` 弧度当角度比较**：`AcDbText.Rotation` 返回弧度（`0` / `1.57`），与 ETABS 梁方向（角度）比较前必须 `math.degrees()`；否则竖向文字会配到相邻的横向梁上，造成误改底图文字。
5. **按插入点而非外框定位标注、避让时不计新增图元**：必须用 `GetBoundingBox()` 取外框，避让对象同时包含原图文字、梁线与本轮已新增的标注；竖排文字（rot≈90°）要求左右并排时须显式构造"右侧 + Y 向对齐"候选。
6. **用改动中途的快照当"原图已有"的基准**：判定原图已有文字必须取自**从未改动的磁盘原件**（离线读 DXF / `_extract_cad_tree`）。事故：先加了 12 条标注、之后才做快照，结果把自己的产物全记成原图，并据此反驳用户"这些不是我加的"。备份 JSON 若生成于改动之后同样不可信。
7. **标注角度跟随"最近截面文字"而非所属梁走向**：目标角度按梁 `ang` 定（`ang%180 ∈ [45,135]` → 90°，否则 0°）。归属链为 BTCT → 最近截面文字 → 该文字配到的梁 → 梁的 `ang`；文字本身的角度可能是错的。
8. **修改已有图层的属性**：`Layers.Add` 在图层已存在时抛异常被吞掉后，紧随的 `.color = N` 仍会执行并把原图图层改色。必须"先读后写"，对已有图层只读不写；新增文字放到文字图层（如 `S-BEAM-TEXT`），绝不放到梁线图层（`S-BEAM`）。详见 [references/cad-live-editing-and-callouts.md](references/cad-live-editing-and-callouts.md)。
9. **删除图元后重新遍历 `ModelSpace`**：删除会使枚举器失效并报"被呼叫方拒绝接收呼叫"；须先一次性缓存图元列表再执行删除/新增。`AddText` 的 `StyleName` / `Layer` 赋值可能静默失败，赋后须回读确认图层。
10. **用户指出问题时用自己写的判定去反驳**：先自查基准是否可靠（尤其"原图已有"的基准），再回应。用户比数据可信。
