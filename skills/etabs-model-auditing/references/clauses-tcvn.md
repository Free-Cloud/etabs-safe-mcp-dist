# 越南规范条文详册（TCVN / QCVN，含消防防火）

本册配合 [十板块规范条文总索引](clause-map.md)、[校审条文](audit-checklist.md) 与 [规范校核与计算](code-audit.md) 使用，仅适用于 `01.04` 确认采用越南规范体系的项目。严禁与 Eurocode 或美标分册混用条号、系数或限值。

## 基准规范与版次

| 代号 | 基准版次 | 覆盖范围 | 换版与取证提示 |
|---|---|---|---|
| TCVN 9386-1 | `TCVN 9386-1:2025` | 抗震设计：场地与附录 E 地区谱型、反应谱、规则性、刚度折减、隔板、模态、组合、位移角、P-Delta、混凝土抗震构造（DCM/DCH）与转换支承限制 | 替代 `TCVN 9386:2012`；2025 版后果等级对齐 `C1–C3-b`；引用前核对 `01.04` 批准版次 |
| TCVN 2737 | `TCVN 2737:2023` | 荷载与作用：组合（第 6 章 $\psi_L,\psi_t$）、自重（第 7 章）、活载与消防车等特种荷载（第 8 章）、吊车（第 9 章）、风荷载（第 10 章）、挠度与位移限值（第 11 章及附录 G）、重要性系数 $\gamma_n$（附录 H） | 第 11 章与附录 G 替代 `TCVN 5574:2018` 附录 M |
| TCVN 5574 | `TCVN 5574:2018` | 混凝土与钢筋混凝土结构：基本要求（第 5 章）、材料（第 6 章）、ULS 承载力（§8.1，含 §8.1.4 抗扭、§8.1.5 局压、§8.1.6 冲切）、SLS 裂缝与变形（§8.2）、构造（第 10 章）、刚度近似（资料性附录 E） | 若项目有修订单或专项批复，以批准文件为准 |
| QCVN 02 | `QCVN 02:2022/BXD` | 自然条件数据：表 5.1 基准风压 $W_0$（3s/20 年）、§6.1 表 6.1 地震参考峰值加速度 $a_{gR}$ | 须记录行政区调整前后地名对应、坐标及表列；单独标示征求意见稿，不作正式依据 |
| QCVN 06 | `QCVN 06:2022/BXD` + `Sửa đổi 1:2023`（Thông tư 09/2023/TT-BXD） | 建筑消防安全技术规程：耐火等级（Bậc chịu lửa I–V）与构件最低耐火极限表 4（R/REI/EI）、附录 F（表 F.1 墙、F.3/F.4 梁、F.5/F.6 柱、F.9/F.10 普通及预应力板）、第 6 章消防车道与扑救面 | 附录 F 仅适用于表列静定/构造条件；超静定构件或高耐火等级须核附加钢筋或专项耐火计算 |

状态标记严格口径：**●** 具体款/式/表已定位且不依赖未定章节或地方参数；**◐** 仅定位到章/节、或受版次/地名/材料与结构类型分支影响，须对照 `01.04` 批准原文核实具体款表；**○** 非规范项；**▲** 依赖地基基础专项规范或项目专门批复，缺证时标待核并写明影响范围与补证条件。

> **MCP 工具读取合同**：`etabs_list_*` 目录工具仅返回对象/属性**名称**，实值须先用 `etabs_list_database_tables(contains=...)` 发现精确表键，再调用 `etabs_get_database_table`（单次上限 10000 行）或复用同源 `etabs_capture_table_snapshot`（会落盘并沿用当前显示筛选、不自动刷新）+ `etabs_read_table_snapshot` 翻页读取。`etabs_get_results` 仅支持 `kind='modal' | 'base_reactions' | 'story_drifts'`。`etabs_get_spectrum_inputs` 不采集阻尼、模态/方向组合、偏心及谱来源（返回 `not_collected`），须补读定义表。

---

## 01 模型与审查依据

