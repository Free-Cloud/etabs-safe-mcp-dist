# ETABS OAPI MCP 执行层

这是面向本机 Windows ETABS 的 STDIO MCP 服务。服务同时提供只读查询和受保护的模型写入能力。

## 2026-12-16 更新

已扩展至 **92 个 ETABS MCP 工具**与 **12 个内置中文工作流**：
- **ETABS 23.3.1 原生离线构件取数与设计包络（6 个工具，须本机相邻 `ETABS_SAFE_SlabImporter` 与 ETABS 23.3.1 DLL）**：`etabs_export_native_strip_forces`、`etabs_export_native_member_design`（柱/梁/墙肢/连梁）、`etabs_export_native_pier_leg_forces`、`etabs_export_native_column_forces`、`etabs_export_native_beam_forces`、`etabs_export_native_spandrel_forces`。
- **组合墙离线试算、PROKON 计算书与工程详图（3 个工具）**：`etabs_design_composite_pier_offline`、`etabs_generate_prokon_calcsheet`、`etabs_detail_composite_wall_offline`。
- **离线 CAD 墙柱/楼板/梁平面导出与校对（共 6 个工具 + 3 个工作流）**：在 `etabs_export_story_wall_plan` / `etabs_compare_cad_wall_plan` 基础上新增 `etabs_export_story_slab_plan`、`etabs_compare_cad_slab_plan`、`etabs_export_story_beam_plan`、`etabs_compare_cad_beam_plan` 及 `cad-slab-plan-sync` / `cad-beam-plan-sync`，并升级 XREF/XCLIP 为标准 2D 仿射矩阵与 `XClip` WCS 路径。

## 2026-12-10 更新

新增离线 CAD–ETABS 联动模块 `etabs_mcp/cad_sync.py` 与两个纯离线 MCP 工具（`csi_access=False`，不挂接 ETABS、不占互斥锁），并在 `etabs_discover_api` 中新增工作流 `cad-wall-plan-sync`；同步新增独立技能 `skills/cad-etabs-sync`：

- `etabs_export_story_wall_plan`：读取离线 `.e2k`/`.$et`（或同目录 `.edb` 对应文本），自动完成转角墙半厚合并、轴网筛选、尺寸标注、填充与构件统计表生成，调用本机 `accoreconsole.exe` 导出 AutoCAD 2013 DWG（支持通过 `ETABS_CAD_ACCORECONSOLE` 指定路径；未检测到或转换失败时自动降级输出 `.dxf`），默认写入源模型同目录。
- `etabs_compare_cad_wall_plan`：只读复制 CAD 宿主图与可达网络外部参照到纯 ASCII 临时目录，递归展开多层嵌套 `XREF` 及 `SPATIAL_FILTER`（`XCLIP`）裁剪边界，按默认 `50 mm` 容差与默认去原图云线规则逐肢比对墙肢长度/墙厚及框架柱截面，输出分层叠图 DWG/DXF、预览 PNG 与差异报告 JSON。

## 2026-12-07 更新

服务说明增加最近更新时间。`etabs-model-auditing` 技能的十板块提问、证据门槛与判定传导已同步；MCP 工具接口未变更。

## 2026-10-22 扩展

通过 MCP 工具目录查看当前注册项，通过 `etabs_discover_api` 获取工作流。新增 `wall-pier-diagnosis`，白名单可读面对象的墙肢、连梁标签和边约束存在标志。`etabs_search_api` 与 `etabs_describe_api` 读取本机接口程序集，在在线 OAPI 返回占用时仍可使用。详见 [整合说明与调用示例](UPSTREAM_EXTENSIONS.md)。

## 当前工具

- `etabs_get_drift_summary`：完整扫描当前原生输出范围，按工况/组合与方向汇总位移角绝对值极值及控制位置；只返回摘要，不将分页样本作为整体极值。
- `etabs_get_combination_audit`：读取指定组合及嵌套子项、类型、系数、叶子工况状态；报告空组合、环和未完成依赖，保留非线性组合语义。
- `etabs_get_spectrum_inputs`：读取反应谱工况实际引用的模态工况、方向、坐标系、角度、SF与谱数值；不根据名称推断规范参数，未采集项目明确列出。

- `etabs_get_workflow_context`：一次读取模型身份、单位、楼层与分析状态。
- `etabs_get_results`：按明确工况/组合获取原生周期与质量参与率、基底反力、层间位移；保存并恢复输出筛选。每数据集默认100行、上限1000行，可用offset翻页；不限制ETABS内部数组分配，沿用当前步骤/模态/组合输出模式。

### 离线只读工具（2026-09-12 起）

