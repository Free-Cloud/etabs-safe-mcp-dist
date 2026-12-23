# 离线内力与指标

## 数据语义与时效

区分已存数值直接解码、用二进制位移恢复内力、历史显示表、自行计算指标。它们都可离线，但来源不同。接口返回 `experimental` 或 `freshness=unknown` 时原样报告；有分析完成时间、名称匹配或本次文件指纹，均不能追认当前EDB的结果有效。

`etabs_check_binary_provenance(model_path)` 将二进制静力工况名及模态名与独立LOG对照，保存文件指纹和日志完成时间。历史单模型样本中 33 个静力标签及 MODAL 均在日志出现；这不证明二者属于同一次分析。后续验证时需绑定分析前后模型身份及结果证据，而不是比较文件时间新旧。

核验结果还包含日志实际求解状态、单位声明及矩阵规模。文本PRESET/PDELTA设置不能覆盖日志中的零初始应力记录。矩阵维度 `status` 有四态：`unavailable`（缺文件）、`unknown_layout`（矩阵头未识别）、`different_numbering_ranges`（数量冲突，禁止相乘）、`dimensions_match_only`（仅数量一致，仍需独立映射验证）。

## ETABS 23.3.1 原生离线构件内力与设计包络

本机相邻安装 `ETABS_SAFE_SlabImporter` 与 ETABS 23.3.1 DLL（可通过 `ETABS_INSTALL_DIR` 或 `lib_dir` 指定）时，优先使用以下纯离线原生工具（自动隔离只读副本，输出须在模型目录外，恒返回 `freshness=unknown`）：

### 原生内力与设计结果

离线板带内力优先调用 `etabs_export_native_strip_forces(model_path, story, output_csv, combinations=None, strip='', envelope=False)`。填写绝对 EDB 路径、单层名称和模型目录外的新 CSV 路径；省略 combinations 表示全部 Slab 组合，指定时传名称列表。默认输出逐站 Before/After、Max/Min 或 Last Step、有符号 P/V2/T/M3；envelope=true 输出 SlabProcessor 1000 mm 分段包络。仅限本机相邻 ETABS_SAFE_SlabImporter、ETABS 23.3.1、kN/m、单段板带及直接工况 Linear Add。读取 EDB、.$et，自动隔离并仅校验 .msh、.Y、.Y_、.Y_1、.Y00、.Y04、.Y08、.Y0B，未变化时复用指纹。来源是 CSI 原生模块基于已存分析结果动态恢复，不是直接解码已存表。报告 freshness=unknown 和组件警告；缺件或不支持时停止，不启动、解锁、重算模型，不以设计控制值或自算壳力积分代替。

