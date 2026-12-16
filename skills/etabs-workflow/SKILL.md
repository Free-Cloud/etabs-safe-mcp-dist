---
name: etabs-workflow
description: 用于 ETABS 在线与离线只读操作、数据提取、求解与连接排障及已授权副本修改验证：涵盖单参数与输入查询、整体指标（周期、质量参与率、位移角、层剪力、基底反力、刚度比、剪重比与 W/0.85W 对照）、导出表快照与离线文件查询、反应谱与组合依赖核对、梁柱墙肢与连梁超限及实际配筋率与控制组合与逐层平面定位、有上轮超限记录时的前后对比、单个墙肢抗剪设计高度与边约束诊断、锁定模型指定 Pier/Spandrel 标签、选中梁墙分组与阶段替换截面、未运行工况影响、P-Delta 负特征值定位与分段复算、失稳与施工阶段不收敛排查、插层与梁转墙壳与刚度折减等副本修改验证、MCP/CLR/miOpen 连接排障，以及 ETABS 与 CAD 梁板墙图纸对应、截面差异、楼层几何数据提取、DCE/DBIM 内力至出图链路排查和 ETABS 到 SAFE 交接取数。不负责全面或专项规范校审、计算书符合性判定与逐层 P-Delta 规范系数校核（改用 etabs-model-auditing），不负责 SAFE 内部操作（改用 safe-workflow）、纯 CAD 翻译或 E2K 到 YJK 转换。
---

# ETABS 模型工作流

更新时间：2026-12-16。

使用当前会话实际列出的 ETABS MCP。服务名随客户端注册而异。先确认目标模型，再按任务读取必要证据。报告本轮数据实际来自 MCP 在线读取、已导出文件、软件界面或其他脚本。工具目录可见只证明已注册，调用成功后再标注读取来源。

默认只读，遵守用户已明确的“以后不要解锁 ETABS 模型”。一般修改授权、允许覆盖或“不备份”都不自动撤销这条约束；不得通过自动解锁的表编辑、保存重开或恢复备份绕过。只有当前用户明确变更该约束后，才可进入需要解锁的流程。锁定状态、对象读回、保存状态与分析状态分别核实。

读取 MCP 工作流用 `etabs_read_workflow(name='…')`；先用 `etabs_discover_api()` 确认当前已注册的精确工作流名（共 12 个：`locked-labels`、`stage-group-audit`、`unrun-case-impact`、`wall-pier-diagnosis`、`model-audit`、`modal-report`、`story-drift`、`spectrum-audit`、`table-snapshot`、`cad-wall-plan-sync`、`cad-slab-plan-sync`、`cad-beam-plan-sync`）。返回的 `rules` 是 MCP 层强制的保护规则，与本技能约束一致。

锁定模型修改 Pier 或 Spandrel 时，读取工作流 `locked-labels`，用 `etabs_assign_locked_labels` 预览、写入及原位保存。保存后回报同名 `.$et` 或连接中断时先只读核验，避免再次保存或重开。详见 [写入核验](references/editing.md)。

## 入口与任务选择

荷载组合离线取数：先查 `etabs_query_offline(model_path, dataset='catalog')`。支持 `combinations` 时直接传指定 E2K（不替换成同名 `.$et`）或 EDB（读其 `.$et`）；keyword 是完整组合名，按 next_offset 取完并核对各页 SHA256。summary 是全文件统计；duplicate_of 只表示直接定义相同，不代表设计用途相同。目录支持时用 `combination_dependencies` 加完整组合名逐层追踪，depth 为最短距离，子组合只返回一次；按各父项 terms 核对引用及系数，case_line 回查工况定义。reference_status 的 direct_issue、child_issue、cycle_or_depends_on_cycle 分别表示直接问题、子链问题、有环或依赖环；后者不等于该组合自身在环中。ok 仅说明组合引用检查通过。用 definitions 分查 LOADCASE、MASSSOURCELOAD、PDELTA，核实模式叠加、施工阶段、INITCOND、MODALCASE 及间接依赖。老服务未支持时，明确来源后只读解析原文件。

授权整理 E2K 时保留原件，默认另存副本。先核实用途再改，禁止按编号猜填风震项。仅合并已确认同用途同定义项；保留设计标记及外部引用名称，重定向嵌套引用，依赖优先、系列内自然排序。回读核对非组合章节字节、组合数、环、缺引用、各设计集合和包络差集。离线回读不等于已导入或复算。

