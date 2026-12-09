# 十板块规范条文总索引（TCVN / Eurocode / ACI-ASCE，含消防防火）

本表将 [校审条文](audit-checklist.md) 的 78 个子项统一映射到三套结构与消防防火规范体系，并关联本仓库的 ETABS/SAFE MCP 真实取数入口。

## 路由原则（防混用）

审查前先在 **01.04 设计依据** 锁定项目唯一采用的主控规范体系、批准版次/修订单、国别附录（NA）及建筑耐火等级，再**只打开对应分册**获取公式、限值与核对口径，严禁跨体系混用条号、分项系数或判据：

| 规范体系 | 基准版次（含结构消防防火） | 分册详表 |
|---|---|---|
| 越南规范（TCVN / QCVN） | `TCVN 9386-1:2025`、`TCVN 5574:2018`、`TCVN 2737:2023`、`QCVN 02:2022/BXD`、**`QCVN 06:2022/BXD` + `Sửa đổi 1:2023`** | [越南规范条文详册](clauses-tcvn.md) |
| 欧洲规范（Eurocode） | `EN 1990:2002`、`EN 1991-1-1/1-2/1-4`、`EN 1992-1-1/1-2:2004`、`EN 1998-1:2004`（含 NA/NDP） | [欧洲规范条文详册](clauses-eurocode.md) |
| 美标（ACI / ASCE / IBC） | `ASCE/SEI 7-22`（附 7-16 差异）、`ACI 318-19`、**`IBC 2021/2024` + `ACI 216.1-14`** | [美标规范条文详册](clauses-aci-asce.md) |

状态标记严格口径（表中各列条号前缀标注，无规范项统一记 `— ○`）：

- **●** 具体款、式或表已定位，且不依赖未定章节或国别附录（NDP），可直接对照 01.04 批准原文引用。
- **◐** 仅定位到章/节，或受版次差异（如 ASCE 7-22 vs 7-16）、国别附录（NDP）、地方消防修订或结构类型分支影响，引用前须按 01.04 批准原文核实。
- **○** 非规范项（模型身份、拓扑、分析状态、流程或跨软件对账），按模型与证据规则判定。
- **▲** 依赖地基基础专项规范（如 EN 1997 / EN 1998-5）或项目专门批复，缺证时标待核并写明影响范围与补证条件。

> **MCP 取数合同**：`etabs_list_*` / `safe_list_*` 目录工具仅返回名称，实值须先由 `etabs_list_database_tables(contains=...)` / `safe_list_database_tables(contains=...)` 发现精确表键再读表；`etabs_get_results` 仅支持 `kind='modal' | 'base_reactions' | 'story_drifts'`；`etabs_capture_table_snapshot` 会落盘并沿用当前显示筛选、不自动刷新；`etabs_check_binary_provenance`、`etabs_read_binary_*` 与 `etabs_build_offline_story_metrics` 结果时效均为 `unknown`，仅作离线线索或静力诊断筛查，不得直接作规范合规结论。

---

## 01 模型与审查依据

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 01.01 | 审查范围 | — ○ | — ○ | — ○ | `etabs_get_workflow_context` |
| 01.02 | 模型身份 | — ○ | — ○ | — ○ | `etabs_list_instances`、`etabs_get_model_info` |
| 01.03 | 资料版次与分模 | — ○ | — ○ | — ○ | `etabs_get_model_info`、`etabs_check_binary_provenance`（仅指纹，时效 `unknown`） |
| 01.04 | 设计依据 | 锁定版次、后果/延性及耐火等级 I–V ○ | 锁定版次、NA、延性及 R/REI ○ | 锁定版次、Risk Cat/SDC、IBC Type ○ | 批准设计说明 / 计算书 / 消防审批 |
| 01.05 | 单位和坐标 | — ○ | — ○ | — ○ | `etabs_get_model_info`、`etabs_list_grid_systems`（名称）+ 轴网表 |
| 01.06 | 结果同源性 | — ○ | — ○ | — ○ | `etabs_get_analysis_status`、`etabs_check_binary_provenance`（时效 `unknown`） |
| 01.07 | 可用证据 | — ○ | — ○ | — ○ | `etabs_query_offline(model_path, dataset='catalog')` |