`01.01–01.07` 为模型身份与证据核查项（○）。`01.04` 必须同时锁定：各主控与配套规范的批准版次/修订单、建筑后果等级（`C1–C3-b`）、抗震延性等级（DCL/DCM/DCH）、**建筑耐火等级（Bậc chịu lửa I–V）与消防审批版本**，以及场地地名/坐标。

---

## 02 结构布置与边界条件

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口（精确表键先枚举） |
|---|---|---|---|---|---|
| 02.01 | 分塔与层序 | TCVN 9386-1:2025 §4.2.3、§4.4.2.7（抗震缝与碰撞间距） | ● | 核对塔楼独立单元边界、裙房-塔楼层序及相邻结构抗震缝净距（防止地震碰撞） | `etabs_list_towers`、`etabs_list_stories`、`etabs_get_workflow_context` |
| 02.02 | 结构体系 | TCVN 9386-1:2025 §4.2.3、§5.2.2.1、第 5 章转换支承限制（对应 DCM/DCH 不连续墙/柱由梁板承托条款） | ◐ | 划分框架/双体系/剪力墙/核心筒/倒摆体系以定 $q_0$；**若存在转换层，须先核上部墙/柱抗震身份与延性等级，核查主要抗震墙是否允许由梁或板承托**，再进 09.05 局部承载验算 | `etabs_list_story_frames`、`etabs_list_story_areas`、`etabs_list_pier_labels`；实体截面与内力读发现的截面/力表 |
| 02.03 | 嵌固与约束 | TCVN 9386-1:2025 §4.3.1(9)（基础柔性/SSI）及项目采用地基基础规范 | ▲ | 核实基础嵌固标高、地下室侧土约束与土-结构相互作用（§4.3.1(9)，注意 `(10)` 为质量条款）；缺地勘/基础专项依据时标待核并注明对 07/08/09 的影响 | `etabs_get_point_restraint`、`etabs_list_point_spring_properties`、`etabs_list_line_spring_properties`、`etabs_list_area_spring_properties`（名称）+ 实值表；`etabs_query_offline(model_path, dataset='constraints')` 仅作历史 `.OUT` 刚性约束线索 |
| 02.06 | 楼盖与隔板 | TCVN 9386-1:2025 §4.3.1(4)（刚性隔板判定）、§4.4.2.5（隔板传力） | ● | 仅当考虑楼盖面内变形所得**水平位移**相对于绝对刚性隔板的偏差不超过约 **10%**（§4.3.1(4) 注）时，方可按刚性隔板处理；须说明对比模型、测点、方向与工况；大开洞/狭长/转换楼盖须核半刚性面内刚度及开洞周边弦杆与集力构件 | `etabs_list_diaphragms`、`etabs_get_area_diaphragm`、`etabs_get_point_diaphragm`；`etabs_list_database_tables(contains='Diaphragm')` 发现并读实表 |

`02.04`、`02.05`、`02.07`、`02.08` 为模型拓扑与有限元核查项（○）。

---

