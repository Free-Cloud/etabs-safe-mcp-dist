# 离线查询、快照与在线结果

## 模型身份与输入审查 <!-- workflow:model-audit -->

- `etabs_query_offline`：核实模型、单位和计算批次，只查目标输入及必要依赖，缺项先核对已有快照。以下联机步骤按需且须获准。
- `etabs_list_instances`：选定现有 PID，不猜测多实例的活动模型。
- `etabs_get_workflow_context`：记录完整模型路径、单位、锁定及工况状态。
- `etabs_get_selected_objects`：仅限定选集时重读对象类型及唯一名。涉及分组时查实际施工阶段操作。
- `etabs_search_api`：仅专用工具不足且接口不明时查属性，用 etabs_describe_api 核对参数和 callable。
- `etabs_call_api_batch`：按精确 PID 和 expected_model_path 批量只读，逐项检查返回码、ok 和截断。

## 离线参数与目录

默认离线查询，不枚举进程。同模型、同计算状态的已有快照仍不能补齐时，提示核对保存并先问是否联机。文本目录由 `etabs_query_offline(model_path, dataset='catalog')` 发现：`definitions` 查询文本参数（自动排除 LOG 段落，`keyword` 为精确全词匹配、不分大小写，不是子串），`constraints`、`joint_dofs`、`constraint_dofs` 查询 OUT，`result_index` 查询 Y$$。`catalog` 的 `binary_results` 明示二进制字段尚未作为通用查询开放，二进制走下方离线工具。保留行号、原文及来源哈希；记录条数不等于对象数量。`source_older_than_edb` 为假也不能证明文件配套。

离线目录：用 `etabs_query_offline` 查询 `stories`、`load_patterns`、`load_cases`、`load_combinations`、`material_properties`、`frame_properties`、`area_properties`、`diaphragms`、`functions`、`link_properties`、`rebar_properties`、`tendon_properties`。`groups`、`grid_systems`、`pier_labels`、`spandrel_labels` 返回 `catalog/count/items`；核对 `rows[].origin`，轴线或构件赋值只能证明引用，不能证明未使用的标签不存在。`keyword` 按完整名称筛选；按 `next_offset` 翻页核对来源哈希。`missing_data` 是未识别定义，`empty_selection` 是名称未匹配。楼层含基底，按名称对照，先核实 `length_unit`，不可直接按数组位置或未知单位比数值。

目录对照：保留原始 `count`，`comparison.comparable_count` 对分组排除内置 All，对荷载模式和工况单列 `~` 前缀候选项（不据此断定来源）。`including_builtin_count` 包括内置组，`builtin_origin=etabs_default` 表示规则补充，不代表文本记录。比较仍需逐名核对。

逐层查询：`etabs_query_offline` 的 `story_points`、`story_frames`、`story_areas` 必须指定 `story`，可用 `keyword` 精确筛选标签。仅统计显式赋值，`items` 为层内标签，不可用作在线唯一名。`rows` 保留赋值行号，`ang` 仅为文本角度，非完整局部轴；未列出的属性不能推断为默认值。`unparsed_fields` 表示存在未解析字段。`nodes` 为连接顺序及原单位平面坐标，`connection_tail` 保留跨层等尾部词元，不推算 Z。节点 `restraints` 仅按显式 UX/UY/UZ/RX/RY/RZ 列表解析，不代表已核实局部轴；显式 RELEASE 按 P/V2/V3/T/M2/M3 顺序读取两端释放，核对 `assignment_evidence` 原文，不推断部分刚度。

组合另见[组合定义与依赖](wind-and-combinations.md)。

## 已有导出与通道对照

已有完整导出目录时，调用 `etabs_query_offline_results(model_path, export_dir)` 发现实际表键，再指定 `table_key` 查询周期、质量参与率、楼层/构件内力和位移指标表。`filters` 按真实列名精确筛选，`metric_column` 扫描筛选后全表计算绝对极值并返回控制行，不受返回分页影响；`filters` 或 `metric_column` 引用不存在的列名、指标列含空值或非数值时直接报错，先用返回的 `columns` 确认列名。此接口读取历史显示表，不能称为直接二进制解码；缺少导出或所需工况时明确报告缺失，不能从其他工况代替。规范指标不得只凭通用极值判断合格。

**双通道对齐**：按用户指定通道和文件取数。除实时会话状态和写操作外，离线以覆盖在线只读查询为目标，不代表已全部支持。同项查询按相同字段结构、单位、坐标系、正负号、工况、方向、步骤、筛选和计算口径交付，保留原始精度和来源。缺项说明原因，不填零；来源冲突分列，不混算。新增在线查询时同步评估离线支持，复用计算逻辑；验收用同一模型、同一计算状态的在线结果逐项核对对象、控制行和数值，记录精度容差及未覆盖项。

## 在线原生结果