## 02 结构布置与边界条件

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 02.01 | 分塔与层序 | ● TCVN 9386-1 §4.2.3、§4.4.2.7 | ● EN 1998-1 §4.2.3、§4.4.2.7 | ● ASCE 7 §12.2.3、§12.3.2、§12.12.3 | `etabs_list_towers`、`etabs_list_stories`、`etabs_get_workflow_context` |
| 02.02 | 结构体系 | ◐ TCVN 9386-1 §4.2.3、§5.2.2.1、第 5 章转换限制 | ● EN 1998-1 §5.1.2、§5.2.2.1、§5.4.1.2.5/§5.5.1.2.5 | ● ASCE 7 §12.2.1、表 12.2-1、§12.2.5.1 | `etabs_list_story_frames`、`etabs_list_story_areas` + 截面/内力表 |
| 02.03 | 嵌固与约束 | ▲ TCVN 9386-1 §4.3.1(9) 及基础规范 | ▲ EN 1998-1 §4.3.1(9)；EN 1998-5；EN 1997-1 | ▲ ASCE 7 §12.13、第 19 章；ACI §18.13 | `etabs_get_point_restraint`、点/线/面弹簧列表（名称）+ 实值表 |
| 02.04 | 实际连接 | — ○ | — ○ | — ○ | `etabs_call_api_batch`（`PointObj.GetConnectivity` 等）、`etabs_read_workflow(name='wall-pier-diagnosis')` |
| 02.05 | 局部轴与释放 | — ○ | — ○ | — ○ | `etabs_get_frame_releases`、`etabs_get_frame_local_axes`、`etabs_get_area_local_axes` |
| 02.06 | 楼盖与隔板 | ● TCVN 9386-1 §4.3.1(4)（10% 位移）、§4.4.2.5 | ● EN 1998-1 §4.3.1(4)、§4.4.2.5 | ● ASCE 7 §12.3.1（排除 Type 2–5）、§12.10；ACI §18.12 | `etabs_list_diaphragms`、`etabs_get_area_diaphragm`、`etabs_get_point_diaphragm` + 隔板表 |
| 02.07 | 对象与分析单元 | — ○ | — ○ | — ○ | `etabs_get_object_statistics`、点/线/面单元列表（仅名称）+ Connectivity 表 |
| 02.08 | 几何异常 | — ○ | — ○ | — ○ | `etabs_list_story_points`/`frames`/`areas` + 发现的 Connectivity/Geometry 表 |

