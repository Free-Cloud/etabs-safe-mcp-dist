# SAFE OAPI MCP

SAFE 是独立的 STDIO 服务，仅需 `safe_mcp/requirements.txt` 和 [safe-workflow](../skills/safe-workflow/SKILL.md)，不依赖 ETABS 服务。**50 个工具全部在线**，以本服务的 MCP `tools/list` 为准。经用户同意后，通过 Windows 运行对象表挂接已打开的 SAFE；多实例必须指定 PID。

## 工具清单

- **实例、模型状态与选择（5）**：`safe_list_instances`、`safe_get_model_info`、`safe_get_object_statistics`、`safe_get_analysis_status`、`safe_get_selected_objects`
- **荷载、材料、截面与定义目录（22）**：`safe_list_load_patterns`、`safe_list_load_cases`、`safe_list_load_combinations`、`safe_list_material_properties`、`safe_list_frame_properties`、`safe_list_area_properties`、`safe_list_constraints`、`safe_list_diaphragms`、`safe_list_functions`、`safe_list_generalized_displacements`、`safe_list_groups`、`safe_list_link_properties`、`safe_list_rebar_properties`、`safe_list_tendon_properties`、`safe_list_tendon_objects`、`safe_list_grid_systems`、`safe_list_towers`、`safe_list_pier_labels`、`safe_list_spandrel_labels`、`safe_list_point_spring_properties`、`safe_list_line_spring_properties`、`safe_list_area_spring_properties`
- **分析单元列表（3）**：`safe_list_area_elements`、`safe_list_line_elements`、`safe_list_point_elements`
- **按楼层查询对象（5）**：`safe_list_story_points`、`safe_list_story_frames`、`safe_list_story_areas`、`safe_list_story_links`、`safe_list_story_tendons`
- **对象局部属性查询（8）**：`safe_get_point_restraint`、`safe_get_point_diaphragm`、`safe_get_frame_section`、`safe_get_frame_releases`、`safe_get_frame_local_axes`、`safe_get_area_property`、`safe_get_area_diaphragm`、`safe_get_area_local_axes`
- **数据库表读写检索（2）**：`safe_list_database_tables`、`safe_get_database_table`
- **受控写入、板带创建与分析（5）**：`safe_unlock_model`、`safe_save_model`、`safe_apply_database_table_edit`、`safe_create_design_strips`、`safe_run_analysis`

## 前提

1. Windows 已安装已验证的 CSI SAFE 22 或 23，并在桌面打开 `.fdb` 模型。其他版本将尝试兼容，但尚未完成程序集契约验证。
2. Python 安装了 `requirements.txt` 中的依赖。
3. 默认搜索 C/D/E/G 盘的常见安装目录；若仍无法定位，设置 `SAFE_INSTALL_DIR`，指向包含 `SAFEv1.dll` 的目录。

## 客户端绑定与重载

在根目录运行 `python -m safe_mcp.server`。绑定与重载见[安装说明](../INSTALL.md)。工具串行执行并使用 Windows 命名互斥锁；取消等待不会停止 SAFE 操作，结束前不要重复提交。

`safe_get_database_table` 可传 `pid` 及 `expected_model_path` 校验目标 FDB。显示表通过临时 CSV 逐行读取，拒绝重复表头或字段数不一致。每页按当时模型和筛选重新导出；把 `next_offset` 传给下一页的 `offset`，末页为 `null` 且 `truncated=false`。指定工况不存在时报告缺失，不自动替换。

## 安全写入顺序

1. 读取运行实例与模型信息，记录 PID 和完整 `.fdb` 路径。
2. 读取完整编辑表，保留可导入字段键、原记录和 `table_version`。显示表的列名与版本需对照编辑定义。
3. 调用表修改工具并设置 `confirm_apply=true`。服务先核验编辑表版本、字段键和最小原记录数。验证通过后在原目录创建不重名的 `_修改副本.fdb`，随后只解锁并修改副本。逐对象核对记录键及实际差异。
4. 检查 `applied`、错误、警告和 `import_log`，再显式保存工作副本。
5. 需要时运行分析，并重新读取结果表核验。

所有数据均标记为实时 SAFE OAPI 来源。独立的解锁工具会清除当前模型的分析结果；受保护的表修改流程始终先另存，再解锁副本，因此不会清除原文件中的已有结果。数据库表修改不会自动保存修改后的内存状态，也不会自动运行分析。

创建板带工具接收板带名、层（`A`、`B` 或 `Other`）、自动加宽开关，以及首尾连续的线段列表。每段使用已有 SAFE 点对象名，并分别指定起点左/右宽度和终点左/右宽度；宽度采用模型当前长度单位。工具先读取并保留现有 `Strip Object Connectivity` 全表，再追加新板带，避免 SAFE 的整表导入语义删除既有板带。