## 03 材料、截面与刚度

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 03.01 | 材料实值 | TCVN 5574:2018 §6.1（混凝土等级 $B, B_t$、标准/设计值 $R_{bn}, R_b, R_{bt}, E_b$） | ◐ | 核对立方体等级 $B$、标准值与设计值口径、工作条件系数 $\gamma_{bi}$ 及弹性模量 $E_b$ 是否与批准设计说明和对应表一致（用于 08.04/08.05 轴压比计算时须明确 $f_{cd}$ 对应材料口径） | `etabs_list_material_properties`（名称）+ `etabs_list_database_tables(contains='Material')` 发现并读实值表 |
| 03.02 | 钢筋材料 | TCVN 5574:2018 §6.2、§10.3；TCVN 9386-1:2025 第 5 章抗震钢筋延性条款 | ◐ | 核对纵筋/箍筋钢级（CB240-T/CB300-V/CB400-V/CB500-V 等）、$R_s, R_{sc}, R_{sw}$ 及抗震关键区钢筋延性等级要求 | `etabs_list_rebar_properties`（名称）+ 材料/钢筋定义表与设计覆盖表 |
| 03.03 | 几何截面 | QCVN 06:2022/BXD + SĐ 1:2023 表 4、附录 F（表 F.1 墙、F.3/F.4 梁、F.5/F.6 柱、F.9/F.10 板最小耐火尺寸）；常规几何按图纸与模型核对 | ◐ | 常规尺寸按图纸核对；**消防防火维度**：对照建筑耐火等级（表 4）及骨料类型（硅质/碳酸盐/轻骨料），核对梁宽、柱最小边长、剪力墙厚、楼板厚是否满足附录 F 最低几何尺寸（与保护层/轴距**同时满足**；附录 F 仅适用于静定/表列条件，超静定或非常规构件须专项计算） | `etabs_list_frame_properties`、`etabs_list_area_properties`（名称）+ `etabs_list_database_tables(contains='Section')` 发现并读截面尺寸表 |
| 03.05 | 刚度修正 | TCVN 9386-1:2025 §4.3.1(6)–(7)；TCVN 5574:2018 §5.1.2、资料性附录 E | ● | 抗震弹性分析未作精细开裂分析时，允许对混凝土与砌体相应**弹性弯曲与剪切刚度（$EI, GA$）**取未开裂值的 **0.5**（§4.3.1(7)）；轴向、扭转、质量、重量及风/重力工况刚度分别按项目依据与 TCVN 5574 核对；严查截面级与对象级修正**相乘造成 0.25** 及阶段替换漏错项 | `etabs_list_database_tables(contains='Modifier')` 发现截面/对象修正表；`etabs_read_workflow(name='stage-group-audit')` |
| 03.06 | 质量与重量修正 | TCVN 9386-1:2025 §3.2.4、§4.2.4、§4.3.1(10) | ● | 分别追踪质量修正（影响模态周期与地震惯性力）与重量修正（影响自重与 P-Delta 重力 $P_{tot}$），避免重复放大或漏计 | 截面/对象修正表 + `Mass Source Definition` 表 |
| 03.08 | 刚度异常 | 同 03.05 | ● | 核查近零刚度、刚度突变及重复折减对象的影响方向、阶段与下游 07/08/09 范围 | 同 03.05 + `etabs_query_offline(model_path, dataset='definitions')`（历史文本线索） |

`03.04 材料及截面覆盖`、`03.07 阶段截面替换` 为模型覆盖与施工阶段项（○）。

---

## 04 竖向荷载与质量源

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 04.01 | 自重 | TCVN 2737:2023 第 7 章（§7.1–7.3） | ◐ | 核对结构自重标准值、容重、Self Weight Multiplier 及分项系数 $\gamma_f$（具体表值按原文核对）；避免面荷载与自重乘数重复 | `etabs_list_load_patterns`（名称）+ `Load Pattern Definitions` 实表 + `etabs_get_results(kind='base_reactions', ...)` 重力对账 |
| 04.02 | 附加恒载 | TCVN 2737:2023 第 7 章 | ◐ | 核对面层、隔墙、幕墙、覆土及固定设备标准值与对应 $\gamma_f$ | `etabs_list_database_tables(contains='Load')` 发现面/线荷载与均布荷载集表 |
| 04.03 | 活载 | TCVN 2737:2023 第 8 章（§8.1–8.4） | ◐ | 按功能分区核对标准值、分项系数 $\gamma_f$、面积/楼层折减及长/短期划分；追“模式→工况→组合”防漏项或重复叠加 | `Load Pattern Definitions`、`Shell Uniform Load Sets` 与板指派表、`etabs_get_combination_audit` |
| 04.05 | 特殊区域 | TCVN 2737:2023 第 8 章（车库/设备/屋面/水池/消防车荷载）、第 9 章（吊车，如适用）；QCVN 06:2022/BXD + SĐ 1:2023 第 6 章（消防车道与扑救面承载） | ◐ | 核对**消防车与消防登高扑救面荷载**（轮压/均布等效、动力系数、覆土扩散与组合折减）、车库、设备房、水池、屋面与悬挑区域荷载及作用边界 | `etabs_list_story_areas` + 面荷载表；`safe_list_story_areas` + `safe_get_database_table`（逐板核均布荷载集与面荷载） |
| 04.06 | 质量源 | TCVN 9386-1:2025 §3.2.4、§4.2.4、§4.3.1(10) | ● | 地震惯性质量 $\sum G_{k,j} + \sum \psi_{E,i} Q_{k,i}$，$\psi_{E,i} = \varphi \cdot \psi_{2,i}$；按楼层功能与关联楼层数核 $\varphi$ 与 $\psi_{2,i}$，逐层对账自质量、附加质量与参与荷载，并核模态/地震工况实际引用的质量源（与 P-Delta 重力预加载分开取证） | `Mass Source Definition`、`Mass Summary by Story` 表、`etabs_get_workflow_context` |