以下工具全部为离线只读：不挂接 ETABS、不初始化 COM、不占用 OAPI 互斥锁；返回值必须保留来源与时效标记，时效未确认时明确返回 `unknown`。

- `etabs_query_offline`：直接读取 EDB 同目录的 `.$et`、`.OUT`、`.Y$$`。先用 `catalog` 数据集发现内容，`definitions` 按关键字精确筛选；原文记录保留单位与行号，最多返回 1000 行。
- `etabs_query_offline_results`：查询已完成导出中的周期、模态、内力、位移等表。空 `table_key` 返回表目录；`filters` 为列名到精确字符串值；`metric_column` 在筛选后全表计算绝对极值并返回控制行。显示精度，历史范围。
- `etabs_read_binary_modal`：直接读取 `.Y` 中 SAPFire84 单模态段特征值并换算周期与频率，不需要 CSV 或额外进程；工况名按唯一类型 503 记录及边界读取。
- `etabs_read_binary_reactions`：从 `Y03`/`Y04` 读取明确静力工况的节点反力，返回分页、全节点分量合计及极值。**不等于**梁柱截面内力。
- `etabs_check_binary_provenance`：离线对照二进制静力/模态工况名与 LOG，记录分析完成时间及 EDB 与结果的联合指纹。日志及当前指纹不能补证分析时效，时效仍返回 `unknown`。
- `etabs_recover_binary_shell_forces`（实验性）：由二进制位移、材料、截面和几何恢复矩形壳 `F11/F22/F12`、`M11/M22/M12`、`V13/V23`；须明确静力工况及最多 100 个单元名，未知布局直接拒绝。不是已存内力记录解码。
- `etabs_recover_binary_frame_forces`（实验性）：矩形梁柱两端六分量恢复，含已识别自重和分布荷载。位移/材料/截面/荷载取自二进制，组合系数取自文本，最多 100 个明确单元。
- `etabs_calculate_offline_metrics`：从有来源、统一 kN/m 单位的楼层输入 JSON 计算上下层刚度比、剪重比和 P-Delta 系数。要求同口径静力数据、连续楼层及明确的重力定义；不自动获取输入，不作规范判断。
- `etabs_build_offline_story_metrics`：由已核验的二进制隔板位移证据、可选 `K_J` 质量证据及历史导出楼层力组装刚度比、剪重比和 P-Delta 诊断值。须明确重力工况与方向；尚非全量直接解析，不作规范判断。
- `etabs_get_global_results_summary`：优先汇总已有计算快照的周期、质量参与率、位移角、位移比、层剪力及基底反力；可选位移证据与重力工况计算刚度比、剪重比和 P-Delta。只读文件，缺项显式返回，不自动解码研究或规范判定。

配套 Skill 源码位于 `skills/etabs-workflow` 与 `skills/cad-etabs-sync`，个人安装位置为 `~/.codex/skills/` 或 `~/.gemini/config/skills/`。技能指导完整模型工作流，具体规范结论仍需项目依据。已有工具保持兼容，不自动移除或隐藏。

当前版本共 **92 个工具**（历史版本：2026-09-14 为 67 个、2026-10-22 为 73 个、2026-12-10 为 79 个）。插层、梁转墙壳、施工阶段与 SAFE 交接已补入 Skill 的操作和验证合同，并未新增相应一键修改工具；不能把流程文档当作已实现的底层能力。

