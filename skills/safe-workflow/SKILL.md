---
name: safe-workflow
description: CSI SAFE 模型快查、ETABS 导入后的荷载与支承对账、转换层传力、冲切、板带与相对挠度，以及授权的 SAFE 表编辑、创建板带和副本验收。ETABS 源端取数用 etabs-workflow。
---

# SAFE 模型工作流

默认只读、离线优先。先查用户提供的导出、报告和同一 FDB、同计算状态的已有快照，核对版本、单位、工况、步骤、时间和筛选；不假定能离线直读 FDB。缺项列明范围和原因，提示核对最新修改与结果是否已保存，先问是否在线补查，不自动联机。快速预览只给已核实范围，空表不当零，样本不作全量结论。

仅明确在线、实时选集/状态或授权操作时，用 `safe_list_instances`、`safe_get_model_info` 固定 PID、完整 FDB 路径、单位和锁定状态；结果查 `safe_get_analysis_status`。已知接口直接用，按需选 `safe_list_*`、`safe_get_*`、`safe_get_selected_objects`。读表用实际表键，`safe_get_database_table` 传 `pid`、`expected_model_path`，按 `next_offset` 读至空并核对字段、`row_count`。每页重新导出，保持筛选、模型和结果不变；重复审阅复用同次完整导出。

## 按问题取证

- **导入与面荷载**：以 `etabs-workflow` 的源端清单为基准，按坐标、标高和板块范围映射。区分本层重力、上部传力及支承随动；逐板核对 `Area Load Assignments - Uniform`、荷载集及实际指派、模式、方向、单位、数值和面积。源值与推定补值分列，查总量、反力、支承位移及自重遗漏或重复。墙显示为线时查实际类型、截面、支承、刚度及荷载，不能凭外观判错。
- **设计与冲切**：分别查组合定义、显示选择与设计选用；配筋核 ULS，挠度核 SLS 与长期设置。板带、梁设计、有限元配筋先核对象与口径，不直接叠加。冲切空表查支承适用性、对象和设置，不为出数将主模型墙支承改为点支承。获准等效对照仅用独立副本，复核反力重分配；未覆盖的局部传力、构造和锚固列待核。
- **相对挠度**：固定工况/组合、方向、平面截线和跨端支座。按跨度和边界求支承基线，若采用两端位移线性插值须明示假定。分列绝对位移、支承随动与相对挠度，核短长期、开裂、徐变、收缩及限值；支座或位置改变先核可比性，缺证不判合格。

## 授权修改与验收

两项写入均在修改前**自动在原目录另存不重名的 `.fdb` 工作副本并解锁副本，只改副本，修改后不自动保存**。原模型及已有分析结果不改。先确认授权涵盖另存及解锁副本；要求原位或保持副本锁定时停止写入，给只读差异。不预先解锁原件。均传 `pid` 与当前 `expected_model_path`。

- `safe_apply_database_table_edit(confirm_apply=true)`：用读回的 `table_version`、真实编辑键和完整数据，保留非目标记录；不用截断显示表回写。检查 `applied`、`fatal_errors`、`error_messages`、`warning_messages`、`import_log`，回读对象键、组合成员及板块位置。
- `safe_create_design_strips(confirm_create=true)`：核板范围、名称、`layer`（A/B/Other）、`auto_widen`；单段或多段按起终点对象、坐标、连续性和当前长度单位核起终左右四宽。创建后逐段读表核线位、方向与宽度。
- 成功、报错或取消都先确认实际副本路径和操作状态，后续重新绑定。获准后另用 `safe_save_model` 保存修改；单独解锁用 `safe_unlock_model(confirm_unlock=true)`，重算用 `safe_run_analysis(confirm_run=true)`，均需对应授权。分别报告读回、落盘、分析状态及同工况新结果。