## 03 材料、截面与刚度

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 03.01 | 材料实值 | ◐ TCVN 5574 §6.1 | ◐ EN 1992-1-1 §3.1/§2.4.2.4；1992-1-2 §4.5（NDP） | ● ACI 318 §19.2、§18.2.5 | `etabs_list_material_properties`（名称）+ `etabs_list_database_tables(contains='Material')` 读实表 |
| 03.02 | 钢筋材料 | ◐ TCVN 5574 §6.2、§10.3；9386-1 第 5 章 | ◐ EN 1992-1-1 §3.2/§2.4.2.4/附 C；1998-1 §5.3.2（NDP） | ● ACI 318 §20.2、§18.2.6 | `etabs_list_rebar_properties`（名称）+ 钢筋定义与设计覆盖表 |
| 03.03 | 几何截面（含耐火最小尺寸） | ◐ QCVN 06 + SĐ 1:2023 表 4、附录 F（F.1/F.3–F.6/F.9–F.10） | ◐ EN 1992-1-2 第 5 章（§5.3–5.7 查表法） | ◐ IBC 表 601、§721（查表）与 §722 / ACI 216.1-14（计算） | `etabs_list_frame_properties`、`etabs_list_area_properties`（名称）+ 截面尺寸表 |
| 03.04 | 材料及截面覆盖 | — ○ | — ○ | — ○ | `etabs_get_frame_section`、`etabs_get_area_property` + 覆盖表 |
| 03.05 | 刚度修正 | ● TCVN 9386-1 §4.3.1(6)–(7)（$EI,GA$）；5574 §5.1.2/附 E | ● EN 1998-1 §4.3.1(6)–(7)（$EI,GA$）；1992 §5.8.7/§7.4.3 | ● ACI 318 §6.6.3.1.1、表 6.6.3.1.1(a)、§6.6.3.2.2 | `etabs_list_database_tables(contains='Modifier')` 读修正表、`etabs_read_workflow(name='stage-group-audit')` |
| 03.06 | 质量与重量修正 | ● TCVN 9386-1 §3.2.4、§4.2.4、§4.3.1(10) | ● EN 1998-1 §3.2.4、§4.2.4、§4.3.1(10) | ● ASCE 7 §12.7.2 | 截面/对象修正表 + `Mass Source Definition` 表 |
| 03.07 | 阶段截面替换 | — ○ | — ○ | — ○ | `etabs_read_workflow(name='stage-group-audit')`、`etabs_list_groups`（名称）+ 组成员表 |
| 03.08 | 刚度异常 | ● 同 03.05 | ● 同 03.05 | ● 同 03.05 | 同 03.05 + `etabs_query_offline(model_path, dataset='definitions')` |

## 04 竖向荷载与质量源

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 04.01 | 自重 | ◐ TCVN 2737 第 7 章 | ● EN 1991-1-1 §5、附 A | ◐ ASCE 7 第 3 章 | `etabs_list_load_patterns`（名称）+ `Load Pattern Definitions` 表 + `etabs_get_results(kind='base_reactions', ...)` |
| 04.02 | 附加恒载 | ◐ TCVN 2737 第 7 章 | ● EN 1991-1-1 §5、§6.3.1.2(8) | ● ASCE 7 §3.1、§4.3.2 | `etabs_list_database_tables(contains='Load')` 发现并读面/线荷载表 |
| 04.03 | 活载 | ◐ TCVN 2737 第 8 章 | ◐ EN 1991-1-1 §6.3（NDP） | ● ASCE 7 第 4 章、表 4.3-1、§4.7.2–4.7.5 | `Load Pattern Definitions`、`Shell Uniform Load Sets` 表、`etabs_get_combination_audit` |
| 04.04 | 赋值与方向 | — ○ | — ○ | — ○ | 发现的荷载指派表、`safe_get_database_table`（逐板读回） |
| 04.05 | 特殊区域（含消防车荷载） | ◐ TCVN 2737 第 8/9 章；QCVN 06 第 6 章 | ◐ EN 1991-1-1 §6.3.3–6.4（G 类/消防车 NDP）；1991-3 | ◐ ASCE 7 §4.3–4.5、第 7/8 章；IFC 消防车荷载 | `etabs_list_story_areas` + 面荷载表；`safe_list_story_areas` + `safe_get_database_table` |
| 04.06 | 质量源 | ● TCVN 9386-1 §3.2.4、§4.2.4、§4.3.1(10) | ◐ EN 1998-1 §3.2.4/§4.2.4/§4.3.1(10)；1990 表 A1.1（NDP） | ● ASCE 7 §12.7.2（7-22 雪 >45psf 计 15%；7-16 >30psf 计 20%） | `Mass Source Definition`、`Mass Summary by Story` 表、`etabs_get_workflow_context` |
| 04.07 | 分层对账 | — ○ | — ○ | — ○ | `etabs_get_results(kind='base_reactions', ...)` + `Story Forces` 表 |