- `etabs_export_native_member_design(model_path, output_zip, story='', pier='', lib_dir='')`：只读解析磁盘 EDB 内已保存的柱 `ConcreteEnvelopeData`（`columns.csv`、`column_stations.csv`）（含楼层、标签、截面、测站、AA/AP/SR/Asmin/轴压比及抗剪配筋）、梁 `ConcreteEnvelopeData`（`beams.csv` + `beam_stations.csv`，含顶底纵筋 `At/Ab/AtReq/AbReq`、抗剪 `Av`、抗扭 `AstTorsion/AslTorsion` 与超限标记 `Ifail`）、墙肢 `WallEnvelope v16`（`pier_ends.csv`、`pier_legs.csv`）（含整墙纵筋率/当前配筋率/应力比、LLRF、逐墙段抗剪配筋与控制组合、边缘构件参数）及连梁 `SpandrelEnvelope v3`（`spandrels.csv`，含左右端纵筋 `at/ab`、抗剪 `Av/Ah`、斜向钢筋 `Avd`、`LOverH`、`Thick`/`Depth` 与 `LLRF`）；未完成构件在 `coverage` 中明确标记 `not_done`/`no_envelope`，绝不输出零配筋。
- `etabs_export_native_pier_leg_forces(model_path, story, pier, output_csv, case='', combo='', combos=None, apply_llrf=False, whole_pier_csv='', lib_dir='')`：基于隔离副本调用原生 `ReadGroupResults` + `FillCombosforRecovery`（壳单元 + 跨截面自动边约束）提取组合墙各独立墙段（Pier Leg）顶底六分量内力；支持单工况、单组合、多组合批量或 `combos=['@all']`（一键导出全部可用组合，共享一次 MSH 加载），覆盖反应谱（Max/Min）、非线性施工阶段、包络与嵌套组合；`apply_llrf=True` 时在组合恢复前按 `WallOverwrite` LLRF 折减组合树内的可折减活载以对齐 `WallEnvelope` 墙段设计内力；传 `whole_pier_csv` 时同步输出整墙形心、局部轴角与六分量。
- `etabs_export_native_column_forces(model_path, output_csv, case='', combo='', combos=None, story='', side=0, apply_llrf=False, llrf=None, lib_dir='')`：基于隔离副本调用原生 `ReadFrameForceResults` + `FillCombosforRecovery` 批量提取柱底/柱中/柱顶（`RD=0, 0.5, 1`）六分量内力，关联 EDB 柱楼层、标签与截面，支持单工况、单组合、多组合批量或 `combos=['@all']`（共享一次 MSH 加载），覆盖反应谱（Max/Min）、非线性施工阶段、包络与嵌套组合；`apply_llrf=True` 时须显式传入柱活载折减系数 `llrf∈(0, 1.0]`（EDB `Frame` 不缓存逐柱 LLRF，可按模型 `LLRFCurve` 或 ETABS 柱设计取值），在组合恢复前仅对组合树内可折减活载乘以 `llrf`。
- `etabs_export_native_beam_forces(model_path, output_csv, case='', combo='', combos=None, story='', side=0, apply_llrf=False, llrf=None, lib_dir='')`：同路线批量提取梁各分析子段起点/跨中/终点（`RD=0, 0.5, 1`，线性插值输出逐站 `x/y/z` 坐标）六分量内力，关联 EDB 梁楼层、标签与截面，支持单工况、单/多组合及 `combos=['@all']` 与显式 `apply_llrf=True, llrf=...`。
- `etabs_export_native_spandrel_forces(model_path, story, spandrel, output_csv, case='', combo='', combos=None, apply_llrf=False, lib_dir='')`：基于隔离副本调用原生 `ReadGroupResults` + `FillCombosforRecovery` 提取水平壳单元、杆单元及混合连梁（`WallSection obj_types⊆{2,3}`，拒绝非水平斜连梁）Left/Right 两端六分量内力；支持单工况、单/多组合及 `combos=['@all']`；`apply_llrf=True` 按 `SpandrelOverwrite` 缓存 LLRF 折减组合树内可折减活载。

## 组合墙试算与 PROKON

- 组合墙离线试算使用 `etabs_design_composite_pier_offline(model_path, story, pier, output_dir, template='', native_design='', expand_mode='legacy', generate_calcsheet=True)`。输出目录必须新建在模型目录外，默认从同名 `.$et`（其次 `.e2k`）读取墙设计组合和墙面材料，按顶底 Z 取层高。一次恢复分肢与整墙，默认 `apply_llrf=True`。也可复用同指纹、同折减的 `forces_csv` 与 `whole_pier_csv`，后者可由 `etabs_export_native_pier_leg_forces` 同名选项同步导出。原生设计 ZIP 或带整墙面积的 CSV 按端对照纵筋和逐肢水平筋。
- TCVN 5574:2018 分肢矩形面内初算，按超静定、计算长度等于层高、φL=2、忽略钢筋刚度、短期受压钢筋强度、工作系数 0.85、端筋合力点 60 mm。竖筋 0.25%、水平筋 max(0.2%, 竖筋率/4) 为项目下限。极值步按四角试算，轴压比 0.6 仅预警，超适用域或斜压超限不得判通过。腹筋、端筋仅供选型，复核交叠、排布、平面外和抗震约束。

### GenCol 与双口径计算书