`04.04`、`04.07` 为赋值与对账方法项（○）。

---

## 05 风荷载与地震作用

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 05.01 | 风设计输入 | TCVN 2737:2023 §10.1.1（200m/150m 适用范围）、§10.1.6（主风分项 2.1 / 共振涡激 1.0）、§10.2.2（$W_{3s,10} = 0.852 W_0$）；QCVN 02:2022/BXD 表 5.1（$W_0$ 为 3s/20 年风压） | ● | 严防把 QCVN 02 表 5.1 的 20 年基准风压 $W_0$ 直接当 10 年 $W_{3s,10}$ 使用；核对地形类别、$k(z_e)$、$G_f$、体形系数 $c$、建筑高度适用条件（§10.1.1）及主风 2.1 / 共振涡激 1.0 分支与附录 H $\gamma_n$ 施加层级 | `etabs_list_database_tables(contains='Wind')` 发现风荷载定义表与用户风表 |
| 05.02 | 风施加方式 | TCVN 2737:2023 §10.2 | ◐ | 核对迎风/背风/侧风、偏心扭矩、隔板作用点与标高，以及动力/横风/涡激触发条件 | 风荷载定义表、`Diaphragm` 表 |
| 05.03 | 逐层风力 | TCVN 2737:2023 §10.2 | ◐ | 逐方向核对各层风力、作用高度及基底剪力/倾覆弯矩与风计算书的一致性 | `etabs_list_database_tables(contains='Story Forces')` 读 `Story Forces` 表 + `etabs_get_results(kind='base_reactions', ...)` |
| 05.04 | 地震设计输入 | QCVN 02:2022/BXD §6.1 表 6.1；TCVN 9386-1:2025 §3.1.2（场地 A–E 及 S1/S2 专项研究）、§3.2.1、§4.2.5、附录 E（地区谱型） | ◐ | 核对行政区对应的 $a_{gR}$、后果等级与 $\gamma_I$、场地类别（S1/S2 须专项场地地震研究）、附录 E 适用谱型、结构体系与行为系数 $q$ | `etabs_get_spectrum_inputs`（注：`not_collected` 含参数来源）+ 批准地勘/风震计算书 |
| 05.05 | 谱函数和倍率 | TCVN 9386-1:2025 §3.2.2.2（弹性谱 $S_e(T)$ 含阻尼修正 $\eta$）、§3.2.2.5（设计谱 $S_d(T)$ 含 $q$ 与下限 $\beta$） | ● | 严格区分弹性谱阻尼修正 $\eta$ 与设计谱参数；核对函数单位（$g$ 或 $m/s^2$）与工况 SF 乘积，防 $g$、$q$、$\gamma_I$ 漏乘或重复乘除 | `etabs_get_spectrum_inputs`、`etabs_read_workflow(name='spectrum-audit')` |
| 05.06 | 地震工况 | TCVN 9386-1:2025 §4.3.2（偶然偏心 $\pm 0.05 L_i$）、§4.3.3.3.2（CQC/SRSS）、§4.3.3.5（水平 `1.00/0.30` 或 SRSS 及竖向地震条件） | ● | `etabs_get_spectrum_inputs` 不返回阻尼、振型/方向组合与偏心（列在 `not_collected`），必须补读反应谱工况定义表核对全部四项 | `etabs_get_spectrum_inputs` + `etabs_list_database_tables(contains='Response Spectrum')` 读工况定义表 |
| 05.07 | 模态工况 | TCVN 9386-1:2025 §4.3.3.3、§4.3.3.3.1 | ● | 核对 Eigen/Ritz、实际引用质量源、初始刚度状态（是否接重力预加载/开裂刚度）及振型数量 | `etabs_read_workflow(name='modal-report')`、`etabs_get_results(kind='modal', ...)`、`etabs_list_database_tables(contains='Modal')` |
| 05.08 | 地震作用调整 | TCVN 9386-1:2025 §4.3.3.2.2（$F_b = S_d(T_1) m \lambda$）、§3.2.2.5（下限 $\beta a_g$）、§5.2.2 | ◐ | 核查等效静力基底剪力对照、是否人为调整反应谱倍率及是否存在项目专项调幅依据 | `etabs_get_spectrum_inputs`、`etabs_get_results(kind='base_reactions', ...)` |

