---
name: etabs-workflow
description: ETABS 模型快查、离线取数与预览、整体指标、风震和组合、构件内力与设计超限、组合墙与 PROKON、分析及连接排障、授权设计和副本修改。含选中梁墙分组、阶段替换、Pier/Spandrel 标签、杆梁转墙壳连梁、合并连梁小块、插层与刚度折减、图模对照及 ETABS 到 SAFE 的源端交接。规范校审用 etabs-model-auditing，SAFE 内部操作用 safe-workflow。
---

# ETABS 模型工作流

## 先选通道和范围

1. **默认只读、离线优先。** 按指定文件或通道工作。先核实完整路径、版本、单位、工况与计算批次，直接用适用的原生离线专用工具读 EDB 和伴随文件，文本输入读 E2K/`.$et`。缺项才用同模型、同计算状态的已有快照或导出；指定历史快照只查该范围。离线不枚举实例，不自动创建快照、保存或重算。
2. **仍缺项先询问。** 列出已查来源、缺项、原因和影响，提示核对最新修改与结果是否已保存，不推断未保存。可在线补查时先询问，同意后只补缺项，不自动联机。来源冲突分列，不跨状态拼接。保留 `freshness=unknown`、实验标记和精度边界。
3. **仅明确在线、实时状态/选集或获授权操作**才用 `etabs_list_instances` 绑定现有进程；轻量查询用 `etabs_get_model_info(pid)`，多项用 `etabs_get_workflow_context(pid)`。固定 PID、实际完整路径、单位与锁定状态；无法消歧再问。选中对象用 `etabs_get_selected_objects`，冻结类型和唯一名。副本沿用当前进程，切换后重新核实身份。
4. 用当前会话可用的专用工具，已知接口直接调用。仅能力、签名或流程不明时按需查 `etabs_discover_api`、`etabs_read_workflow` 等；不把发现或读流程当作每次前置。工具未注册不代表模型没数据。以下参考只读命中章节，在线示例均受上述约束。

## 快速预览与专项分流

- 单参数、单构件、单指标只查目标与必要依赖。快速预览先给来源、范围、关键值和缺口，不跑全面校审或全量导出。用户要本地图形界面才用 `etabs_open_webapp(port=8765)`，给只读地址，不自动操作浏览器、连接 ETABS 或求解。
- “全楼、最大、包络、合规”不能用预览或截断样本作答。全量核查目标集合、方向、工况/组合、步骤和控制行；空表或缺结果不填零。工况 `status=4` 只表示分析完成，不代表设计完成、稳定或合规。

| 请求 | 先读或直接用 |
|---|---|
| 定义、属性、逐层对象、约束、已有导出与分页 | `etabs_query_offline`、`etabs_query_offline_results`；[参数、结果接口与快照](references/results.md) |
| 周期、质量参与率、基底反力、层剪力、刚度比、剪重比、位移角与位移比 | [整体指标](references/global-results.md)；`etabs_get_global_results_summary` 仅查已有导出目录。`etabs_compute_story_displacement_metrics` 为离线计算值；质量不是重量 |
| 梁柱、墙肢分肢、连梁、板带内力及已存配筋 | 优先 `etabs_export_native_*_forces`、`etabs_export_native_member_design`；[原生离线、实验恢复与指标边界](references/offline-forces-metrics.md) |
| 组合墙试算、实模排筋详图、GenCol、PMM 计算书 | [组合墙与 PROKON](references/offline-forces-metrics.md#组合墙试算与-prokon)，不代替正式设计验收 |
| 风与 0.85W、扭转、空链、E2K 组合整理、未运行影响、谱 SF 与质量源 | [风荷载和组合依赖](references/wind-and-combinations.md)、[反应谱](references/spectrum-and-codes.md)、[实测与教学案例](references/examples.md) |
| 设计状态、授权启动、超限/控制组合、实际配筋率、完整平面、墙肢抗剪高度和边约束 | [设计依赖与逐件验收](references/member-design-exceedance.md)；有上轮记录必对比，缺结果不计已消除 |
| 锁定赋 Pier/Spandrel、组管理 `etabs_edit_groups_in_copy`、阶段替换、表编辑 | [修改与读回](references/editing.md)；按阶段操作、目标截面与用途引用判断，不按组名或数量 |
| 选中框架梁转墙梁、墙壳连梁、合并小块或排查白线 | [梁转墙壳与网格、荷载、施工阶段及验收](references/beam-to-wall.md)。一跨一完整墙面，保留必要内部网格；仅赋标签不转几何 |
| 插层、厚板重叠、50% 刚度、施工阶段 | [模型变更](references/model-changes.md) |
| CON 不收敛、断接失稳、P-Delta 末态负特征值 | [施工阶段收敛](references/construction-convergence.md)、[失稳与连接](references/stability.md)、[分段复算](references/pdelta-negative-stiffness.md) |
| MCP/CLR、miOpen、路径、连接或超时 | [运行排障](references/connection-runtime.md)；先确认后台状态，不并发绕过或重复提交 |
| 梁板墙 CAD 对照、跨序与图纸数据链 | 离线几何导出与含外参叠图用 `cad-etabs-sync`；[图模对应与改图验收](references/etabs-cad.md)、[DCE/DBIM](references/dce-cad-bridge.md) |
| 转换层壳力、板带积分与交接 | 只准备 [ETABS 源端证据](references/transfer-handoff.md)，接收端转 `safe-workflow` |

全面或专项规范校审、计算书符合性、逐层 P-Delta 规范系数转 `etabs-model-auditing`。先区分求解有效性与规范结论；用户要求只审不改时标注上游异常和受影响范围。纯 CAD 翻译、E2K 到 YJK 转换不在本流程。

## 修改、分析与交付

- 遵守“以后不要解锁 ETABS 模型”。一般修改、覆盖或不备份不解除限制；不得借自动解锁、另存重开或恢复备份绕过。须用户明确变更对应约束才可解锁。授权明确的步骤直接执行，缺授权先交只读方案。写入前读[修改与读回](references/editing.md)。
- `etabs_get_design_status` 只查状态；明确授权后才按[设计启动条件](references/member-design-exceedance.md#设计状态与启动)用 `etabs_start_design`。未勾选工况本身不阻断，仍查设计依赖。无独立剪力墙启动入口，不承诺 `concrete` 产出墙设计。
- 先报结论和证据范围，分列输入、已存结果、原生恢复、计算值与报告引用；记录路径、来源、时间、单位、方向、步骤和控制位置。逐件举证，读回、保存、重开、分析及设计分别验收；旧结果不能证明修改有效。明细按需存项目文件并返回路径，不承诺未经实测的耗时。
- 操作指南英文菜单附中文解释；长 HTML 指南用电脑布局、可折叠目录与章节，验证交互和公式排版。只问填写位置不代定参数。
- 仅追溯时读[双刚度等历史经验](references/project-history.md)、[CON 连接修复案例](references/case-con-20261111.md)、[来源索引](references/history-sources.md)。历史参数、对象和授权不沿用。
