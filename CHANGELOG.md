# ETABS 与 SAFE MCP 更新日志

## V1.3.1 · 2026-12-23

- 缺少部分技能参考文件时，流程目录列出缺失标识，其他可用流程仍能读取。升级时请同步服务目录和客户端的技能文件。
- 工程工作流和注意事项只在 Skill 中维护。ETABS 通用规则归入 `skills/etabs-workflow/SKILL.md`，13 条流程正文归入 `etabs-workflow` 和 `cad-etabs-sync` 已有的 `references/`。
- MCP 负责工具执行与强制保护，注册数量不变（ETABS 105、SAFE 50）。`etabs_discover_api` 和 `etabs_read_workflow` 保留原接口，供查看器等客户端只读访问服务配套的 `skills/`，不是使用 Skill 的前置步骤。

## V1.3.0 · 2026-12-23

本版注册 105 个 ETABS 工具（70 在线、35 离线）、50 个 SAFE 在线工具及 13 条内置工作流。查看器独立维护版本号。

### 分组与接口迁移

- `etabs_edit_groups_in_copy` 统一处理建组、删组、成员移入和移出。一次可处理多个组和多种对象，不限定组名前缀，不限制单个构件只能加入一个组。编辑前核对身份和锁定状态，修改后检查成员及其他组关系，再保存副本。
- 使用 `etabs_query_offline` 的 `group_usage` 查询文本中明确的工况、阶段、操作和原文。未识别引用不代表组未使用；判定折减须结合目标截面和实际属性。
- 旧调用 `etabs_add_area_groups_in_copy`、`etabs_add_group_assignments_in_copy` 改传 `additions`，`etabs_remove_group_assignments_in_copy` 改传 `removals`。成员填写 `object_type`、`object_name` 和 `group`；创建或删除整个组用 `create_groups`、`delete_groups`。执行须传 `pid`、`expected_model_path` 和 `confirm_edit=true`。

### 取数与设计

- 默认先查离线模型和同状态快照，缺项先询问是否联机。汇总查询显式指定的工况不存在时返回 `case_not_found`；未指定时才可预览首个静力工况，返回实际来源。
- 离线节点位移与派生楼层指标分开标注。全节点极值不再静默忽略节点筛选条件。
- 锁定模型禁止写运行标记。设计启动前校验工况数组完整性，未明确停用的工况须完成，仍需核对目标设计组合依赖。设计启动与设计结果可用性分开验收，不提供独立剪力墙设计启动入口。

### 技能与图模校对

- 正式技能为 `etabs-workflow`、`etabs-model-auditing`、`cad-etabs-sync` 和 `safe-workflow`。梁转墙壳并入 ETABS 工作流；ETABS 负责源端证据，SAFE 负责接收端、板带、冲切与挠度。SAFE 表编辑与板带创建会自动另存并解锁副本，修改后需另行保存。
- CAD 校对不以板厚差推断降板；保留图纸实际边界展示。DWG、降级 DXF、报告和预览拒绝覆盖已有文件。
- 同步架构图、安装说明和分发清单。升级时将同版本服务与四项正式技能一起更新，移除旧独立梁转墙入口，重载后以实际工具清单为准。