## 05 风荷载与地震作用

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 05.01 | 风设计输入 | ● TCVN 2737 §10.1.1/§10.1.6/§10.2.2（$0.852W_0$）；QCVN 02 表 5.1 | ◐ EN 1991-1-4 §4.2–4.5、§6（NDP） | ● ASCE 7 第 26、27 章 | `etabs_list_database_tables(contains='Wind')` 发现并读风定义表 |
| 05.02 | 风施加方式 | ◐ TCVN 2737 §10.2 | ◐ EN 1991-1-4 §5.3、§7.1.2（非对称风压/NA）、§7.2 | ● ASCE 7 §27.3–27.4（图 27.3-8、§27.3.5）、第 31 章 | 风定义表 + 隔板表 |
| 05.03 | 逐层风力 | ◐ TCVN 2737 §10.2 | ◐ EN 1991-1-4 §7.2.2 | ◐ ASCE 7 第 27 / 31 章 | `Story Forces` 表 + `etabs_get_results(kind='base_reactions', ...)` |
| 05.04 | 地震设计输入 | ◐ QCVN 02 §6.1 表 6.1；9386-1 §3.1.2（含 S1/S2）、§4.2.5、附 E | ◐ EN 1998-1 §3.1.2、§3.2.1、§4.2.5（NDP） | ● ASCE 7 第 11 章（7-22 九类场地、§11.4.5–11.6） | `etabs_get_spectrum_inputs`（参数来源见 `not_collected`）+ 批准地勘 |
| 05.05 | 谱函数和倍率 | ● TCVN 9386-1 §3.2.2.2、§3.2.2.5 | ◐ EN 1998-1 §3.2.2.2、§3.2.2.5（$\beta$ NDP） | ● ASCE 7 §11.4.5（设计谱；§11.4.6 为 $\text{MCE}_R$）、§12.9.1.2 | `etabs_get_spectrum_inputs`、`etabs_read_workflow(name='spectrum-audit')` |
| 05.06 | 地震工况 | ● TCVN 9386-1 §4.3.2、§4.3.3.3.2、§4.3.3.5 | ● EN 1998-1 §4.3.2、§4.3.3.3.2、§4.3.3.5 | ● ASCE 7 §12.4.2、§12.5、§12.8.4.2–4.3、§12.9.1.3 | `etabs_get_spectrum_inputs` + 补读 `Response Spectrum` 工况定义表（覆盖 `not_collected` 四项） |
| 05.07 | 模态工况 | ● TCVN 9386-1 §4.3.3.3、§4.3.3.3.1 | ● EN 1998-1 §4.3.3.3、§4.3.3.3.1 | ● ASCE 7 §12.9.1.1 | `etabs_read_workflow(name='modal-report')`、`etabs_get_results(kind='modal', ...)`、模态定义表 |
| 05.08 | 地震作用调整 | ◐ TCVN 9386-1 §4.3.3.2.2、§3.2.2.5、§5.2.2 | ● EN 1998-1 §4.3.3.2.2、§3.2.2.5、§5.2.2.2 | ● ASCE 7 §12.9.1.4.1（力 100% V）、§12.9.1.4.2（位移）、§12.8.1.1 | `etabs_get_spectrum_inputs`、`etabs_get_results(kind='base_reactions', ...)` |

