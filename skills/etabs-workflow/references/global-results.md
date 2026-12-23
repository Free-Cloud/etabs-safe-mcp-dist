# 计算后整体指标

默认目标是获取可用结果，不是实现所有底层解析。只有用户明确要求开发或研究直接解码时，才进入实验路线。

## 快速预览与专项取数

先用模型及伴随文件的适用工具。位移角、最大/平均位移及位移比可用 `etabs_compute_story_displacement_metrics`，注明计算值和 Average 口径差异。`etabs_read_binary_reactions` 的弹簧与支承反力是节点级证据，不将 `raw_solver_component_sums` 当基底反力或用于剪重比。缺项查同模型同计算状态已有导出，不为预览自动采集。需要构件设计或逐站内力转[原生离线工具](offline-forces-metrics.md)。

## 已有导出目录

`etabs_get_global_results_summary(model_path, export_dir, case, direction='Y', modal_case='')` 只读已完成导出。返回周期与质量参与率预览、指定工况的位移、位移比、层间位移角、楼层底部剪力、基底反力及原生刚度表状态。极值扫描完整筛选范围，控制行保留楼层、方向和步骤；预览分页不代表全部模态，累计参与率应通过原表分页查询末阶。

需要刚度比、剪重比和 P-Delta 时，`drift_evidence` 与 `gravity_case` 必须同时提供（缺一报错），`binary_mass_evidence` 只能在已有 `drift_evidence` 时提供；位移证据的 `lateral_case` 必须等于 `case`，否则报错。未请求派生指标时 `derived_metrics.status` 为 `not_requested`。指标沿用既有计算层的联合来源校验；方向及位移证据工况必须与请求一致。原生刚度表为空时明确说明派生刚度为 V/Δu；下层/上层刚度比、V/W 与 PΔu/(Vh) 不自动等同于规范验算。

`items[].status` 有三态：`available`（有数据）、`missing_table`（未导出该表）、`empty_selection`（表为空或没有指定工况）；后两者都不等于零。累计质量参与率用 `etabs_query_offline_results(model_path, export_dir, table_key='Modal Participating Mass Ratios')` 按 `next_offset` 翻到末阶，不要用 `preview`。获准在线补查后只提取缺失表和目标工况，避免反复全量导出造成前台忙碌。已有快照不应触发挂接进程或重新分析。

离线先核对模型及伴随文件的归属和适用范围，用 `etabs_read_binary_modal`、`etabs_read_binary_reactions`、`etabs_read_binary_displacements` 读取支持的模态、反力与原生逐节点位移项（节点位移是求解器原始六分量，不是楼层位移角/位移比，不得按层汇总冒充原生层指标，缺项仍按导出补充）。缺项再用同模型同计算状态的导出补充；用户指定历史快照时只查该快照。`etabs_get_global_results_summary` 必须有现成 `export_dir`。离线缺项时说明范围，提示核对模型及结果是否已保存；若在线可查，询问是否在线补查，不自动联机。仅在用户指定或同意在线查询后，先用 `etabs_list_instances`、`etabs_get_workflow_context` 核对实例，再用 `etabs_get_results`、`etabs_get_drift_summary` 分项读取。

## 交付案例

“获取当前模型整体指标”：先确认模型与现有快照范围，返回主要数值、控制楼层、工况、单位和来源，再保存逐层明细。已有导出只含一个风工况和一个组合时，明确不是全部工况包络；不替用户选择未确认的设计重力组合。

不要将过去样本的路径、工况名、42 层覆盖或 70 阶数量固定用于新模型。刚性中心位移候选需隔板范围证据；半刚性层不能按刚体中心自动计算，不跨缺失楼层。显示精度与结果时效状态必须保留。

新增 MCP 工具注册需要服务器重新加载；源码与安装 Skill 同步不代表已经运行的会话自动热加载。重新连接后使用工具列表确认可见性。
