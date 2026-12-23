# 副本修改与读回

## 适用条件

用户已明确要求“以后不要解锁 ETABS 模型”。锁定模型的表编辑涉及解锁副本，须取得该项明确授权。一般“修正模型”“直接改当前模型、不备份”不等于允许解锁。约束仍有效时完成只读核对与变更清单；已证明无需解锁的操作也必须在本次授权范围内，分别读回锁定、对象、分析与保存状态。不能为尝试持久化而保存重开或恢复备份绕过限制。

默认在工作副本中执行获授权的修改。用户明确要求直接修改当前模型、不备份时：原位保存可用 `etabs_save_model(target_path=当前路径, overwrite=true, confirm_save=true)` 或 `etabs_assign_locked_labels(save_in_place=true)`；`etabs_apply_database_table_edit` 总是强制另存副本，无法满足“不备份”，此时先说明该工具限制，不以其他工具冒充。所有路径继续遵守入口的不解锁约束。先完成可审查方案，再解释缺少的授权或工具能力。

副本操作复用当前进程。`etabs_unlock_model` 会清除现有分析结果。`etabs_delete_frame_in_copy` 仅删单根框架，`etabs_set_run_case_flags` 仅改运行标记（不保存、不求解），两者拒绝锁定模型，均不自动解锁。单变量负刚度诊断要保留同版基线、目标工况末态负特征值数；要求保梁时另验保梁方案。快验覆盖控制组合依赖及水平作用，中途停算列未验证。

## 锁定模型的 Pier 和 Spandrel

### 锁定模型的墙肢与连梁标签 <!-- workflow:locked-labels -->

- `etabs_list_instances`：选定 PID，核对完整路径和锁定状态，不解锁。
- `etabs_get_workflow_context`：记录工况状态和运行标志。需验证结果保留时记录同一单位、同一工况的原生结果。
- `etabs_assign_locked_labels`：按类型、唯一名、楼层、构件编号及目标 Pier/Spandrel 预览；核对变更和新增定义。获准写入用 confirm_write=true；另获原位保存授权时同次传 save_in_place=true。
- `etabs_get_model_info`：回读锁定及路径。原位保存后可返回同目录同名 .$et，使用实际路径，不另存覆盖配对 EDB 或重开。
- `etabs_get_database_table`：逐件回读标签并核对工况与选定结果。中断后先核查现场再决定是否重试。

`expected_model_path` 必须精确等于 OAPI 返回的当前路径。若该值是同名 `.$et`，配对 `.edb` 存在时仍可调用，工具接受该路径并要求模型处于锁定状态；保存后才允许返回 `.edb` 或 `.$et` 之一。`new_spandrels_multistory` 只作用于新建的 Spandrel。写入失败时工具逐项回滚已写标签并删除新建定义，回滚错误会列在异常消息中。只回读运行中的模型时，报告中注明验证范围。

## 已满足上述条件时的表编辑流程

1. 核对当前完整路径、PID、单位，导出需要保留的原模型输入与分析证据；不要为收集证据而另行保存或切换模型。
2. 获取目标表最新版本及官方可导入字段。现有显示读表不能保证直接给出编辑字段键；如无法取得完整编辑合同，报告该具体缺口，不能猜键或用显示样本替代完整编辑表。
3. 在已有修改授权范围内调用 `etabs_apply_database_table_edit`，传入 `confirm_apply=true`。源模型锁定且用户已明确授权解锁副本时，另传 `confirm_unlock_copy=true`。`fields` 为非空无重复字符串列表，每行键集合必须完全等于 `fields`（多键或缺键都报错），`rows` 为 1 到 10000 条，值不得为嵌套结构。工具验证字段、版本和记录范围后另存副本，解锁副本可能清除其结果。
4. 检查 `applied`、`fatal_errors`、`error_messages`、`warning_messages`、`import_log`。另存后导入失败时先重新确认当前副本路径，不能继续使用原路径。
5. 重新读表，对照对象标识逐项核验目标值及应保留的记录。数量检查不能替代对象身份核验。
6. 确认保存授权后使用副本完整路径调用 `etabs_save_model(confirm_save=true)`；覆盖当前副本需明确 `overwrite=true`。表编辑不会自动保存。
7. 任务包含重算时，在副本中调用 `etabs_run_analysis(confirm_run=true)`；确认目标工况完成后读取新结果。仅“保存成功”不代表附属分析结果文件完整，发生附属文件错误时不能把副本结果标为有效。

不将现有工作流扩大为未经用户要求的结构参数调整、规范替换或删除文件。

## 当前选择集

用户说“选中的梁、墙或板”时，先定位实例和完整模型路径，再用 `etabs_get_selected_objects(pid, expected_model_path=…)` 读取当前选择；显式传 `expected_model_path` 做模型身份校验（省略时不校验）。使用返回的对象类型和唯一名称补查楼层、截面与连接关系。选择集为空或校验失败时重新确认当前窗口及模型。需要在副本中修改时，先按对象名称和几何核对副本中的对应对象，再执行已授权的修改。

## 组管理与阶段替换

### 选中梁墙的分组与施工阶段替换截面 <!-- workflow:stage-group-audit -->

- `etabs_query_offline`：用 dataset='group_usage'、keyword=完整组名查工况、阶段、操作、参数和原文（省略 keyword 查全组，按 next_offset 翻页）。核对定义、同状态成员、目标与原截面及有效修正；不按组名推断折减，未识别引用不等于未使用。纯离线到此，缺项先询问。
- `etabs_get_workflow_context`：仅实时选集、获准补查或修改时，核对 PID、路径、单位及锁定状态。
- `etabs_get_selected_objects`：限定选集时冻结类型和唯一名。
- `etabs_call_api_batch`：按 FrameObj 或 AreaObj 的 GetGroupAssign 读取完整组集，Name 传唯一名，一并查楼层标签和原截面。逐项核对返回码与分页。
- `etabs_list_database_tables`：确认当前模型施工阶段操作表的真实键。
- `etabs_get_database_table`：逐件对照加入、移除、加载、改变截面或修正及后续继承，列误入、漏入、冲突与保留理由。删除前查其他阶段、设计、截面切割和输出引用；获明确授权后才用 etabs_edit_groups_in_copy。

不限定用户组名和组数，不假定一个构件或截面只对应一个组。自动整理时保留有效施工组，不擅删用途不明或仍被引用的组；明确指定删除时列出关联影响，不自动改写相关工况。

组定义和成员变更只用 `etabs_edit_groups_in_copy(expected_model_path,pid,create_groups,delete_groups,additions,removals,confirm_edit=true)`。`create_groups`、`delete_groups` 传实际组名列表，`additions`、`removals` 每条必填 `object_type`（Point/Frame/Area/Link/Tendon）、`object_name`（唯一名）、`group`（确切组名），梁墙可附 `expected_label`、`expected_story`、`expected_section`。无改动的列表可省略。不要将成员移出误作删除组。先核对授权、锁定与操作冲突；当前服务未提供统一工具或无法满足锁定约束时只交差异清单，不绕过。切换后复核 PID、实际副本路径、完整组目录、逐件组集和相关阶段引用，保留非目标成员，另核落盘状态。组变更不等于阶段替换已经生效。

### 在线批量只读示例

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
