# ETABS OAPI MCP 执行层

这是面向本机 Windows ETABS 的 STDIO MCP 服务。服务同时提供只读查询和受保护的模型写入能力。

## 使用入口

工程工作流和注意事项只在 Skill 中维护。通用规则见 [etabs-workflow/SKILL.md](../skills/etabs-workflow/SKILL.md)，13 条流程正文见 [ETABS 参考资料](../skills/etabs-workflow/references/)和 [CAD 参考资料](../skills/cad-etabs-sync/references/)。结构与防火规范校审见 [etabs-model-auditing](../skills/etabs-model-auditing/SKILL.md)。

MCP 负责工具执行与强制保护，工具及参数以 `tools/list` 为准。`etabs_discover_api` 和 `etabs_read_workflow` 保留原接口，供查看器等客户端只读访问与 `etabs_mcp/` 同级的 `skills/`。使用 Skill 无需先调用这两个工具。

## 当前工具清单（105 个工具）

### 一、在线通道工具（70 个，串行线程 + 命名互斥锁）

1. **实例、模型身份与状态（7 个）**：`etabs_list_instances`、`etabs_get_model_info`、`etabs_get_workflow_context`、`etabs_list_stories`、`etabs_get_object_statistics`、`etabs_get_analysis_status`、`etabs_get_selected_objects`。
2. **定义目录（22 个）**：`etabs_list_load_patterns`、`etabs_list_load_cases`、`etabs_list_load_combinations`、`etabs_list_material_properties`、`etabs_list_frame_properties`、`etabs_list_area_properties`、`etabs_list_constraints`、`etabs_list_diaphragms`、`etabs_list_functions`、`etabs_list_generalized_displacements`、`etabs_list_groups`、`etabs_list_link_properties`、`etabs_list_rebar_properties`、`etabs_list_tendon_properties`、`etabs_list_tendon_objects`、`etabs_list_grid_systems`、`etabs_list_towers`、`etabs_list_pier_labels`、`etabs_list_spandrel_labels`、`etabs_list_point_spring_properties`、`etabs_list_line_spring_properties`、`etabs_list_area_spring_properties`。
3. **分析单元（3 个）**：`etabs_list_area_elements`、`etabs_list_line_elements`、`etabs_list_point_elements`（未生成分析模型时如实返回 ETABS 错误）。
4. **楼层对象（5 个）**：`etabs_list_story_points`、`etabs_list_story_frames`、`etabs_list_story_areas`、`etabs_list_story_links`、`etabs_list_story_tendons`。
5. **对象属性（8 个）**：`etabs_get_point_restraint`、`etabs_get_point_diaphragm`、`etabs_get_frame_section`、`etabs_get_frame_releases`、`etabs_get_frame_local_axes`、`etabs_get_area_property`、`etabs_get_area_diaphragm`、`etabs_get_area_local_axes`。
6. **数据库表读取与存快照（3 个）**：
   - `etabs_list_database_tables`：列出并筛选数据库表键。
   - `etabs_get_database_table`：按精确表键读取并解析数据库表，单次最多返回 10000 行。
   - `etabs_capture_table_snapshot`：一次导出显示表至本地 SQLite 快照（单表 ≤256 MiB），供后续离线翻页。
7. **分析结果与核查（4 个）**：
   - `etabs_get_results`：按明确工况/组合读取原生周期与质量参与率、基底反力、层间位移（单次上限 1000 行，临时筛选自动恢复）。
   - `etabs_get_drift_summary`：全量扫描当前原生输出范围，按方向汇总位移角绝对值极值及控制位置。
   - `etabs_get_combination_audit`：穿透组合嵌套依赖、系数与叶子工况状态，报告空组合、环和未完成依赖。
   - `etabs_get_spectrum_inputs`：读取反应谱工况实际引用的模态工况、方向、角度、SF 与谱曲线数值。
8. **只读接口调用（2 个）**：
   - `etabs_call_api` / `etabs_call_api_batch`：通过精确白名单只读调用 OAPI（批量支持 1～20 项，非零返回码停止，数组统一分页）。