---

## 06 分析工况与荷载组合

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 06.04 | 组合类型与系数 | TCVN 2737:2023 §6.3–§6.5（基本/特殊组合系数 $\psi_L, \psi_t$）、§10.1.6（主风 2.1 / 涡激 1.0）、附录 H 表 H.1（$\gamma_n$）；TCVN 9386-1:2025 §3.2.4（地震组合 $\psi_{2,i}$） | ● | **严禁混淆 TCVN 2737 的长期/短期组合系数 $\psi_L, \psi_t$ 与 TCVN 9386 地震状况系数 $\psi_{2,i}$**；逐级复算从标准值→模式→工况→组合的总倍率，防重复乘 $\gamma_n$ 或风分项系数 | `etabs_list_load_combinations`（名称）+ `etabs_get_combination_audit` + `Load Combination Definitions` 表 |
| 06.06 | 用途与口径 | TCVN 2737:2023 第 6 章、附录 G；TCVN 9386-1:2025 §3.2.4、§4.3.3.5；QCVN 06:2022/BXD + SĐ 1:2023（耐火计算偶然组合，如适用） | ◐ | 区分 ULS 基本组合、地震特殊组合（$\sum G_k + A_{Ed} + \sum \psi_{2,i} Q_{k,i}$）、SLS 风位移/挠度/裂缝组合、抗拔/施工专项，以及开展结构抗火计算时的火灾偶然设计组合 | `etabs_get_combination_audit`、`etabs_read_workflow(name='unrun-case-impact')` |

`06.01`、`06.02`、`06.03`、`06.05`、`06.07`、`06.08` 为分析状态与设计选用项（○）。

---