仅在明确请求在线或同意补查时进入。在线任务先调用 `etabs_list_instances`。只查单位、路径或锁定状态等单个轻量参数时直接用 `etabs_get_model_info(pid)`，不必跑完整流程；涉及楼层、工况或结果核查时用 `etabs_get_workflow_context(pid)` 一次取得路径、单位、锁定状态、楼层、分析状态及 `result_kinds`。多个实例无法由项目路径消歧时再询问用户，后续固定 PID。旧服务没有新工具时需重新加载 MCP；不要将工具不可用解释为模型无结果。

`etabs_get_results(kind, cases, expected_model_path, combinations=[], max_rows=100, offset=0, pid=...)`

| kind | 返回数据集 |
|---|---|
| modal | ModalPeriod、ModalParticipatingMassRatios |
| base_reactions | BaseReact，包含 GX/GY/GZ 原生力矩参考点 |
| story_drifts | StoryDrifts |

示例（路径、PID 和工况均须替换为刚读取的实际值）：

```json
{"kind":"modal","cases":["Modal"],"expected_model_path":"G:\\项目\\模型.edb","pid":1234,"max_rows":10,"offset":0}
```

单次 `cases` 与 `combinations` 合计最多 20 个且名称不得重复，`max_rows` 为 1 到 1000。必须指定工况或组合，不支持隐式读取全部。每数据集提供 `row_count`、`returned_row_count`、`truncated`、`next_offset`。分页会重新调用 OAPI；跨页要求模型、单位与输出选项保持不变，不能视为持久快照。模型未锁定时本接口直接报错，不返回空表。

接口先保存所有工况与组合的原生输出选中状态，临时设置目标筛选，成功或失败都逐项恢复并核验，成功时返回 `selection_restored=true`。恢复失败会直接抛出异常而不是返回 `false`，此时立即停止后续筛选操作并向用户报告；错误不能被空结果替代。工具有临时状态写入，因此 MCP 注解并非纯只读。

接口不修改数据库显示表的工况选择，也不修改模态范围、时程步或组合输出模式。返回的是当前这些选项下的结果，不是全部模态、全部步的保证。表格与原生接口结果行数可因这些选项不同而不同。

原生结果保留双精度数值；显示 CSV 可能按界面格式舍入。比较时先匹配工况、StepType、StepNum，以及楼层/方向等对象键；以显示末位半单位作为舍入容差。先统一单位与坐标系。基底力矩比较需统一参考点：`M_new = M_old - (r_new - r_old) × F`，不能只比同名力矩列。

第一阶不自动等于第一平动模态；结合质量参与率识别方向。质量参与率、位移比的规范限值需从项目规范获取，不在本技能中预置。

在线模式下，楼层内力、节点反力、墙肢与楼板结果仍通过 `etabs_list_database_tables(contains=...)` 和 `etabs_get_database_table` 按真实表键读取；该显示表接口目前不接受显式工况参数，必须记录当前筛选已知/未知的状态，不能宣称原生结果工具的临时选择同步影响了显示表。若在 ETABS 23.3.1 环境下走纯离线原生取数（本机相邻存在 `ETABS_SAFE_SlabImporter`），可使用 `etabs_export_native_strip_forces`、`etabs_export_native_member_design`、`etabs_export_native_pier_leg_forces`、`etabs_export_native_column_forces`、`etabs_export_native_beam_forces`、`etabs_export_native_spandrel_forces` 直接按显式工况或原生组合导出，均报告 `freshness=unknown`。

需要完整位移角极值时，改用 `etabs_get_drift_summary`，不必反复分页。需要组合依赖及谱工况实际调用关系时，分别使用 `etabs_get_combination_audit` 和 `etabs_get_spectrum_inputs`；详见对应主题参考。

## 显示表快照

### 显示表一次采集与离线翻页 <!-- workflow:table-snapshot -->

- `etabs_list_database_tables`：已有同状态快照直接离线读；仅获准新采集时确认 PID、路径、精确表键及显示筛选。
- `etabs_capture_table_snapshot`：指定 table_key、expected_model_path、pid 和可选 group_name；沿用当前显示筛选，不切换工况。首次导出占用 ETABS，写本地 SQLite。
- `etabs_read_table_snapshot`：凭同一 snapshot_id 按 next_offset 离线翻页，核对来源、单位、时间戳、筛选和总行数。模型、结果或选集改变后先核实适用范围，未经授权不重采。

采集工具标注为非只读，导出前后校验模型路径、单位与锁定状态，变化则拒绝发布快照。读取时 `snapshot_id` 只接受采集返回的 32 位十六进制标识，不能传路径。默认每页 100 行，最多 1000 行，不等待 OAPI 互斥锁。`live_model_checked=false` 表示未检查当前模型，不是提取失败。

首次导出仍是同步 OAPI 操作，可能使 ETABS 前台暂时无法操作。不要因短时无响应重复提交，也不要宣称异步 MCP 已让 ETABS 本身完全非阻塞。原生 `etabs_get_results` 分页仍会重新获取数组；需要原生精度时，优先少量明确工况或完整摘要。