9. **受控修改与求解（8 个）**：
   - `etabs_apply_database_table_edit`（强制另存 `_修改副本`）、`etabs_assign_locked_labels`（锁定模型指定 Pier/Spandrel 并支持回滚）、`etabs_delete_frame_in_copy`、`etabs_set_run_case_flags`、`etabs_unlock_model`、`etabs_save_model`、`etabs_run_analysis`。
   - `etabs_edit_groups_in_copy(expected_model_path, pid, create_groups, delete_groups, additions, removals, confirm_edit=true)`：在副本中建组、删组、添加或移除成员。一次可处理多组，不限组数。`create_groups` / `delete_groups` 传组名列表；`additions` / `removals` 每项指定 `object_type`、`object_name`（唯一名）和 `group`。删组会移除成员关系，不删除构件、不改写工况引用。工具不解锁、不求解，回读后保存副本。
- **受控建模（6 个）**：`etabs_launch_instance`（启动隔离实例并核对进程归属）、`etabs_new_blank_model`（仅限本次启动的空白实例，`InitializeNewModel` + `NewBlank` + `File.Save`）、`etabs_add_point`（`PointObj.AddCartesian`）、`etabs_add_frame_by_coord`（`FrameObj.AddByCoord`）、`etabs_add_frame_by_point`（`FrameObj.AddByPoint`）、`etabs_set_stories`（`Story.SetStories_2`）。均为严格受控子集：显式确认参数、拒绝锁定模型、写后回读核对，不是通用 OAPI 写通道。
- **设计状态与执行（2 个）**：`etabs_get_design_status` 只读汇总工况、结果可用性与钢/混凝土设计规范。`etabs_start_design` 支持 `steel`、`concrete`、`concrete_slab`、`composite_beam`、`composite_column`，需 `confirm_design=true`，不改变规范或组合、不自动保存。没有独立剪力墙设计启动工具。
  - 分析状态预检：仅启用或运行标志未知的未完成工况（状态非 4）会阻止启动；明确停用的工况不因未完成而一概阻止。

### 二、离线通道工具（35 个，`csi_access=False`，不挂接 ETABS、不占互斥锁）

1. **文本、二进制与整体指标（14 个）**：
   - `etabs_query_offline`：直读 `.$et` / `.e2k` / `.OUT` / `.Y$$`（含 `catalog` / `definitions` / `combinations` / `combination_dependencies`）。可用 `load_case_details` / `function_details` 按名称取工况与函数的完整明细。
   - `etabs_query_offline_results`：离线查询历史导出目录中的表，支持精确 `filters`、`metric_column` 极值扫描与分组包络。
   - `etabs_read_binary_modal` / `etabs_read_binary_reactions` / `etabs_check_binary_provenance`：直读 `.Y` 模态特征值、`Y03/Y04` 节点反力及 LOG 工况溯源。
   - `etabs_read_binary_displacements`：直读 `.Y/.Y_/.Y00` 已存静力工况的原生逐节点位移六分量（求解器原始单位），支持分页、精确节点名筛选、`nonzero_only` 与 `envelope_only` 极值；不做楼层指标派生。
   - `etabs_compute_story_displacement_metrics`：由离线原生节点位移与 `.$et` 楼层定义计算各层最大层间位移角、最大/平均位移和位移比；明确标注为计算值，非 ETABS 已存表。
   - `etabs_read_binary_results`：一次汇总 EDB 同目录 `.Y` 系列已存结果——伴随文件、模态周期与频率、前三个振型周期比（可另指定两个振型序号）、静力工况名、指定工况节点反力与原生逐节点位移（可选 `node`、`offset`、`max_rows`、`displacement_case`、`nonzero_only`）；指定工况不存在时报告缺失，不自动替换。便携网页的“计算结果”直接引用本工具，聚合逻辑在 MCP 层维护。
   - `etabs_read_binary_beam_design`：纯标准库能力探针，仅支持 ETABS 23.3.1 EDB。核对 EDB 与同目录 `.$et` 楼层，统计 Frame 与梁设计包络（`ConcreteEnvelopeData v12`）出现次数，返回两文件指纹；**字段对齐未通过往返验证，存在梁包络时恒返回 `loaded=false`、`rows=[]`、`error_code=layout_unverified`**，不输出内力或配筋、不加载 DLL、不读 CSV；仅确无梁包络时 `status=empty`。无法识别的框架布局报 `frames_unrecognized`，不据此判断“没有梁包络”。
   - `etabs_recover_binary_shell_forces` / `etabs_recover_binary_frame_forces`（实验性）：由二进制位移恢复矩形壳八分量或矩形梁柱两端力。
   - `etabs_calculate_offline_metrics` / `etabs_build_offline_story_metrics` / `etabs_get_global_results_summary`：离线汇总整体指标与刚度比/剪重比/P-Δ 诊断值。