## 07 整体指标与稳定

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 07.01 | 周期与振型 | TCVN 9386-1:2025 §4.3.3.2.1 式（4.4）、§4.3.3.3 | ● | ELF 仅适用于竖向规则且 $T_1 \le \min(4T_C, 2.0\text{s})$；超限时须用空间反应谱法或规范允许的非线性分析方法 | `etabs_get_results(kind='modal', ...)`、`etabs_read_workflow(name='modal-report')`、`etabs_get_global_results_summary`（已有导出） |
| 07.02 | 累计质量参与 | TCVN 9386-1:2025 §4.3.3.3.1(3)、§4.3.3.3.1(5) | ● | 常规路径（任选其一）：各方向有效质量累计 **≥ 90%** **或** 计入所有有效质量 > 5% 的振型；空间模型常规条件难以满足时，可按 §4.3.3.3.1(5) 兜底路径（同时满足 $k \ge 3\sqrt{n}$ 且 $T_k \le 0.20\text{s}$）。底稿须写明采用路径与各向覆盖 | `etabs_list_database_tables(contains='Participating Mass')` 读原生 `Modal Participating Mass Ratios` 表（注：`etabs_read_binary_modal` 仅给特征值与周期，不返回参与质量） |
| 07.03 | 层位移和位移角 | TCVN 9386-1:2025 §4.3.4（$d_s = q_d d_e$ 及弹性谱上限/条件）、§4.4.3.2（$d_r \nu \le \alpha h$）、§4.4.2.7（防碰撞）；TCVN 2737:2023 第 11 章及附录 G（风位移） | ◐ | 地震限损按 §4.3.4 核位移恢复与 $q_d$ 条件，乘 $\nu$（按后果等级核实）对照 0.005h / 0.0075h / 0.010h；风位移按 TCVN 2737 附录 G 对应结构类型核全楼与相邻层限值；联动核查抗震缝净距与填充墙变形协调 | `etabs_get_drift_summary`、`etabs_read_workflow(name='story-drift')`、`etabs_get_results(kind='story_drifts', ...)`、`etabs_get_global_results_summary` |
| 07.04 | 扭转与平面不规则 | TCVN 9386-1:2025 §4.2.3.2、§4.3.6（填充墙不均匀布置引起的扭转与短柱效应） | ● | 核对 $e_0 \le 0.30 r$、$r \ge l_s$、凹凸与开洞比例；若存在严重不对称填充墙，须按 §4.3.6 核查扭转加剧与局部短柱效应 | `etabs_list_database_tables(contains='Drift')` / `(contains='Rigidity')` 读 `Story Max Over Avg Drifts` 与 `Centers of Mass and Rigidity` |
| 07.05 | 层剪力与剪重比 | TCVN 9386-1:2025 §4.3.3.2.2、§3.2.2.5 | ◐ | 核对基底剪力与等效静力法/设计谱下限 $\beta a_g$ 的合理性；逐层 $V_i/W_i$ 保留为诊断与项目专项指标 | `Story Forces` 表 + `etabs_get_results(kind='base_reactions', ...)`；`etabs_build_offline_story_metrics` 仅作静力诊断筛查 |
| 07.06 | 层刚度和竖向不规则 | TCVN 9386-1:2025 §4.2.3.3、§4.3.6（竖向填充墙缺失软层）、第 5 章转换支承限制 | ● | 核查侧向刚度/质量突变、收进比例、抗侧构件连续性（含转换层）及首层空旷/填充墙缺失引发的软弱层效应 | `etabs_list_database_tables(contains='Stiffness')` 读 `Story Stiffness`；`etabs_build_offline_story_metrics` / `etabs_calculate_offline_metrics` 仅作静力诊断 |
| 07.07 | P-Delta 与稳定 | TCVN 9386-1:2025 §4.4.2.2、式（4.28） | ● | $\theta = \dfrac{P_{tot} \cdot d_r}{V_{tot} \cdot h}$：$\le 0.10$ 可忽略；$0.10 < \theta \le 0.20$ 允许按 $\frac{1}{1-\theta}$ 放大；$0.20 < \theta \le 0.30$ 须显式二阶；$>0.30$ 不允许。详见 [逐层 P-Delta 专项](p-delta-audit.md) | 读同源 `Story Definitions`、`Story Forces`、`Story Max Over Avg Drifts` 表；`etabs_build_offline_story_metrics` 仅作静力诊断筛查，不得直接当规范结论 |

`07.08 分析异常` 为求解诊断项（○）。

---