用户要“计算后的整体指标”时，优先读取已有计算结果，不将任务扩展成完整二进制解码或厚壳公式研究。有现成导出目录或用户要求离线读取时，先用 `etabs_get_global_results_summary(model_path, export_dir, case, direction)`（纯离线，不连 ETABS），缺项再针对性查询或提取，详见 [整体指标获取](references/global-results.md)。没有现成导出目录且 ETABS 正在运行时，走下方在线入口定位实例与已完成工况，再分项读取。现有结果可交付时先交付，不因实验性内力恢复尚未完成而阻碍汇总。

用户要求离线获取或避免前台占用时，使用下述离线结果路由，无需枚举进程。文本目录由 `etabs_query_offline(model_path, dataset='catalog')` 发现：`definitions` 查询文本参数（自动排除 LOG 段落，`keyword` 为精确全词匹配、不分大小写，不是子串），`constraints`、`joint_dofs`、`constraint_dofs` 查询 OUT，`result_index` 查询 Y$$。`catalog` 的 `binary_results` 明示二进制字段尚未作为通用查询开放，二进制走下方离线工具。保留行号、原文及来源哈希；记录条数不等于对象数量。`source_older_than_edb` 为假也不能证明文件配套。

在线任务先调用 `etabs_list_instances`。只查单位、路径或锁定状态等单个轻量参数时直接用 `etabs_get_model_info(pid)`，不必跑完整流程；涉及楼层、工况或结果核查时用 `etabs_get_workflow_context(pid)` 一次取得路径、单位、锁定状态、楼层、分析状态及 `result_kinds`。多个实例无法由项目路径消歧时再询问用户，后续固定 PID。旧服务没有新工具时需重新加载 MCP；不要将工具不可用解释为模型无结果。

结果工具要求模型处于锁定状态：`etabs_get_results`、`etabs_get_drift_summary` 在模型未锁定时直接报错，不返回空表，因为未锁定不能确认现有结果有效。遇到该报错先核对锁定状态，不要当成“工况无结果”去查工况。

按请求进入对应流程：