2. **ETABS 23.3.1 原生离线构件取数与设计包络（6 个，须本机相邻 `ETABS_SAFE_SlabImporter` 与 ETABS 23.3.1 DLL）**：
   - `etabs_export_native_strip_forces`：离线原生板带内力与 1000 mm 包络导出。
   - `etabs_export_native_member_design`：离线解析 EDB 已存柱/梁/墙肢/连梁设计包络 ZIP（未完成构件不输出零配筋）。
   - `etabs_export_native_pier_leg_forces`：组合墙分肢（可选同步输出整墙 `whole_pier_csv`）顶底六分量内力批量导出（支持 `@all` 与 `apply_llrf`）。
   - `etabs_export_native_column_forces` / `etabs_export_native_beam_forces`：柱/梁全段 `RD=0, 0.5, 1` 六分量内力批量导出（含逐站线性插值坐标与显式 `apply_llrf`）。
   - `etabs_export_native_spandrel_forces`：水平壳/杆/混合连梁左右端六分量内力导出（支持 `apply_llrf`）。
3. **组合墙闭环试配、PROKON 计算书与工程详图（3 个）**：
   - `etabs_design_composite_pier_offline`：TCVN 5574:2018 分肢试算、原生对照与 PROKON `.C13` 导出（`compact` / `legacy`）。
   - `etabs_generate_prokon_calcsheet`：基于 `.C13` 离线执行 TCVN/EC2 双口径斜中性轴解析多边形 PMM 验算并输出 Word 计算书与交互曲线图。
   - `etabs_detail_composite_wall_offline`：组合墙实模试配排筋、TCVN 9386:2012 边缘约束筛查、全同端精确 PMM 闭环与 DXF R2010 工程详图生成。
4. **离线 CAD 墙/板/梁平面导出与校对（6 个）**：
   - `etabs_export_story_wall_plan` / `etabs_compare_cad_wall_plan`、`etabs_export_story_slab_plan` / `etabs_compare_cad_slab_plan`、`etabs_export_story_beam_plan` / `etabs_compare_cad_beam_plan`（2D 仿射矩阵 + `XClip` WCS 路径、默认去云线、无 `accoreconsole.exe` 自动降级 DXF）。
   - CAD 输出拒绝覆盖已有文件，包括降级的 DXF 和配套报告。
5. **快照、查看器与接口目录查询（6 个）**：
   - `etabs_read_table_snapshot`：离线翻页读取本地 SQLite 快照。
   - `etabs_discover_api` / `etabs_read_workflow`：只读兼容接口，分别列出配套 Skill 的流程目录和按标识读取正文。
   - `etabs_open_webapp`：启动或复用本机 127.0.0.1 只读网页查看器并返回地址；不连接 ETABS、不修改模型。
   - `etabs_search_api` / `etabs_describe_api`：反射本机 ETABS DLL 查询方法签名、枚举与只读白名单标记。

## 环境要求

1. Windows 上已安装 ETABS，并已打开目标模型。
2. Python 与 ETABS 的位数一致。
3. 安装依赖：

   ```powershell
   python -m pip install -r etabs_mcp\requirements.txt
   ```

服务会自动查找常见的 ETABS 18～25 安装路径。非标准安装位置可设置：

```powershell
$env:ETABS_INSTALL_DIR = "G:\Program Files\Computers and Structures\ETABS 23"
```

## 启动

```powershell
python -m etabs_mcp.server
```