- 整墙 PROKON GenCol `.C13` 导出支持两种工况模式：`expand_mode='compact'`（**仅用于 PROKON 辅助复核**，按 `P / M2 / M3` 极值及双向偏压控制来源保留真实顶底弯矩符号，约 12–16 工况，实测 GenCol 约 90–115s 算完；注意该初筛不构成 3D 完整凸包，**配筋选型与终验必须始终跑全量组合**）与 `expand_mode='legacy'`（兼容旧 C# 工具，约 160 工况，复杂截面在 GenCol 易卡死）。`Eurocode 2 - 2004` 模式下 GenCol 将 `.C13` 的 `fcu ~u(MPa)` 字段直接按圆柱体 `fck` 读取（如 TCVN `B55` 对应 EC2 `C45/55`，`fck = 45 MPa`），且 GenCol 默认 `αcc = 1.00`（若需在 GenCol 内严格等效 TCVN `Rb·γb = 25.5 MPa`，等效输入为 `fck_eq = 38.25 MPa`，否则以离线双口径计算书的 `αcc = 0.85` / TCVN 结果控制）；导出的 `.C13` `Designation` 列须写入真实 ETABS 组合名。仅写已核对的公制 GenCol W3.0.18 第二版文本模板（含完整 `GENERAL` 与 `LOADS (ULTIMATE LIMIT STATE)` 表头），原样保留截面、钢筋和规范。当提供 `template` 生成 `.C13` 且 `generate_calcsheet=True` 时自动调用 `etabs_generate_prokon_calcsheet` 输出带截面配筋图与 Mx-My / N-Mx 相互作用曲线的离线斜中性轴精确解析多边形 PMM 计算书 `calcsheet.docx`（TCVN 5574:2018 按 §6.2.2 限 `Rsc <= 400 MPa`，TCVN 材料等级省略时由 `.C13` 的 `fcu/fy` 映射、显式传入时强制与 `.C13` 核验一致，拒绝静默按错误标号验算；与 EC2-2004 双口径，轴力残差 `< 1 kN`），也可直接对已有 `.C13` 单独调用 `etabs_generate_prokon_calcsheet(c13_path, output_docx, ...)`。该离线计算书未计二阶效应，不等同于正式授权 PROKON GenCol 官方打印件，必须另核模板适配性、二阶效应及完整组合。

### 实模排筋与详图

- 组合墙实模试配排筋、TCVN 9386:2012 构造筛查与工程级详图生成使用 `etabs_detail_composite_wall_offline(legs_csv, whole_csv, output_dir, ductility_class, design_csv=None, seismic_combos=None, target_dc=0.95, super_high_rise=True, outline_source='etabs_model_legs', ...)`：
  - **延性等级强制确认**：调用前必须先向用户或项目计算书确认 `ductility_class`（`'DCL'` / `'DCM'` / `'DCH'`），严禁自行假设或默认。
  - **全同端精确 PMM 与构造规则**：对 `whole.csv` 全部不同轴力 `N` 逐一精确求解斜中性轴解析多边形（不做近邻切片初筛漏算）；`super_high_rise=True` 时强制执行超高层最小钢筋直径（暗柱箍筋 `>= Φ10` 且 `>= 0.25 d_bL`；暗柱纵筋 `>= Φ16` 且 `<= b_w/10`；腹板竖筋 `>= Φ12`；水平分布筋 `>= Φ10`）、箍筋及水平筋间距 `>= 100 mm` 且按 **10 mm 模数**取值（如 `200/180/150/120/100`，禁用 `75/125/175`）；边缘构件（暗柱）实际肢长尺寸按 **10 mm 模数**向上取整（外皮齐平，仅微调内侧腹板交界边）；复合暗柱（T/L/Z形）箍筋间距自动协调为不大于其相连各墙肢水平分布筋间距的统一值；腹板配筋文字按平法标准 `V=D16@200(2), H=D10@200(2)` 标注。
  - **复合暗柱与工程制图门禁**：T/L/Z 形相交暗柱自动合并为整体复合边缘构件，严禁拆碎短翼缘；所有暗柱封闭箍必须拉通至混凝土外皮（`cover + hd/2`，入口强制 `cover_mm >= 35`），拉筋严格锚在实配纵筋中心（误差 `<= 0.5 mm`）；**整肢划为暗柱（无腹板区）的墙肢，其实画封闭箍筋必须直接满足该肢抗剪水平筋面积需求（自动按 `hoop_grade` 对应 `Rsw` 折算并升径/加密）**；逐行校验 `legs/whole/design.csv` 楼层/墙号/指纹一致（拒绝跨层/跨墙借用或留空绕过）；DXF 单位 `$INSUNITS=4`（mm），配角点锚定三道外部原生 `DIMENSION` 标注、内腔局部标注、翻样表 `rebar_schedule.csv` 及多面板 PNG 预览图，文字压墙/互压/碰筋/溢出全纳入 `checks_status` 阻断门禁。
  - **轮廓来源边界**：当前接口仅接受 `outline_source='etabs_model_legs'`（基于 `legs.csv` 重建轮廓，拒绝无 CAD 几何输入时冒标 `cad_dwg_aligned`）；**出图前/后必须向用户提示是否需按建筑/结构 CAD 墙体轮廓（DWG/DXF）对齐复核**；若 CAD 几何与 ETABS 模型存在显著差异，必须先同步更新 ETABS 模型并重算内力后再签发正式施工图。