## 08 构件设计与超限

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 08.01 | 设计依据与覆盖项 | TCVN 5574:2018 第 5/8/10 章；TCVN 9386-1:2025 第 5 章 | ◐ | 记录当前 ETABS 版本、框架/剪力墙设计模块实际选用的规范选项、显示参数与覆盖项；当软件内嵌规范与 TCVN 5574/9386 存在口径差异时，明示适用边界与外部补算项 | `etabs_list_database_tables(contains='Design')` 发现并读 Design Preferences 与 Overwrites 实表 |
| 08.03 | 梁 | TCVN 5574:2018 §5.2.3、§5.2.4、§8.1.2、§8.1.3、**§8.1.4（抗扭）**、§10.3；TCVN 9386-1:2025 §5.4.3.1（DCM）/ §5.5.3.1（DCH） | ● | 核对正截面受弯、斜截面抗剪、**§8.1.4 弯剪扭**（注意 §8.1.5 为局部受压）、纵筋配筋率及抗震 DCM/DCH 梁端塑性铰区能力设计剪力与构造 | 发现精确 Concrete Beam Design Summary 表键后读表；大表优先复用同源快照，新建 `etabs_capture_table_snapshot` 时记录筛选、落盘与行数并 `etabs_read_table_snapshot` 翻页 |
| 08.04 | 柱 | TCVN 5574:2018 §5.2.3、§5.2.4、§8.1.2（计算长度 $l_0$、长细比 $\lambda$ 与纵向弯曲系数 $\eta$）、§8.1.3、§10.3、§10.4；TCVN 9386-1:2025 §5.4.3.2（DCM）/ §5.5.3.2（DCH） | ● | 核对 PMM、$l_0$ 与二阶放大 $\eta$（$\lambda > 14$ 须计入）、抗剪与核芯区；**主要抗震柱**核轴压比 $\nu_d = N_{Ed}/(A_c f_{cd})$（DCM ≤0.65，DCH ≤0.55，明示 $f_{cd}$ 材料口径）及强柱弱梁 $\sum M_{Rc} \ge 1.3 \sum M_{Rb}$ | 发现精确 Concrete Column Design Summary 表键后读表或同源快照翻页 |
| 08.05 | 墙肢 | TCVN 5574:2018 §8.1.2、§8.1.3、§10.4；TCVN 9386-1:2025 §5.4.3.4（DCM）/ §5.5.3.4（DCH）、§5.4.3.5（大型少筋墙） | ● | 核对墙肢压弯、能力设计抗剪放大、**主要抗震延性墙**轴压比（DCM ≤0.40，DCH ≤0.35，明示 $f_{cd}$ 口径）与约束边缘构件；抗剪/高度异常联动 `wall-pier-diagnosis` | 发现精确 Shear Wall Pier Design Summary 表键 + `etabs_read_workflow(name='wall-pier-diagnosis')` + `etabs_list_pier_labels` |
| 08.06 | 连梁 | TCVN 5574:2018 §8.1.2、§8.1.3、§10.3；TCVN 9386-1:2025 §5.5.3.5 | ● | 核对联肢墙连梁跨高比 $l/h$ 与剪应力条件（是否须配交叉斜筋及约束箍筋）；核实杆梁 vs 壳连梁建模口径与内力取值 | 发现精确 Shear Wall Spandrel Design Summary 表键 + `etabs_list_spandrel_labels` |
| 08.07 | 正常使用、耐火与构造 | TCVN 5574:2018 §5.1、§8.2（裂缝/变形）、§10.3、§10.4；TCVN 2737:2023 第 11 章及附录 G（挠度）；**QCVN 06:2022/BXD + SĐ 1:2023 表 4、附录 F（耐火保护层/轴距与防脱落构造）** | ◐ | 核对裂缝宽度、长期挠度（附录 G 替代原 5574 附录 M）、锚固搭接；**消防防火维度**：保护层厚度须取 `TCVN 5574 §10.3`（耐久性）与 `QCVN 06 附录 F`（耐火极限 R/REI）**两者较大值**，并与 03.03 最小截面尺寸同时满足；高耐火等级核查护筋防脱落附加网/副筋 | 计算书、配筋图、`safe_get_database_table`（板挠度） |
| 08.08 | 超限报告 | TCVN 5574:2018 §5.2、§10.3、§10.4；TCVN 9386-1:2025 第 5 章 | ◐ | 按设计所需配筋率（%）、适用上限、控制组合与楼层平面逐构件核查，见 [构件超限核查工作流](../../etabs-workflow/references/member-design-exceedance.md) | 复用同源快照或按需新建 `etabs_capture_table_snapshot` + `etabs_read_table_snapshot` |