## 06 分析工况与荷载组合

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 06.01 | 工况与状态 | — ○ | — ○ | — ○ | `etabs_list_load_cases`、`etabs_get_analysis_status` |
| 06.02 | 初始状态与依赖 | — ○ | — ○ | — ○ | `etabs_get_combination_audit`、`etabs_read_workflow(name='unrun-case-impact')` |
| 06.03 | 施工阶段时序 | — ○ | — ○ | — ○ | `etabs_read_workflow(name='stage-group-audit')` |
| 06.04 | 组合类型与系数 | ● TCVN 2737 §6.3–6.5（$\psi_L,\psi_t$）、§10.1.6、附 H；9386-1 §3.2.4 | ◐ EN 1990 §6.4.3.2–6.4.3.4、表 A1.1/A1.2(A)–(C)（NDP） | ● ASCE 7 §2.3.1、§2.3.6（7-22 `0.15S` / 7-16 `0.2S`）、§2.5.2.1；ACI §5.3 | `etabs_list_load_combinations`（名称）+ `etabs_get_combination_audit` + 组合定义表 |
| 06.05 | 嵌套组合 | — ○ | — ○ | — ○ | `etabs_get_combination_audit` |
| 06.06 | 用途与口径（含火灾偶然组合） | ◐ TCVN 2737 第 6 章、附 G；9386-1 §3.2.4/§4.3.3.5；QCVN 06 | ◐ EN 1990 §6.4.1、§6.4.3.3 + EN 1991-1-2 §4.3.1（NDP）、§6.5.3 | ◐ ASCE 7 §2.3、§2.4、§2.5.2.1（火灾）、附 E、附 CC | `etabs_get_combination_audit`、`etabs_read_workflow(name='unrun-case-impact')` |
| 06.07 | 实际设计组合 | — ○ | — ○ | — ○ | `etabs_list_database_tables(contains='Design')` 发现并读 Design Combinations 表 |
| 06.08 | 下游影响 | — ○ | — ○ | — ○ | `etabs_read_workflow(name='unrun-case-impact')` |

## 07 整体指标与稳定

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 07.01 | 周期与振型 | ● TCVN 9386-1 §4.3.3.2.1、§4.3.3.3 | ● EN 1998-1 §4.3.3.2.1、§4.3.3.3、§4.3.3.4 | ● ASCE 7 §12.8.2、§12.6（7-22 已删表 12.6-1） | `etabs_get_results(kind='modal', ...)`、`etabs_read_workflow(name='modal-report')`、`etabs_get_global_results_summary` |
| 07.02 | 累计质量参与 | ● TCVN 9386-1 §4.3.3.3.1(3)（≥90% 或 >5%）及 (5) 兜底 | ● EN 1998-1 §4.3.3.3.1(3)（≥90% 或 >5%）及 (5) 兜底 | ● ASCE 7 §12.9.1.1（100% 正文路径 或 ≥90% 替代路径） | 发现并读原生 `Modal Participating Mass Ratios` 表（`etabs_read_binary_modal` 无参与质量） |
| 07.03 | 层位移和位移角 | ◐ TCVN 9386-1 §4.3.4、§4.4.3.2、§4.4.2.7；2737 附 G | ◐ EN 1998-1 §4.3.4、§4.4.3.2（NDP）、§4.4.2.7；1990 附 A1.4 | ◐ ASCE 7 §12.8.6.1/3/5、§12.12.1/3/5、表 12.12-1；附 CC | `etabs_get_drift_summary`、`etabs_read_workflow(name='story-drift')`、`etabs_get_results(kind='story_drifts', ...)` |
| 07.04 | 扭转与平面不规则 | ● TCVN 9386-1 §4.2.3.2、§4.3.6 | ● EN 1998-1 §4.2.3.2(6)、§4.3.6 | ● ASCE 7 表 12.3-1（7-22 Type 1: >1.2 或单侧 >75%，1.4/1.6 分档） | 发现并读 `Story Max Over Avg Drifts` 与 `Centers of Mass and Rigidity` 表 |
| 07.05 | 层剪力与剪重比 | ◐ TCVN 9386-1 §4.3.3.2.2、§3.2.2.5 | ◐ EN 1998-1 §4.3.3.2.2、§3.2.2.5 | ◐ ASCE 7 §12.8.1.1（$C_s$ 仅基底）、§12.9.1.4.1 | `etabs_get_results(kind='base_reactions', ...)` + `Story Forces` 表（`etabs_build_offline_story_metrics` 仅静力诊断） |
| 07.06 | 层刚度和竖向不规则 | ● TCVN 9386-1 §4.2.3.3、§4.3.6、第 5 章转换限制 | ● EN 1998-1 §4.2.3.3、§4.3.6、§5.4.1.2.5/§5.5.1.2.5 | ● ASCE 7 表 12.3-2（7-22 删质量不规则重编号）、§12.3.3.4 | `Story Stiffness` 表（离线层指标工具仅静力诊断） |
| 07.07 | P-Delta 与稳定 | ● TCVN 9386-1 §4.4.2.2、式（4.28）（上限 0.30） | ● EN 1998-1 §4.4.2.2、式（4.28）（上限 0.30） | ● ASCE 7-22 §12.8.7 式 12.8-18/19（7-16 式 12.8-16/17；$\theta_{\max}\in[0.10,0.25]$） | 同源 `Story Definitions`/`Forces`/`Drifts` 表 + [P-Delta 专项](p-delta-audit.md)（离线工具仅筛查） |
| 07.08 | 分析异常 | — ○ | — ○ | — ○ | `etabs_query_offline`、求解日志 `.OUT`/`.LOG` |