- `etabs_list_instances`：列出已运行的 ETABS 实例和 PID。
- `etabs_get_model_info`：读取模型路径、锁定状态和当前单位制。
- `etabs_list_stories`：读取楼层名称、标高和层高。
- `etabs_list_load_patterns`：读取荷载模式名称。
- `etabs_list_load_cases`：读取全部分析工况名称。
- `etabs_list_load_combinations`：读取荷载组合名称。
- `etabs_get_object_statistics`：统计点、框架、面和连接对象数量。
- `etabs_get_analysis_status`：读取各分析工况状态和运行选择标志。
- `etabs_list_material_properties`：读取材料属性名称。
- `etabs_list_frame_properties`：读取框架截面属性名称。
- `etabs_list_area_properties`：读取楼板、墙等面截面属性名称。
- `etabs_list_constraints`：读取节点约束定义名称。
- `etabs_list_diaphragms`：读取刚性隔板定义名称。
- `etabs_list_area_elements`、`etabs_list_line_elements`、`etabs_list_point_elements`：读取分析单元目录；模型尚未生成分析模型时会如实返回 ETABS 错误。
- `etabs_list_functions`、`etabs_list_generalized_displacements`、`etabs_list_groups`：读取函数、广义位移和组定义。
- `etabs_list_link_properties`、`etabs_list_rebar_properties`、`etabs_list_tendon_properties`：读取连接、钢筋和预应力筋属性。
- `etabs_list_tendon_objects`、`etabs_list_grid_systems`、`etabs_list_towers`：读取预应力筋对象、轴网和塔楼。
- `etabs_list_pier_labels`、`etabs_list_spandrel_labels`：读取墙肢和连梁标签。
- `etabs_list_point_spring_properties`、`etabs_list_line_spring_properties`、`etabs_list_area_spring_properties`：读取各类弹簧属性。
- `etabs_list_story_points`、`etabs_list_story_frames`、`etabs_list_story_areas`、`etabs_list_story_links`、`etabs_list_story_tendons`：按楼层读取对象名称。
- `etabs_get_point_restraint`、`etabs_get_point_diaphragm`：读取点对象约束与隔板指定。
- `etabs_get_frame_section`、`etabs_get_frame_releases`、`etabs_get_frame_local_axes`：读取框架对象截面、端部释放和局部轴。
- `etabs_get_area_property`、`etabs_get_area_diaphragm`、`etabs_get_area_local_axes`：读取面对象截面、隔板和局部轴。
- `etabs_get_selected_objects`：读取 ETABS 界面当前选择对象。
- `etabs_list_database_tables`：列出并筛选数据库表。
- `etabs_get_database_table`：按精确表键读取并解析数据库表，最多返回 10000 行。
- `etabs_save_model`：保存当前模型或另存为工作副本。
- `etabs_unlock_model`：显式解锁模型；解锁可能清除现有分析结果。
- `etabs_apply_database_table_edit`：通过官方 DatabaseTables 接口修改模型。
- `etabs_run_analysis`：调用 ETABS 求解器运行分析。

当系统同时运行多个 ETABS 实例时，除实例列表外的工具必须传入明确的 `pid`，避免读取错误模型。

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

## 推荐写入顺序

1. 调用 `etabs_list_instances` 和 `etabs_get_model_info`，记录 PID 与完整模型路径。
2. 源模型已锁定时，表修改工具要求显式传入 `confirm_unlock_copy=true`。确认前会在另存操作前停止。
3. 从当前编辑表取得完整可编辑字段键、记录和版本。`etabs_get_database_table` 返回的是显示表，可用于查现值和比对结果。
4. 调用 `etabs_apply_database_table_edit`。工具先核验编辑字段键、表版本及记录范围，再生成不重名的工作副本。仅在指定 `confirm_unlock_copy=true` 时调用副本解锁接口。
5. 检查 `applied`、错误数量、警告数量和 `import_log`；确认成功后调用 `etabs_save_model` 保存当前工作副本。
6. 调用 `etabs_run_analysis` 时设置 `confirm_run=true`，分析完成后重新读取结果表核验。

## 安全边界

- 实时数据标记为 ETABS OAPI；显示表快照单独标记来源及提取时间，不代表当前模型。
- 多实例不自动猜测目标进程。
- 表查询校验 ETABS 返回码，并明确报告总行数、返回行数和截断状态。
- 所有写操作都必须提供与当前模型完全一致的 `expected_model_path` 和显式确认参数。
- 覆盖任何既有目标（包括当前模型原位保存）必须额外设置 `overwrite=true`。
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
- 挂接结果按 PID 缓存复用，缓存的代理跨 `CoUninitialize` 边界存活，仍不强制释放。命中时对 `SapModel` 做一次轻量探针，抛异常即重新挂接；`list_instances` 剔除已离开运行对象表的 PID。`ETABS_ATTACH_CACHE=0` 可关闭缓存。
- 修改源码后需重新加载 MCP 或重启 Codex，旧服务进程不会自动更新。

## 2026-09-12 前台响应改进

- 新增 `etabs_capture_table_snapshot` 与 `etabs_read_table_snapshot`：一次导出显示表到磁盘，随后离线分页，不重复挂接 ETABS。离线工具不占用 OAPI 互斥锁，也不初始化 COM。
- 快照保留模型路径、单位、表键和时间戳；不自动刷新，显示精度不能替代原生双精度。单个 CSV 与最终快照分别限制 256 MiB；首次导出结束后才检查容量。默认目录为 `%LOCALAPPDATA%/ETABS-MCP/snapshots`，不自动清理。
- 反射 OAPI 调用后默认间隔 10 毫秒，环境变量 `ETABS_API_IDLE_MS` 可设 0～100。间隔仅减少连续调用密度，不能抢占正在执行的长调用。
- 首次大表导出仍可能占用 ETABS 前台；原生结果分页仍重新调用 OAPI。完整位移角极值优先使用摘要工具，重复显示表浏览优先使用快照。
