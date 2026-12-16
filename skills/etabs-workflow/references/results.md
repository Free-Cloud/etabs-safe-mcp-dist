# 原生结果接口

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

## 减少前台占用：显示表快照

1. 从当前实例读取路径、PID，并查询实际表键。先缩小对象组及显示输出范围；本工具沿用当前显示筛选，不会替用户切换工况。
2. 调用 `etabs_capture_table_snapshot(table_key, expected_model_path, group_name='', pid=...)`。该工具写本地 SQLite，MCP 标注为非只读。导出前后各校验一次模型路径、单位与锁定状态，变化则拒绝发布快照。只在创建阶段连接 ETABS，返回快照标识、来源模型、单位、表头、总行数和时间戳。
3. 后续调用 `etabs_read_table_snapshot(snapshot_id, offset=0, max_rows=100)`，按 `next_offset` 翻页。`snapshot_id` 必须是创建工具返回的 32 位十六进制标识，不能传路径。每次最多 1000 行，完全读取本地文件；即使 OAPI 正忙，也不等待其互斥锁。
4. 模型或分析结果改变后，明确创建新快照。旧快照的 `live_model_checked=false` 表示未检查当前模型，不是提取失败。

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