## 08 构件设计与超限

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 08.01 | 设计依据与覆盖项 | ◐ TCVN 5574 第 5/8/10 章；9386-1 第 5 章 | ◐ EN 1992-1-1 第 5–9 章；EN 1998-1 第 5 章（NA） | ◐ ACI 318 第 18、21 章 | `etabs_list_database_tables(contains='Design')` 发现并读 Design Preferences / Overwrites 实表 |
| 08.02 | 设计对象及结果有效性 | — ○ | — ○ | — ○ | `etabs_list_story_frames`、`etabs_list_pier_labels` + 实表覆盖核对 |
| 08.03 | 梁 | ● TCVN 5574 §5.2.3–5.2.4/§8.1.2–8.1.4/§10.3；9386-1 §5.4.3.1/§5.5.3.1 | ● EN 1992-1-1 §6.1–6.3/§9.2；EN 1998-1 §5.4.3.1/§5.5.3.1 | ● ACI 318 第 9 章、§22.2/§22.5/§22.7、§18.6 | 发现 Concrete Beam Design Summary 表键，优先复用同源快照或新建快照并记筛选与行数 |
| 08.04 | 柱 | ● TCVN 5574 §8.1.2（$l_0,\eta$）/§8.1.3/§10.4；9386-1 §5.4.3.2/§5.5.3.2 | ● EN 1992-1-1 §5.8/§6.1–6.2/§9.5；EN 1998-1 §4.4.2.3/§5.4.3.2/§5.5.3.2 | ● ACI 318 第 10 章、§6.6.4、§18.7（含 §18.7.5.6）、§18.8 | 发现 Concrete Column Design Summary 表键后读表或同源快照翻页 |
| 08.05 | 墙肢 | ● TCVN 5574 §8.1.2–8.1.3/§10.4；9386-1 §5.4.3.4/§5.5.3.4/§5.4.3.5 | ● EN 1992-1-1 §6.1–6.2/§9.6；EN 1998-1 §5.4.3.4/§5.5.3.4/§5.4.3.5 | ● ACI 318 第 11 章、§18.10（§18.10.3.1 上限 $3V_u$、§18.10.4.4 $A_{cv}/A_{cw}$） | 发现 Shear Wall Pier Design Summary 表键 + `etabs_read_workflow(name='wall-pier-diagnosis')` |
| 08.06 | 连梁 | ● TCVN 5574 §8.1.2–8.1.3/§10.3；9386-1 §5.5.3.5 | ● EN 1992-1-1 §6.1–6.2/§9.2；EN 1998-1 §5.5.3.5（双路径） | ● ACI 318 §18.10.7 | 发现 Shear Wall Spandrel Design Summary 表键 + `etabs_list_spandrel_labels` |
| 08.07 | 正常使用、耐火与构造 | ◐ TCVN 5574 §5.1/§8.2/§10.3–10.4；2737 附 G；**QCVN 06 表 4 & 附 F** | ◐ EN 1992-1-1 §4.4.1/§7.3–7.4/§8；**EN 1992-1-2 §4.5 & 第 5 章（NDP）** | ◐ ACI 318 **§4.11、§20.5.1.1**、§24.2–24.3、第 25 章；**IBC §721 & §722 / ACI 216.1** | 计算书 / 配筋图 / `safe_get_database_table`（板挠度） |
| 08.08 | 超限报告 | ◐ TCVN 5574 §5.2、§10.3–10.4；9386-1 第 5 章 | ◐ EN 1992-1-1 §9.2/9.5/9.6；EN 1998-1 第 5 章 | ◐ ACI 318 第 9/10/11/18 章 | 同源快照翻页 + [构件超限工作流](../../etabs-workflow/references/member-design-exceedance.md) |