客户端绑定及重载见[仓库入口](../README.md)。`python -m etabs_mcp.server` 需要从当前仓库导入模块。用目标客户端的实际注册与工具返回验证加载来源。

## 安全边界

- 源模型已锁定时，`etabs_apply_database_table_edit` 未收到 `confirm_unlock_copy=true` 会在另存前停止；确认后仅解锁副本。`etabs_run_analysis` 另需 `confirm_run=true`。
- 实时数据标记为 ETABS OAPI；显示表快照单独标记来源及提取时间，不代表当前模型。
- 多实例时，除实例列表外的在线工具要求明确的 `pid`，不自动猜测目标进程。
- 表查询校验 ETABS 返回码，并明确报告总行数、返回行数和截断状态。
- 所有写操作都必须提供与当前模型完全一致的 `expected_model_path` 和显式确认参数。
- `etabs_save_model` 覆盖既有模型文件（含原位保存）必须额外设置 `overwrite=true`。此授权不适用于 CAD 输出。
- 数据库表修改前强制在原模型目录自动另存工作副本；文件名依次采用 `_修改副本`、`_修改副本_2` 等后缀避开同名文件。
- 若另存成功但表修改失败，ETABS 会停留在工作副本，错误信息会明确返回该副本路径；原模型不受影响。
- 数据库表修改不会自动保存，也不会自动运行分析。
- 数据库表编辑必须使用读取目标表时返回的 `table_version`，并完整保留 ETABS 导入诊断日志。

## 2026-09-11 可靠性修复

- 显示表使用临时 CSV 文件导出并逐行解析，仅保留 `max_rows` 行，仍报告完整行数；解析完成或失败均清理临时文件。ETABS 内部导出阶段的内存仍由 ETABS 管理。
- CSV 重复表头、缺失字段、多余字段或引号格式错误会明确失败，避免静默丢失数据。
- 编辑必须使用官方可导入字段键；显示列名不一定等于编辑键。表版本不匹配、缺少完整编辑字段、记录数量少于原表时均拒绝写入。记录数量检查不能证明对象标识完全一致，调用方仍须保留原记录身份。
- 不再提前解锁原模型，另存失败不会进入解锁或编辑阶段。
- OAPI 在专用串行线程执行，同一软件的升级版 MCP 服务之间采用 Windows 命名互斥锁。未升级的旧进程、用户界面及其他脚本不受此锁约束。
- 客户端取消或超时仅停止等待，不会自动终止 ETABS 求解；后台操作未完成时拒绝重复提交。
- COM 初始化和回收在工作线程中配对执行；只回收不可达代理，不强制释放共享对象。桌面句柄在需要切换时成对管理。
- 默认不缓存挂接结果。显式设置 `ETABS_ATTACH_CACHE=1` 时按 PID 复用，缓存的代理跨 `CoUninitialize` 边界存活。命中时对 `SapModel` 做一次轻量探针，抛异常即重新挂接；`list_instances` 剔除已离开运行对象表的 PID。`ETABS_ATTACH_CACHE=0` 可关闭缓存。
- 修改源码后需重新加载 MCP 或重启 Codex，旧服务进程不会自动更新。

## 2026-09-12 前台响应改进

- 新增 `etabs_capture_table_snapshot` 与 `etabs_read_table_snapshot`：一次导出显示表到磁盘，随后离线分页，不重复挂接 ETABS。离线工具不占用 OAPI 互斥锁，也不初始化 COM。
- 快照保留模型路径、单位、表键和时间戳；不自动刷新，显示精度不能替代原生双精度。单个 CSV 与最终快照分别限制 256 MiB；首次导出结束后才检查容量。默认目录为 `%LOCALAPPDATA%/ETABS-MCP/snapshots`，不自动清理。
- 反射 OAPI 调用后默认间隔 10 毫秒，环境变量 `ETABS_API_IDLE_MS` 可设 0～100。间隔仅减少连续调用密度，不能抢占正在执行的长调用。
- 首次大表导出仍可能占用 ETABS 前台；原生结果分页仍重新调用 OAPI。完整位移角极值优先使用摘要工具，重复显示表浏览优先使用快照。