快照使用显示 CSV，可能舍入；存储位置由返回的 `snapshot_path` 给出，默认在 `%LOCALAPPDATA%/ETABS-MCP/snapshots`。CSV 与最终数据库分别检查 256 MiB 上限，但检查发生在导出后，不能限制 ETABS 内部导出内存。快照不会自动清理，完成使用后可删除明确对应的快照文件。

服务默认在反射 OAPI 调用结束后留出 10 毫秒间隔，可用 `ETABS_API_IDLE_MS` 设置 0～100。此间隔不能中断单次长调用，增加间隔也不保证解决长导出卡顿。

## 离线解析 SAPFire 结果文件（实验能力）

周期、工况证据、矩形壳八分量恢复及专用楼层指标的当前工具路由见 [离线内力与指标](offline-forces-metrics.md)。周期现可从 `.Y` 特征值直接计算；下文关于 `.Y06` 的限制只针对该文件，不表示周期仍只能查显示表。

当 ETABS 前台正在计算或 OAPI 导出会长时间占用界面时，可对已保存模型目录中的结果文件做离线读取。当前已在一个 SAPFire 结果数据库版本 84 模型上逐值验证以下链路：`4.Y$$` 是结果文件索引，`4.Y` 保存工况描述和 `.Y00` 字节区间，`4.Y_` 保存求解器节点目录，`4.Y00` 保存静力/模态结果，`4.Y05` 保存模态的节点优先排列。

`.Y00` 的已验证寻址为：

`字节位置 = 工况块起点 + 节点零基序号 × 48 + 分量零基序号 × 8`

每个节点有六个小端双精度分量 `Ux、Uy、Uz、Rx、Ry、Rz`。解析器必须先检查版本、节点数、块大小、描述符边界、节点名称/坐标集合和源文件在运行期间的哈希；任何一项不一致都应失败，不能返回空结果伪装成功。

历史单模型验证样本（非当前模型状态）：曾在 161,263 个节点、103 个 `.Y00` 数据块、70 个模态块的 SAPFire84 样本上完成对照；`WY_0.85` 全节点 6 分量与已有导出表在显示精度内一致，`CB1` 按 `.$et` 中的线性组合定义重算并通过显示舍入区间核验；`.Y00` 与 `.Y05` 的 70 个模态块逐值转置相等。`.Y06` 还可在该样本布局中直接读取 70 阶 × 6 个模态参与系数，并与 `Modal Participation Factors` 表的显示舍入区间对照。周期、频率、圆频率和特征值目前以 `Modal Periods And Frequencies` 表为可靠对照源，尚未建立 `.Y06` 周期字段的跨版本直接寻址。`CB1` 是文本定义重算值，不能表述为独立存储的原生组合块。

这条离线链路不连接 ETABS，因此不会锁住前台；代价是它只覆盖已识别的文件布局。当前不能据此宣称支持其他 ETABS 版本、非线性/多步工况、全部反应谱组合或完整单位元数据。节点位移已解码不等于已经复现 ETABS 的层间位移角控制点算法；层间位移角仍应使用 `Story Drifts` 表或经过独立验证的控制点重建。

`etabs_read_binary_displacements(model_path, case='', node='', offset=0, max_rows=100, nonzero_only=false, envelope_only=false)` 现以纯标准库直读 `.Y/.Y_`.Y00/.Y0B：返回指定非内部静力工况的逐节点六分量原生位移（求解器原始单位、时效 unknown），支持精确节点名筛选、分页与极值摘要；`etabs_read_binary_results` 的 `displacements` 字段同步提供该结果（可传 `node`、`offset`、`max_rows`、`displacement_case`、`nonzero_only`）。这是原始记录，不是层间位移角、位移比或构件内力，不得再自算冒充原生指标。

`etabs_compute_story_displacement_metrics(model_path, case='', direction='Y')` 由离线原生节点位移（`.Y/.Y_/.Y00`）与 `.$et` 楼层定义计算各层最大层间位移角、最大/平均绝对位移及位移比，明确标注 `source=offline-computed-from-native-node-displacements` 的计算值，不冒充 ETABS 已存结果表。位移角已与在线 Story Drifts 167 行控制点验证一致；位移比 Average 口径与在线表可能略不同，仅作参考。

## 模态与反力边界

`etabs_read_binary_modal` 仅适用于已验证的 SAPFire84 单模态段。周期接口保留二进制工况原始大小写。`reference_evidence` 对照 EDB 和结果文件指纹，状态为 `unchanged_since_reference`（四个文件全部匹配）、`changed` 或 `unknown`；`unchanged_since_reference` 只说明相对参考未改变。`numerator_mode` 和 `denominator_mode` 计算指定振型周期比，不自动识别扭转/平动。Y04 必须读取自身描述符，不能直接套用 Y00 布局。

`etabs_read_binary_reactions` 可探索静力工况 Y03 弹簧反力与 Y04 支承反力相加的六分量；出现 `partial_match_extra_solver_nodes` 时须如实报告未归属的求解器节点。禁止把 `raw_solver_component_sums` 当作基底反力或直接用于剪重比。节点反力不等于梁柱截面内力，后者仍需独立对象、站点和坐标系映射。