## 09 转换层与跨软件传力

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 09.01 | 范围与对象映射 | — ○ | — ○ | — ○ | `etabs_list_story_areas`、`etabs_list_story_frames` |
| 09.02 | 建模与边界 | — ○ | — ○ | — ○ | `etabs_get_area_property` + 网格/积分截面设置表 |
| 09.03 | 传力追踪 | — ○ | — ○ | — ○ | 发现的截面力/柱墙反力表（离线二进制恢复仅实验性，不作合规证据） |
| 09.04 | 传力平衡 | — ○ | — ○ | — ○ | 同工况/同步骤/同边界/同参考点的表读回对账 |
| 09.05 | 局部受力（先核体系再核冲切与防火） | ● TCVN 9386-1 第 5 章转换限制；5574 §8.1.6（基本 $0.5h_0$+外围）、§8.1.5 局压；**QCVN 06 表 4/附 F** | ● EN 1998-1 **§5.4.1.2.5/§5.5.1.2.5**；1992-1-1 §6.4（$u_0$ 柱边 / $u_1$ $2d$ / $u_{out}$）、§6.5 STM；**1992-1-2** | ● ASCE 7 **§12.3.3.4**；ACI **§18.7.5.6**、§22.6（基本 $d/2$+外围+$\lambda_s$ 分支）、第 23 章；**IBC 表 601** | `safe_list_database_tables` + `safe_get_database_table`；ETABS 侧发现的截面力/反力表 |
| 09.06 | 施工与变形差 | — ○ | — ○ | — ○ | `etabs_read_workflow(name='stage-group-audit')` |
| 09.07 | ETABS 至 SAFE | — ○ | — ○ | — ○ | ETABS 导出设置 + `safe_get_model_info` |
| 09.08 | SAFE 读回 | — ○ | — ○ | — ○ | `safe_list_story_areas`（定位）+ `safe_get_database_table`（逐板核荷载集/反力/支承位移/自重） |

## 10 校审结论与整改复核