| 请求 | 执行方式 |
|---|---|
| 查看模型、核对参数 | 使用概况、属性工具及相关输入表；核查选中梁墙时按当前选集唯一编号读回。可搜索“梁分组”“墙分组” |
| 周期、质量参与率、基底反力、层间位移、层剪力与剪重比 | 无现成导出目录时：周期、质量参与率、基底反力用 `etabs_get_results`；层间位移角极值用 `etabs_get_drift_summary`，按指定工况或组合逐方向取值；层剪力与楼层质量先按 `etabs_list_database_tables` 查真实表键，再读表或建快照，注明当前显示筛选状态。算剪重比须明确地震重力口径，不得把质量直接当重量。有现成导出目录时优先用 `etabs_get_global_results_summary` |
| 地震设置或规范符合性判定 | 核对质量源、隔板、谱函数与比例系数、阻尼和组合方式并取结果；完整或专项规范校审、计算书符合性判定与逐层 P-Delta 规范系数校核转用同级技能 `etabs-model-auditing` |
| 荷载或参数修改 | 先核实修改授权及锁定约束；仅在边界内执行已验证安全的路径，逐对象读回并说明保存、重算状态 |
| 修改后计算验证 | 先核实目标模型、分析授权及锁定约束；核对同次日志、工况实际完成状态和目标结果。出现未运行项时追溯目标组合引用 |
| 重算后检查梁柱、墙肢、墙连梁超限或完整楼层平面 | [设计结果覆盖、实际配筋率与控制组合](references/member-design-exceedance.md)；有上轮超限记录时附前后对比 |
| 单个墙肢抗剪、设计高度偏大、实际边约束或支承 | 先用 `etabs_read_workflow(name='wall-pier-diagnosis')` 取只读取数步骤，再结合[墙肢详细诊断](references/member-design-exceedance.md#墙肢抗剪设计高度与支承)在当前模型只读核实 |
| ETABS 与 CAD 图纸对应、截面差异、平面数据提取 | 离线 E2K/`.$et` 墙柱、楼板与梁平面图导出及含外参 CAD 校对叠图优先转用 `cad-etabs-sync`（`etabs_export_story_wall/slab/beam_plan` 与 `etabs_compare_cad_wall/slab/beam_plan`）；涉及联机取数、梁跨配筋或改图验收时阅读下方 ETABS—CAD 入口 |

## 选中构件分组与分析状态

- 调整折减组或排查阶段替换时，先读取 MCP 工作流 `stage-group-audit`。以当前选集的唯一编号调用 `FrameObj.GetGroupAssign` 或 `AreaObj.GetGroupAssign`。按实际阶段操作核对目标截面，分别列出新建组、已有组漏项、误入组和应保留的施工组。需要修改时沿用当前模型的锁定约束，修改后逐构件回读完整组集。
- 用户问分析弹窗或未运行工况“有影响么”时，读取 `unrun-case-impact`，配合 `etabs_get_analysis_status` 与 `etabs_get_combination_audit`。把本次日志、工况勾选状态、实际完成状态及目标组合引用对应起来。仅在查清范围内报告影响，并注明辅助工况自身是否有可用结果。
- 用删除构件的单变量副本定位负刚度时，用 `etabs_delete_frame_in_copy`（对锁定模型直接拒绝，不会自动解锁）；记录同版本基线与各目标工况的最终负特征值数。用户要求保梁时，另核对保梁方案的末阶段结果及相关工况；将中途停算列为未验证。

### 批量查询示例

以下是传给 `etabs_call_api_batch` 的完整参数示例。执行时换成刚核实的 PID、完整模型路径和各对象唯一名。框架与面对象可以同名，按调用顺序分别对应结果。

```json
{
  "pid": 101,
  "expected_model_path": "D:/A.EDB",
  "offset": 0,
  "max_items": 10,
  "calls": [
    {"path": "FrameObj.GetGroupAssign", "args": {"Name": "17"}},
    {"path": "AreaObj.GetGroupAssign", "args": {"Name": "17"}}
  ]
}
```

核对 `executed_count` 和逐项 `ok`；非零返回码会中止整批，`skipped_count` 记未执行项。每个成功项取 `outputs.Groups` 本页，`array_lengths.Groups` 是全量长度、不受分页影响，用它作分母累计已读条数，直到累计值等于 `array_lengths.Groups`。`truncated` 只要 `offset>0` 就为真，不能用它判断是否到末页；空数组时 `truncated=false` 也不代表已取全。跨页组集变化或任一项 `ok=false` 时报告缺口。

## 高频任务路由

只读与当前请求相关的参考文件，不一次加载全部历史。

需要操作示范、参数示例或图解时，按需阅读 [案例与示意](references/examples.md)：包含W/0.85W实测对照、实际反应谱调用、空组合、仅柱墙插层及50%刚度两种含义。实测与教学假设分开标注，示例PID与路径不能直接用于执行。

- 风与 0.85W 对照、组合空链、完整极值、扭转与指标对齐：[风荷载和组合](references/wind-and-combinations.md)。优先用 `etabs_get_drift_summary` 与 `etabs_get_combination_audit`。
- SF=1/1000/9.81、实际调用谱、质量源、规范版本：[反应谱与规范口径](references/spectrum-and-codes.md)。优先用 `etabs_get_spectrum_inputs`。
- 梁柱、墙肢、墙连梁超限、实际配筋率、控制组合与逐层平面定位：[设计结果覆盖与配筋率](references/member-design-exceedance.md)。有上轮超限记录时必须附前后对比，分别列新增、仍超限、已消除与缺结果对象。
- CON/施工阶段不收敛、逐层隔离、对象连接证据、定点修复与全工况验收：[施工阶段收敛排障](references/construction-convergence.md)。执行前保留本技能的锁定和修改授权限制。
- MCP 缺少 CLR、跨会话连接、`.$et` 路径、`miOpen` 弹窗与操作超时：[连接和运行环境排障](references/connection-runtime.md)。不得通过另一个进程绕过仍在运行的 OAPI 操作。
- 刚度矩阵病态、Ritz/模态失败、基础以上非零位移：[失稳与连接](references/stability.md)。
- 初始刚度正常但 P-Delta 末态有负特征值、梁墙连接复核或壳梁转杆梁后的修复迁移：[P-Delta 负特征值定位与分段复算](references/pdelta-negative-stiffness.md)。
- TC-D/6a 插层、梁转墙壳、50% 刚度副本、施工阶段：[模型变更](references/model-changes.md)。
- 板墙内力分量、SAFE 导入墙线对象、冲切空表、设计组合：[转换层交接](references/transfer-handoff.md)。
- ETABS 梁板墙与 CAD 对应、跨序、单位与坐标配准、截面差异、模型平面数据提取及改图验收：[ETABS—CAD 联动](references/etabs-cad.md)。
- DCE/DBIM 读取 ETABS 内力报错、梁表与图纸板侧对应、配筋字段与出图标记：[DCE/DBIM 数据链](references/dce-cad-bridge.md)。

补充历史中的双刚度、辅助梁、转换板交接与结果口径时，按需阅读 [项目历史经验](references/project-history.md)；本次有日志闭环的案例见 [CON 连接修复案例](references/case-con-20261111.md)。项目约定、实测案例和待核验规范问题分别使用。

这些流程来自历史任务，但旧模型的楼层名、节点号、材料、风压、谱参数及修改授权均不自动适用于当前模型。历史出处在 [来源索引](references/history-sources.md)，仅追溯时读取。

与同级技能的分工：数据提取、输入查询、连接与求解排障、已授权副本修改验证归本技能；全面或专项规范校审、计算书符合性判定、逐层 P-Delta 规范系数校核归 `etabs-model-auditing`；SAFE 内部操作归 `safe-workflow`。模型存在不收敛、断接失稳或结果无效时，先用本技能查清分析有效性问题，再以有效结果转 `etabs-model-auditing` 出具校审判定；用户要求暂不改模直接校审时，以 `etabs-model-auditing` 为主框架，将失稳或未收敛记为上游问题并标注受影响板块。

## 结果读取

离线板带内力优先调用 `etabs_export_native_strip_forces(model_path, story, output_csv, combinations=None, strip='', envelope=False)`。填写绝对 EDB 路径、单层名称和模型目录外的新 CSV 路径；省略 combinations 表示全部 Slab 组合，指定时传名称列表。默认输出逐站 Before/After、Max/Min 或 Last Step、有符号 P/V2/T/M3；envelope=true 输出 SlabProcessor 1000 mm 分段包络。仅限本机相邻 ETABS_SAFE_SlabImporter、ETABS 23.3.1、kN/m、单段板带及直接工况 Linear Add。读取 EDB、.$et，自动隔离并仅校验 .msh、.Y、.Y_、.Y_1、.Y00、.Y04、.Y08、.Y0B，未变化时复用指纹。来源是 CSI 原生模块基于已存分析结果动态恢复，不是直接解码已存表。报告 freshness=unknown 和组件警告；缺件或不支持时停止，不启动、解锁、重算模型，不以设计控制值或自算壳力积分代替。

离线柱/梁/墙肢/连梁内力与设计配筋（ETABS 23.3.1 本机原生路线，不启动或解锁模型，输出到模型目录外新文件，报告 freshness=unknown）：
- `etabs_export_native_member_design(model_path, output_zip, story='', pier='', lib_dir='')`：只读解析磁盘 EDB 内已保存的柱 `ConcreteEnvelopeData`（含楼层、标签、截面、测站、AA/AP/SR/Asmin/轴压比及抗剪配筋）、梁 `ConcreteEnvelopeData`（`beams.csv` + `beam_stations.csv`，含顶底纵筋 `At/Ab/AtReq/AbReq`、抗剪 `Av`、抗扭 `AstTorsion/AslTorsion` 与超限标记 `Ifail`）、墙肢 `WallEnvelope v16`（含整墙纵筋率/当前配筋率/应力比、LLRF、逐墙段抗剪配筋与控制组合、边缘构件参数）及连梁 `SpandrelEnvelope v3`（`spandrels.csv`，含左右端纵筋 `at/ab`、抗剪 `Av/Ah`、斜向钢筋 `Avd`、`LOverH`、`Thick`/`Depth` 与 `LLRF`）；未完成构件在 `coverage` 中明确标记 `not_done`/`no_envelope`，绝不输出零配筋。
- `etabs_export_native_pier_leg_forces(model_path, story, pier, output_csv, case='', combo='', combos=None, apply_llrf=False, whole_pier_csv='', lib_dir='')`：基于隔离副本调用原生 `ReadGroupResults` + `FillCombosforRecovery`（壳单元 + 跨截面自动边约束）提取组合墙各独立墙段（Pier Leg）顶底六分量内力；支持单工况、单组合、多组合批量或 `combos=['@all']`（一键导出全部可用组合，共享一次 MSH 加载），覆盖反应谱（Max/Min）、非线性施工阶段、包络与嵌套组合；`apply_llrf=True` 时在组合恢复前按 `WallOverwrite` LLRF 折减组合树内的可折减活载以对齐 `WallEnvelope` 墙段设计内力；传 `whole_pier_csv` 时同步输出整墙形心、局部轴角与六分量。
- 组合墙离线试算使用 `etabs_design_composite_pier_offline(model_path, story, pier, output_dir, template='', native_design='', expand_mode='legacy', generate_calcsheet=True)`。输出目录必须新建在模型目录外，默认从同名 `.$et`（其次 `.e2k`）读取墙设计组合和墙面材料，按顶底 Z 取层高。一次恢复分肢与整墙，默认 `apply_llrf=True`。也可复用同指纹、同折减的 `forces_csv` 与 `whole_pier_csv`，后者可由 `etabs_export_native_pier_leg_forces` 同名选项同步导出。原生设计 ZIP 或带整墙面积的 CSV 按端对照纵筋和逐肢水平筋。
- TCVN 5574:2018 分肢矩形面内初算，按超静定、计算长度等于层高、φL=2、忽略钢筋刚度、短期受压钢筋强度、工作系数 0.85、端筋合力点 60 mm。竖筋 0.25%、水平筋 max(0.2%, 竖筋率/4) 为项目下限。极值步按四角试算，轴压比 0.6 仅预警，超适用域或斜压超限不得判通过。腹筋、端筋仅供选型，复核交叠、排布、平面外和抗震约束。
- 整墙 PROKON GenCol `.C13` 导出支持两种工况模式：`expand_mode='compact'`（**仅用于 PROKON 辅助复核**，按 `P / M2 / M3` 极值及双向偏压控制来源保留真实顶底弯矩符号，约 12–16 工况，实测 GenCol 约 90–115s 算完；注意该初筛不构成 3D 完整凸包，**配筋选型与终验必须始终跑全量组合**）与 `expand_mode='legacy'`（兼容旧 C# 工具，约 160 工况，复杂截面在 GenCol 易卡死）。`Eurocode 2 - 2004` 模式下 GenCol 将 `.C13` 的 `fcu ~u(MPa)` 字段直接按圆柱体 `fck` 读取（如 TCVN `B55` 对应 EC2 `C45/55`，`fck = 45 MPa`），且 GenCol 默认 `αcc = 1.00`（若需在 GenCol 内严格等效 TCVN `Rb·γb = 25.5 MPa`，等效输入为 `fck_eq = 38.25 MPa`，否则以离线双口径计算书的 `αcc = 0.85` / TCVN 结果控制）；导出的 `.C13` `Designation` 列须写入真实 ETABS 组合名。仅写已核对的公制 GenCol W3.0.18 第二版文本模板（含完整 `GENERAL` 与 `LOADS (ULTIMATE LIMIT STATE)` 表头），原样保留截面、钢筋和规范。当提供 `template` 生成 `.C13` 且 `generate_calcsheet=True` 时自动调用 `etabs_generate_prokon_calcsheet` 输出带截面配筋图与 Mx-My / N-Mx 相互作用曲线的离线斜中性轴精确解析多边形 PMM 计算书 `calcsheet.docx`（TCVN 5574:2018 按 §6.2.2 限 `Rsc <= 400 MPa`，TCVN 材料等级省略时由 `.C13` 的 `fcu/fy` 映射、显式传入时强制与 `.C13` 核验一致，拒绝静默按错误标号验算；与 EC2-2004 双口径，轴力残差 `< 1 kN`），也可直接对已有 `.C13` 单独调用 `etabs_generate_prokon_calcsheet(c13_path, output_docx, ...)`。该离线计算书未计二阶效应，不等同于正式授权 PROKON GenCol 官方打印件，必须另核模板适配性、二阶效应及完整组合。
- 组合墙实模试配排筋、TCVN 9386:2012 构造筛查与工程级详图生成使用 `etabs_detail_composite_wall_offline(legs_csv, whole_csv, output_dir, ductility_class, design_csv=None, seismic_combos=None, target_dc=0.95, super_high_rise=True, outline_source='etabs_model_legs', ...)`：
  - **延性等级强制确认**：调用前必须先向用户或项目计算书确认 `ductility_class`（`'DCL'` / `'DCM'` / `'DCH'`），严禁自行假设或默认。
  - **全同端精确 PMM 与构造规则**：对 `whole.csv` 全部不同轴力 `N` 逐一精确求解斜中性轴解析多边形（不做近邻切片初筛漏算）；`super_high_rise=True` 时强制执行超高层最小钢筋直径（暗柱箍筋 `>= Φ10` 且 `>= 0.25 d_bL`；暗柱纵筋 `>= Φ16` 且 `<= b_w/10`；腹板竖筋 `>= Φ12`；水平分布筋 `>= Φ10`）、箍筋及水平筋间距 `>= 100 mm` 且按 **10 mm 模数**取值（如 `200/180/150/120/100`，禁用 `75/125/175`）；边缘构件（暗柱）实际肢长尺寸按 **10 mm 模数**向上取整（外皮齐平，仅微调内侧腹板交界边）；复合暗柱（T/L/Z形）箍筋间距自动协调为不大于其相连各墙肢水平分布筋间距的统一值；腹板配筋文字按平法标准 `V=D16@200(2), H=D10@200(2)` 标注。
  - **复合暗柱与工程制图门禁**：T/L/Z 形相交暗柱自动合并为整体复合边缘构件，严禁拆碎短翼缘；所有暗柱封闭箍必须拉通至混凝土外皮（`cover + hd/2`，入口强制 `cover_mm >= 35`），拉筋严格锚在实配纵筋中心（误差 `<= 0.5 mm`）；**整肢划为暗柱（无腹板区）的墙肢，其实画封闭箍筋必须直接满足该肢抗剪水平筋面积需求（自动按 `hoop_grade` 对应 `Rsw` 折算并升径/加密）**；逐行校验 `legs/whole/design.csv` 楼层/墙号/指纹一致（拒绝跨层/跨墙借用或留空绕过）；DXF 单位 `$INSUNITS=4`（mm），配角点锚定三道外部原生 `DIMENSION` 标注、内腔局部标注、翻样表 `rebar_schedule.csv` 及多面板 PNG 预览图，文字压墙/互压/碰筋/溢出全纳入 `checks_status` 阻断门禁。
  - **轮廓来源边界**：当前接口仅接受 `outline_source='etabs_model_legs'`（基于 `legs.csv` 重建轮廓，拒绝无 CAD 几何输入时冒标 `cad_dwg_aligned`）；**出图前/后必须向用户提示是否需按建筑/结构 CAD 墙体轮廓（DWG/DXF）对齐复核**；若 CAD 几何与 ETABS 模型存在显著差异，必须先同步更新 ETABS 模型并重算内力后再签发正式施工图。
- `etabs_export_native_column_forces(model_path, output_csv, case='', combo='', combos=None, story='', side=0, apply_llrf=False, llrf=None, lib_dir='')`：基于隔离副本调用原生 `ReadFrameForceResults` + `FillCombosforRecovery` 批量提取柱底/柱中/柱顶（`RD=0, 0.5, 1`）六分量内力，关联 EDB 柱楼层、标签与截面，支持单工况、单组合、多组合批量或 `combos=['@all']`（共享一次 MSH 加载），覆盖反应谱（Max/Min）、非线性施工阶段、包络与嵌套组合；`apply_llrf=True` 时须显式传入柱活载折减系数 `llrf∈(0, 1.0]`（EDB `Frame` 不缓存逐柱 LLRF，可按模型 `LLRFCurve` 或 ETABS 柱设计取值），在组合恢复前仅对组合树内可折减活载乘以 `llrf`。
- `etabs_export_native_beam_forces(model_path, output_csv, case='', combo='', combos=None, story='', side=0, apply_llrf=False, llrf=None, lib_dir='')`：同路线批量提取梁各分析子段起点/跨中/终点（`RD=0, 0.5, 1`，线性插值输出逐站 `x/y/z` 坐标）六分量内力，关联 EDB 梁楼层、标签与截面，支持单工况、单/多组合及 `combos=['@all']` 与显式 `apply_llrf=True, llrf=...`。
- `etabs_export_native_spandrel_forces(model_path, story, spandrel, output_csv, case='', combo='', combos=None, apply_llrf=False, lib_dir='')`：基于隔离副本调用原生 `ReadGroupResults` + `FillCombosforRecovery` 提取水平壳单元、杆单元及混合连梁（`WallSection obj_types⊆{2,3}`，拒绝非水平斜连梁）Left/Right 两端六分量内力；支持单工况、单/多组合及 `combos=['@all']`；`apply_llrf=True` 按 `SpandrelOverwrite` 缓存 LLRF 折减组合树内可折减活载。

离线任务按实际能力选择工具，详细参数与当前样本边界见 [离线内力与指标](references/offline-forces-metrics.md)：

| 请求 | 离线工具或路径 | 必须保留的边界 |
|---|---|---|
| 工况名和时效证据 | `etabs_check_binary_provenance` | 独立LOG名称对照；当前指纹不能补证分析时效 |
| 周期、频率、指定振型周期比 | `etabs_read_binary_modal` | SAPFire84单模态段；不自动识别平动/扭转 |
| 明确矩形墙壳八分量内力 | `etabs_recover_binary_shell_forces` | 最多100单元、明确静力工况；位移恢复值，实验能力，非已存内力记录直读 |
| 刚度比、剪重比、P-Delta诊断 | `etabs_build_offline_story_metrics` | 用既有位移/质量证据及历史楼层力组装，尚非全部直接解析 |
| 已有明确全部输入的指标计算 | `etabs_calculate_offline_metrics` | 输入单位、方向、重力组合和位移口径均须明确 |
| 矩形梁柱两端节点力 | `etabs_recover_binary_frame_forces`，明确单元及静力工况或简单线性组合 | 需对应历史输入表和文本；不支持任意站点、非线性、嵌套组合 |
| 畸变壳或未知布局 | 优先查询已导出结果表 | 不把实验脚本的小样本验证当通用接口 |

框架恢复接口为实验性离线位移恢复，只覆盖全局 Z 向（`direction_code=23`）的自重与分布荷载两类记录，其他方向和荷载类别直接拒绝；释放、对象偏移或修正、刚域、非矩形截面、非线性、嵌套组合同样拒绝。端部条件筛查仍依赖历史导出输入表，组合定义来自文本。它不是跨模型通用内力接口，历史单模型验证样本见 [离线内力与指标](references/offline-forces-metrics.md)。

`etabs_calculate_offline_metrics(input_path)` 为有来源输入 JSON 的计算层，统一 kN/m，仅接受 `signed_static`，零分母返回未定义；它尚不自动从二进制凑齐指标输入。不要用未经确认的静力组合轴力代替地震重力口径，也不要把质量直接当重量。

`etabs_read_binary_reactions` 可探索静力工况 Y03 弹簧反力与 Y04 支承反力相加的六分量；出现 `partial_match_extra_solver_nodes` 时须如实报告未归属的求解器节点。禁止把 `raw_solver_component_sums` 当作基底反力或直接用于剪重比。节点反力不等于梁柱截面内力，后者仍需独立对象、站点和坐标系映射。

周期接口保留二进制工况原始大小写。`reference_evidence` 对照 EDB 和结果文件指纹，状态为 `unchanged_since_reference`（四个文件全部匹配）、`changed` 或 `unknown`；`unchanged_since_reference` 只说明相对参考未改变。`numerator_mode` 和 `denominator_mode` 计算指定振型周期比，不自动识别扭转/平动。Y04 必须读取自身描述符，不能直接套用 Y00 布局。

已有完整导出目录时，调用 `etabs_query_offline_results(model_path, export_dir)` 发现实际表键，再指定 `table_key` 查询周期、质量参与率、楼层/构件内力和位移指标表。`filters` 按真实列名精确筛选，`metric_column` 扫描筛选后全表计算绝对极值并返回控制行，不受返回分页影响；`filters` 或 `metric_column` 引用不存在的列名、指标列含空值或非数值时直接报错，先用返回的 `columns` 确认列名。此接口读取历史显示表，不能称为直接二进制解码；缺少导出或所需工况时明确报告缺失，不能从其他工况代替。规范指标不得只凭通用极值判断合格。

调用参数、分页和对照规则见 [结果接口](references/results.md)，需要结果时读取。

- 工况名称来自当前模型，不能把荷载模式名称直接当分析工况。记录 PID、完整路径、单位、来源、工况/组合、步骤及提取时间。
- `status=4` 表示该工况完成分析；它不能证明模型设定正确或满足规范。组合还需核验组成工况的分析状态。`etabs_get_results`、`etabs_get_drift_summary` 在模型未锁定时直接报错，不返回空表，先核对锁定状态。
- 极值任务使用 `etabs_get_drift_summary`，它扫描本次原生输出的全部行后返回控制值和位置，不从分页样本推断完整极值。组合结果前使用 `etabs_get_combination_audit`；发现空组合、环或未完成依赖时，先报告数据链缺口。
- 输入定义、现有分析输出、报告引用值和自行计算值分别标明来源。模型解锁或修改后的旧结果不能用于证明修改有效。
- 空表表示未获取到结果，不等于零；先检查工况、分析状态及输出选项。返回截断时，只能对已返回范围作结论。
- 默认先少量工况、小批量结果；避免反复读取巨大节点表。分页限制返回文本，不能限制 ETABS 内部结果加载内存。客户端超时后先确认后台操作状态，不重复提交求解。
- 显示表需要多次浏览时，优先创建 `etabs_capture_table_snapshot`，然后用 `etabs_read_table_snapshot` 离线翻页，避免反复占用前台。首次导出仍可能短时未响应；快照有时间戳且不自动刷新，不能替代原生双精度结果。具体流程见结果接口参考。

## 当前选择集

用户说“选中的梁、墙或板”时，先定位实例和完整模型路径，再用 `etabs_get_selected_objects(pid, expected_model_path=…)` 读取当前选择；`expected_model_path` 可省略，省略时不做模型身份校验，多实例或刚保存后应显式传入。使用返回的对象类型和唯一名称补查楼层、截面与连接关系。选择集为空或校验失败时重新确认当前窗口及模型。需要在副本中修改时，先按对象名称和几何核对副本中的对应对象，再执行已授权的修改。

## 修改与分析

已授权的具体修改直接推进，不重复要求同一批准。修改目标或数值缺失时，只询问缺失信息。

`etabs_apply_database_table_edit` 总是强制另存不重名的 EDB 副本，无法满足“不备份”。对锁定模型，只有明确授权解锁副本时才传入 `confirm_unlock_copy=true`。其参数包含精确 PID、`expected_model_path`、当前 `table_version`、官方可编辑字段键和完整记录，`fields` 必须与每行键集合完全一致，`rows` 为 1 到 10000 条。显示列名不一定等于编辑键；小样本或截断表不能回写。需要解锁而未获明确授权时，先完成只读差异与可审查方案，并说明哪一步受阻。

副本内的受控操作另有专用工具：`etabs_delete_frame_in_copy` 删除单根框架、`etabs_add_area_groups_in_copy` 向面对象添加施工组、`etabs_set_run_case_flags` 只改运行标记（不解锁、不求解、不保存）；三者对锁定模型均拒绝执行，不会自动解锁。`etabs_unlock_model` 会清除现有分析结果，只在用户明确变更不解锁约束后使用。详见 [写入核验](references/editing.md)。

## 交付

先说明实际结论及证据范围，再列异常和未验证项。保存详细结果到用户项目文件，仅向对话返回必要摘要与路径。只有已读回的数据可称为提取成功；只有实际完成的新分析输出可称为修改后验证。不要承诺节省多少 Token 或运行时间，除非有本次对照测量。

超限核查与平面成果另存一份可比记录，供下一轮做前后对比：模型路径与版本、楼层范围、设计规范与延性等级、组合口径，以及逐构件的楼层、标签或唯一编号、验算项、设计所需值和控制组合。优先用 JSON 或 CSV 保存，便于下一轮按字段匹配；用户已有固定模板时按其模板保存，但至少包含上述字段。缺上轮记录时在成果中注明本轮无可比对象。

操作指南中英文菜单后附中文解释。用户要长篇 HTML 指南时采用电脑阅读布局、可见的折叠标记与可折叠目录/章节，并实际验证交互；公式用正确上下标与分式。用户只要填写位置时，不加入未要求的参数定值。