`08.02` 为设计状态核查项（○）。

---

## 09 转换层与跨软件传力

| 子项 | 主题 | 规范与条文 | 状态 | 条文核心要点与判据 | ETABS / SAFE MCP 核对入口 |
|---|---|---|---|---|---|
| 09.05 | 局部受力 | TCVN 9386-1:2025 第 5 章转换支承限制（**先核体系是否允许**）；TCVN 5574:2018 §8.1.6（冲切）、§8.1.2–§8.1.5（弯/剪/扭/§8.1.5 局压）；**QCVN 06:2022/BXD + SĐ 1:2023 表 4、附录 F（转换主构件耐火极限）** | ● | **先核抗震体系与转换支承合法性，再核局部抗力**：冲切核对距加载区边缘 **$0.5 h_0$** 的基本控制周长、有抗冲切筋时的外围周长、边柱/角柱/墙端/洞口扣除、单双向不平衡弯矩及荷载截取边界；转换深梁/厚板核弯剪扭、局压（§8.1.5）及壳网格/积分截面位置敏感性；**防火核查**承托多层的转换梁/板/柱/墙须满足主承重构件最高 R/REI 要求，不得降格按一般楼板取值 | `safe_list_database_tables` 发现冲切/支承反力/挠度/荷载表 + `safe_get_database_table`；ETABS 侧经发现的截面力/反力表对账（`etabs_read_binary_reactions` 仅限已识别静力工况且时效未确认，`etabs_recover_binary_frame_forces`/`shell_forces` 为实验性离线恢复，不得直接作合规证据） |

`09.01–09.04`、`09.06–09.08` 为转换层建模、传力平衡（须同工况/同步骤/同边界/同参考点）与跨软件核对项（○）。

---

## 10 校审结论与整改复核

`10.01–10.08` 为校审判定、证据归档、问题分级与整改复核流程（○），按 [判定与交付](../SKILL.md#判定与交付) 执行。`10.05` 以整改要求与验收条件为入口，保持只读不解锁边界。

---

## 结构消防防火专项核对表（越南体系速查）

| 核查项 | 对应规范条文 | 关联子项 | 关键审图要点 |
|---|---|---|---|
| 建筑耐火等级与构件 R/REI 指标 | `QCVN 06:2022/BXD + SĐ 1:2023` 表 4 | 01.04 / 08.07 | 明确耐火等级（I–V 级）及柱、承重墙、主次梁、楼板、防火墙、楼梯间墙、转换构件各自的 R / REI / EI 分钟要求 |
| 混凝土最小截面尺寸 | `QCVN 06` 附录 F（表 F.1 墙、F.3/F.4 梁、F.5/F.6 柱、F.9/F.10 普通及预应力板） | 03.03 / 08.07 | 区分骨料类型、受火面数（柱 4 面 vs 1 面、梁 3 面等），截面尺寸与保护层须**同时满足**；附录 F 仅适于表列静定条件 |
| 保护层与防脱落构造 | `QCVN 06` 附录 F + `TCVN 5574:2018` §10.3 | 08.07 | 实配保护层取耐火与耐久较大值；保护层偏厚或高耐火等级时核查防爆裂/防脱落附加钢筋或抹灰/防火涂层做法 |
| 转换主构件耐火保护 | `QCVN 06` 表 4 + 附录 F | 03.03 / 09.05 | 转换梁/板/框支柱承托上部多楼层时，按主承重框架/竖向承重构件最高 R 级校核，严禁套用普通楼板 REI |
| 消防车与登高扑救面荷载 | `TCVN 2737:2023` 第 8 章 + `QCVN 06` 第 6 章 | 04.05 | 核对消防车道/扑救场地顶板荷载标准值、轮压/均布等效、覆土扩散、动力系数与分项组合系数 |