| 子项 | 校核主题 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC | 本仓库 MCP 核心入口 |
|---|---|---|---|---|---|
| 10.01 | 判定 | — ○ | — ○ | — ○ | 见 [判定与交付](../SKILL.md#判定与交付) |
| 10.02 | 证据 | — ○ | — ○ | — ○ | 同源快照（注筛选/行数）/ 原生表键 / 完整规范编号与页码 |
| 10.03 | 问题优先级 | — ○ | — ○ | — ○ | — |
| 10.04 | 关联问题 | — ○ | — ○ | — ○ | `etabs_read_workflow(name='unrun-case-impact')` |
| 10.05 | 整改要求 | — ○ | — ○ | — ○ | 输出整改目标与验收条件，保持只读不解锁（改模须单独授权） |
| 10.06 | 差异与生效值 | — ○ | — ○ | — ○ | 前后轮同源读回比对 |
| 10.07 | 复算与销项 | — ○ | — ○ | — ○ | 复算后按原口径回读验证 |
| 10.08 | 交付 | — ○ | — ○ | — ○ | 汇总报告与问题台账 |

---

## 跨体系高危混淆项速览（具体公式与例外详查各分册）

| 混淆维度 | TCVN / QCVN | Eurocode | ACI / ASCE / IBC |
|---|---|---|---|
| **开裂刚度（03.05）** | 抗震无精细分析时允许相应 **$EI, GA$** 取 `0.5`（轴向/扭转/风另核） | 同左（EN 1998-1 §4.3.1(6)–(7)） | ACI 表 6.6.3.1.1(a)：柱 `0.70`、未开裂墙 `0.70`、开裂墙/梁 `0.35`、无梁楼盖和平板 `0.25`；即时侧移允许 `1.4×`（§6.6.3.2.2） |
| **地震质量源（04.06）** | $\sum G_k + \sum \varphi \psi_{2,i} Q_k$ | 同左（$\varphi, \psi_{2,i}$ 属 NDP） | §12.7.2：一般住宅/办公活载不计，储藏 ≥25%，**7-22 平屋面雪 >45psf 计 15%**（7-16 >30psf 计 20%） |
| **模态质量路径（07.02）** | ≥90% **或** 纳入全部 >5% 振型；空间兜底 $k\ge 3\sqrt{n}$ 且 $T_k\le 0.20\text{s}$ | 同左（EN 1998-1 §4.3.3.3.1(3)(5)） | §12.9.1.1：**100% 正文路径**（含短周期刚体处理）**或** 各向 ≥90% 替代路径 |
| **MRSA 基底剪力缩放（05.08）** | 以设计谱下限 $\beta a_g$ 控制，无强制 ELF 二次缩放 | 同左 | §12.9.1.4.1 **力响应**缩放至 **100% ELF $V$**；位移按 §12.9.1.4.2 独立条件 |
| **P-Delta 与上限（07.07）** | $\theta = \frac{P_{tot} d_r}{V_{tot} h}$，上限 **0.30**（平均层间位移与 $q_d$） | 同左（式 4.28） | **7-22 式 12.8-18/19** 用同点弹性位移 $\Delta_{xe}$；$\theta_{\max} = \frac{0.5}{\beta C_d}\in[0.10,0.25]$（$\beta\ge 1.25/\Omega_0$），已计二阶核 $\frac{\theta}{1+\theta}$ |
| **转换支承限制（02.02/09.05）** | 先核 TCVN 9386-1 第 5 章墙/柱转换限制再核冲切 | 先核 EN 1998-1 **§5.4.1.2.5/§5.5.1.2.5** 再核冲切 | ASCE 7 **§12.3.3.4** 超强需求 + ACI **§18.7.5.6** 柱全高约束（轴压门槛 $A_gf'_c/10$ 或 $A_gf'_c/4$） |
| **冲切控制截面（09.05）** | 基本 **$0.5h_0$** + 有抗冲切筋外围截面 | 柱边 **$u_0$** + 基本 **$u_1$（$2d$）** + 外围 **$u_{out}$** | 基本 **$d/2$** + 外围截面，按抗力分支计尺寸效应 $\lambda_s$ |
| **结构消防耐火（03.03/08.07）** | `QCVN 06 + SĐ 1:2023` 表 4、附录 F（静定查表，尺寸与保护层同时满足） | `EN 1992-1-2` 第 5 章查表法 + **§4.5 高温爆裂** + `EN 1991-1-2` 火灾组合 | `IBC` 表 601/§721（查表）& §722/`ACI 216.1`（计算）+ `ACI 318 §4.11/§20.5.1.1` + `ASCE 7 §2.5/附 E` |

## 使用规则

- 每个验算项须落到 `01.04` 记录的主控版次、法规及配套引用；依法引用的场地数据与配套标准分别取证，不得用其中一本替代另一本。
- 标 **◐** 或含 **NDP** 的条目，先在 `01.04` 批准原文/国家附录中确认款表和系数；找不到时标 **待核**，不得沿用示例值作正式判定。
- 标 **▲** 的条目，缺证时标待核并写明对下游 07/08/09 的影响与补证条件。
- 项目采用中国规范（GB/JGJ）或第二代 Eurocode（202x）等未建分册体系时，先按本表骨架建对应分册再审，不得套用上述条号。