## 实验性恢复与派生指标

原生工具优先。以下方法只在目标量和适用边界相符时使用，不能用端节点力代替截面内力。

### 矩形梁柱两端力

调用 `etabs_recover_binary_frame_forces(model_path, export_dir, case, elements)`，每次1至100个明确求解器框架单元。返回I、J端全局F1/F2/F3/M1/M2/M3；不是任意站点截面内力。二进制提供位移、材料、截面、自重及分布荷载；文本提供工况到荷载模式及简单线性组合映射，四张历史输入表筛查端部条件。不读取历史参考内力作为计算输入，不连接ETABS。

只支持已核验的全局 Z 向荷载编码（`direction_code=23`），且只覆盖自重与分布荷载两类记录，其他方向和荷载类别直接拒绝；释放、刚域、对象偏移/修正、非矩形截面、非线性及嵌套组合同样拒绝，组合条目格式不完整时整次拒绝，不能忽略部分荷载继续输出。端部自重最短1%区段规则只在历史单模型样本上对照过。返回实验标记、原始单位、来源指纹及未知时效，不能作为跨模型通用结果。

历史单模型样本验证（非当前模型状态）：真实 MCP 入口在 WY_0.85 和 CB1 下各取 100 单元，2400 个端力分量全部匹配历史显示表，耗时分别 3.246 秒和 3.589 秒。验证使用禁止在线访问的服务对象。这是二进制位移恢复内力，不是读取已存内力块。

### 矩形壳八分量

调用 `etabs_recover_binary_shell_forces(model_path, case, elements)`，elements为1至100个不重复的求解器单元名。返回各单元四角的F11、F22、F12、M11、M22、M12、V13、V23，使用壳局部轴、未作节点平均、求解器原始单位。不把单位未确认的数据自动转换为显示单位。

方法从Y_读取几何、材料、膜和弯曲厚度，从Y00读取指定静力位移，再恢复内力；不连接ETABS。三角形、非正向矩形、翘曲、未知截面或无显式局部坐标会拒绝。当前入口不支持组合；CB1脚本验证是按文本线性叠加，不能当独立原生组合块。

历史单模型样本验证（非当前模型状态）：目录中 31893 个单元满足几何和截面筛选，按目录等距取 120 个，两个工况共 7680 个角点分量与历史显示表吻合。单次入口上限为 100 个单元，上述 120 个样本是分批验证的累计，不是单次调用。尚未验证全部合格单元或另一模型，也没有证明厚壳公式。不得将这些角点内力直接汇总为楼层合力；线约束、截面位置和统计对象口径仍需核验。

教学调用结构（执行时替换为实际已确认模型、工况及单元名）：

```json
{"model_path":"G:\\项目\\模型.edb","case":"已确认静力工况","elements":["已确认单元名"]}
```

### 专用楼层指标

