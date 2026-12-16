# 离线内力与指标

## 数据语义与时效

区分已存数值直接解码、用二进制位移恢复内力、历史显示表、自行计算指标。它们都可离线，但来源不同。接口返回 `experimental` 或 `freshness=unknown` 时原样报告；有分析完成时间、名称匹配或本次文件指纹，均不能追认当前EDB的结果有效。

`etabs_check_binary_provenance(model_path)` 将二进制静力工况名及模态名与独立LOG对照，保存文件指纹和日志完成时间。历史单模型样本中 33 个静力标签及 MODAL 均在日志出现；这不证明二者属于同一次分析。后续验证时需绑定分析前后模型身份及结果证据，而不是比较文件时间新旧。

核验结果还包含日志实际求解状态、单位声明及矩阵规模。文本PRESET/PDELTA设置不能覆盖日志中的零初始应力记录。矩阵维度 `status` 有四态：`unavailable`（缺文件）、`unknown_layout`（矩阵头未识别）、`different_numbering_ranges`（数量冲突，禁止相乘）、`dimensions_match_only`（仅数量一致，仍需独立映射验证）。

## 矩形梁柱两端力

调用 `etabs_recover_binary_frame_forces(model_path, export_dir, case, elements)`，每次1至100个明确求解器框架单元。返回I、J端全局F1/F2/F3/M1/M2/M3；不是任意站点截面内力。二进制提供位移、材料、截面、自重及分布荷载；文本提供工况到荷载模式及简单线性组合映射，四张历史输入表筛查端部条件。不读取历史参考内力作为计算输入，不连接ETABS。

只支持已核验的全局 Z 向荷载编码（`direction_code=23`），且只覆盖自重与分布荷载两类记录，其他方向和荷载类别直接拒绝；释放、刚域、对象偏移/修正、非矩形截面、非线性及嵌套组合同样拒绝，组合条目格式不完整时整次拒绝，不能忽略部分荷载继续输出。端部自重最短1%区段规则只在历史单模型样本上对照过。返回实验标记、原始单位、来源指纹及未知时效，不能作为跨模型通用结果。

历史单模型样本验证（非当前模型状态）：真实 MCP 入口在 WY_0.85 和 CB1 下各取 100 单元，2400 个端力分量全部匹配历史显示表，耗时分别 3.246 秒和 3.589 秒。验证使用禁止在线访问的服务对象。这是二进制位移恢复内力，不是读取已存内力块。

## 矩形壳八分量

调用 `etabs_recover_binary_shell_forces(model_path, case, elements)`，elements为1至100个不重复的求解器单元名。返回各单元四角的F11、F22、F12、M11、M22、M12、V13、V23，使用壳局部轴、未作节点平均、求解器原始单位。不把单位未确认的数据自动转换为显示单位。

方法从Y_读取几何、材料、膜和弯曲厚度，从Y00读取指定静力位移，再恢复内力；不连接ETABS。三角形、非正向矩形、翘曲、未知截面或无显式局部坐标会拒绝。当前入口不支持组合；CB1脚本验证是按文本线性叠加，不能当独立原生组合块。

历史单模型样本验证（非当前模型状态）：目录中 31893 个单元满足几何和截面筛选，按目录等距取 120 个，两个工况共 7680 个角点分量与历史显示表吻合。单次入口上限为 100 个单元，上述 120 个样本是分批验证的累计，不是单次调用。尚未验证全部合格单元或另一模型，也没有证明厚壳公式。不得将这些角点内力直接汇总为楼层合力；线约束、截面位置和统计对象口径仍需核验。

教学调用结构（执行时替换为实际已确认模型、工况及单元名）：

```json
{"model_path":"G:\\项目\\模型.edb","case":"已确认静力工况","elements":["已确认单元名"]}
```

## 专用楼层指标

已有位移及质量核验证据时，调用：

```json
{"export_dir":"完整导出目录","drift_evidence":"位移核验证据.json","gravity_case":"已明确重力工况或组合","direction":"Y","gravity_acceleration":9.80665,"binary_mass_evidence":"质量核验证据.json"}
```

工具为 `etabs_build_offline_story_metrics`。它不重新导出表格，也不自动补齐缺少的工况。前置校验：`export_dir` 须含 `progress.json` 且 `completed=true`，模型单位须为 kN/m；`drift_evidence` 文件须有 `passed=true`、`failed` 为假，且模型路径与清单一致。不满足时工具直接报错，不是返回空指标。位移来自已核验上下层刚性隔板、换算至同一平面位置后的差；质量可来自K_J证据，楼层力仍来自历史Story Forces表。质量与位移的EDB/Y/Y_/Y00/Y05联合指纹必须一致；这只证明证据相容，不证明分析有效。

带文本标高的新质量证据可使计算阶段不再读取历史楼层定义和质量表：按实际标高累计重量，并与位移证据交叉核对层高。仍读取历史楼层力，原始证据的独立对照依赖不因此消失。

输出分段连续楼层的 `|V/Δu|`、`K下/K上`、`|V|/W以上`、`P以上|Δu|/(|V|h)`。缺失楼层断开计算链，不跨缺层算刚度比。历史单模型样本为 42 层、两段完成诊断组装，TC 半刚隔板等未覆盖。若日志明确且一致声明kN、m、秒，质量单位可按维度推导为kN·s²/m；无日志单位证据时仍保留假设。日志与当前结果的时效绑定另行判断，不能因单位匹配取消未知时效；未经确认的静力组合不是自动认可的地震设计重力组合，不输出规范合格结论。

若用户已提供完整、有来源且归一kN/m的输入JSON，直接使用 `etabs_calculate_offline_metrics`。零分母返回未定义，不能补零；最大节点漂移不能替代未经确认的楼层代表位移。

## ETABS 23.3.1 原生离线构件内力与设计包络

本机相邻安装 `ETABS_SAFE_SlabImporter` 与 ETABS 23.3.1 DLL（可通过 `ETABS_INSTALL_DIR` 或 `lib_dir` 指定）时，优先使用以下纯离线原生工具（自动隔离只读副本，输出须在模型目录外，恒返回 `freshness=unknown`）：

- 板带内力：`etabs_export_native_strip_forces`（支持逐站有符号内力或 SlabProcessor 1000 mm 包络）。
- 柱/梁/墙肢/连梁设计包络：`etabs_export_native_member_design`（导出 ZIP 含 `columns`/`column_stations`/`beams`/`beam_stations`/`pier_ends`/`pier_legs`/`spandrels`，未完成构件不输出零配筋）。
- 柱/梁截面六分量内力：`etabs_export_native_column_forces`、`etabs_export_native_beam_forces`（`RD=0, 0.5, 1.0`，支持单工况、单/多组合及 `combos=['@all']`，支持显式 `apply_llrf=True, llrf=...`）。
- 组合墙墙段与水平连梁六分量内力：`etabs_export_native_pier_leg_forces`（可选 `whole_pier_csv`）、`etabs_export_native_spandrel_forces`（支持壳/杆/混合水平连梁，支持按 `WallOverwrite`/`SpandrelOverwrite` 缓存 `LLRF` 折减）。

## 新解析的边界

K_G、K_I、K_E的自由度映射已在历史单模型样本上完成位移验证，可恢复内部方程位移，但尚未完成矩阵及内力解码。该样本中 TC 仅 5 个节点参与的刚性平面约束不能代表整层半刚性隔板。壳荷载记录须保留重复项及符号：膜单元荷载可能转移，重叠对象可能累加荷载，不能把缺项补回原板或将重复值减半。
