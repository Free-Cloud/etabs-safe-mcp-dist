---
name: safe-workflow
description: 核查 CSI SAFE 楼板面荷载、ETABS 导入后的传力与支承、板跨相对挠度及数据库表编辑；用于 SAFE 模型审阅、板带核对和对照计算结果。
---

# SAFE 模型工作流

更新时间：2026-12-16。

用当前会话实际可用的 SAFE MCP（共 50 个工具）。先调用 `safe_list_instances` 和 `safe_get_model_info`，记录目标 PID、完整 FDB 路径、单位和锁定状态。结果任务再用 `safe_get_analysis_status` 确认指定工况；目录、对象与属性核查按需调用 `safe_list_*`、`safe_get_*` 与 `safe_get_selected_objects`。记录实际获取来源，包括 MCP 在线表、旧导出和当前工程计算。

## 导入与板面荷载

- 查源 ETABS 的实际楼层、荷载模式和对象分配，用坐标及范围对应 SAFE 板块。按当前表目录读取 `Area Load Assignments - Uniform` 等实际分配表，逐板核对模式、方向、单位、荷载值和面积。补值时区分源模型实值与按用途推定项，核对输入、总量、反力与支承作用。
- 按验算目的选导出内容。本层重力查楼层自身荷载，上部柱墙终止或错位的转换层查上部传力，比较支承随动时查柱墙变形及其对应 ETABS 工况。导出后在 SAFE 回查实际荷载和支承位移。配筋验算需核实承载能力组合，挠度验算需核实服务性工况或组合及长期影响设定。
- `safe_get_database_table` 传 `pid` 和当前 `expected_model_path`。用 `next_offset` 续读至空值，核对 `row_count`、字段和返回记录。每页重新导出，期间固定软件筛选、模型和分析结果。大表需重复审阅时，优先使用同一次完整导出，保留路径、单位和时间。

## 挠度与支承

- 比较前固定工况或组合、变形方向、实际平面位置及同一条截线。记录跨端支承位移，按该跨度与边界条件求取截线上相对位移，再与适用限值比较。若沿直线跨按两端位移线性插值得到支承基线，写明该假定。平面与两端支座位置变化时，先核实可比性。
- 同时保留绝对位移、支承随动及相对挠度。标注短期或长期口径以及开裂、徐变、收缩的实际建模情况。缺少限值、支承或对应工况时给出已取得数据和待核验项。

## 板带创建、编辑与回读

- **板带创建**：使用 `safe_create_design_strips`（须显式传入 `expected_model_path`、`pid` 与 `confirm_create=true`），创建前核对楼板范围、层别（A/B 向）、起点/终点坐标与设计宽度，创建后用数据库表回读核验板带线段与宽度。
- **表编辑与受控写入**：已授权的数据库表编辑调用 `safe_apply_database_table_edit`（须使用当前编辑字段键、版本和完整数据；显示表可能截断或使用不同列名）。保留未授权改变的原记录，核对组合成员、对象键、板带线段与板块位置。另存副本用 `safe_save_model`，解锁用 `safe_unlock_model`（显式 `confirm_unlock=true`），运行分析用 `safe_run_analysis`（显式 `confirm_run=true`）；若用户要求保持副本锁定，先完成只读差异表。
- 核查 `applied`、`fatal_errors`、`error_messages`、`warning_messages`、`import_log`，逐对象读回差异。保存、分析状态和同工况结果分别验收。工具报错或取消后先读当前模型和操作状态，确认副本是否已经切换。