已有位移及质量核验证据时，调用：

```json
{"export_dir":"完整导出目录","drift_evidence":"位移核验证据.json","gravity_case":"已明确重力工况或组合","direction":"Y","gravity_acceleration":9.80665,"binary_mass_evidence":"质量核验证据.json"}
```

工具为 `etabs_build_offline_story_metrics`。它不重新导出表格，也不自动补齐缺少的工况。前置校验：`export_dir` 须含 `progress.json` 且 `completed=true`，模型单位须为 kN/m；`drift_evidence` 文件须有 `passed=true`、`failed` 为假，且模型路径与清单一致。不满足时工具直接报错，不是返回空指标。位移来自已核验上下层刚性隔板、换算至同一平面位置后的差；质量可来自K_J证据，楼层力仍来自历史Story Forces表。质量与位移的EDB/Y/Y_/Y00/Y05联合指纹必须一致；这只证明证据相容，不证明分析有效。

带文本标高的新质量证据可使计算阶段不再读取历史楼层定义和质量表：按实际标高累计重量，并与位移证据交叉核对层高。仍读取历史楼层力，原始证据的独立对照依赖不因此消失。

输出分段连续楼层的 `|V/Δu|`、`K下/K上`、`|V|/W以上`、`P以上|Δu|/(|V|h)`。缺失楼层断开计算链，不跨缺层算刚度比。历史单模型样本为 42 层、两段完成诊断组装，TC 半刚隔板等未覆盖。若日志明确且一致声明kN、m、秒，质量单位可按维度推导为kN·s²/m；无日志单位证据时仍保留假设。日志与当前结果的时效绑定另行判断，不能因单位匹配取消未知时效；未经确认的静力组合不是自动认可的地震设计重力组合，不输出规范合格结论。

若用户已提供完整、有来源且归一kN/m的输入JSON，直接使用 `etabs_calculate_offline_metrics(input_path)`（仅 `signed_static`）。零分母返回未定义，不能补零；最大节点漂移不能替代未经确认的楼层代表位移。

### 纯标准库 EDB 梁设计包络（尚无可用结果）

调用 `etabs_read_binary_beam_design(model_path)`。它只用 Python 标准库（仅 ETABS 23.3.1）读取 EDB 头部与 gzip 载荷，用同目录 `.$et` 楼层表核对楼层名称与顺序，统计 Frame 标签与 `ConcreteEnvelopeData` 标签出现次数，返回 EDB 与 `.$et` 的文件名、大小、修改时间与 sha256 及读取期间一致性；不加载 CSI DLL、不连接 ETABS、不读取 CSV。

当前版本 `layout_verified=false`：记录边界与 `ConcreteEnvelopeData v12` 的字段对齐尚未通过往返验证，因此只要模型出现梁包络就返回 `loaded=false`、`rows=[]`、`error_code=layout_unverified`，`message` 说明拒绝原因；计数、指纹与读数都不是设计结果。无法识别任何 Frame 记录时报 `frames_unrecognized`，不得据此判为“没有梁包络”；仅当 `Frame` 存在且无梁包络时才返回 `status=empty`。其他错误码：`not_edb`、`missing_text_model`、`edb_version_unsupported`、`partition_invalid`、`edb_payload_invalid`、`story_catalog_unrecognized`、`text_story_table_missing`、`story_mismatch`、`story_order_mismatch`。

验证完成前不得用 `etabs_export_native_member_design` 的梁结果、`etabs_export_native_beam_forces` 的内力或位移恢复值替代本工具输出；用户询问离线梁配筋时应明确说明当前只能走须本机 DLL 的原生路线，或等待字段对齐验证。

## 新解析的边界

K_G、K_I、K_E的自由度映射已在历史单模型样本上完成位移验证，可恢复内部方程位移，但尚未完成矩阵及内力解码。该样本中 TC 仅 5 个节点参与的刚性平面约束不能代表整层半刚性隔板。壳荷载记录须保留重复项及符号：膜单元荷载可能转移，重叠对象可能累加荷载，不能把缺项补回原板或将重复值减半。
