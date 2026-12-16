# SAFE OAPI MCP

2026-12-16：修复 `safe_get_database_table` 在 `offset > 0` 末页时 `truncated` 误报为 `true` 的问题（改为 `end < total_count`，与 `next_offset` 严格一致），并同步更新 `safe-workflow` 技能补充板带创建与写入工具路由。

2026-12-07：服务说明增加最近更新时间；工具与接口未变更。

2026-09-11：显示表改用临时 CSV 文件逐行读取，仅保留请求行数；拒绝重复表头及字段数不一致的输入。桌面句柄成对管理，工具在串行工作线程执行，并通过 Windows 命名互斥锁协调升级版 SAFE MCP 进程。取消等待不代表 SAFE 操作已停止，后台操作结束前拒绝重复提交。SAFE 内部导出阶段的内存仍由 SAFE 管理。更新后需重新加载 MCP。

通过 Windows Running Object Table 挂接当前正在运行的 CSI SAFE，并向 MCP 客户端提供 50 个 MCP 工具。核心工具包括：

- `safe_list_instances`
- `safe_get_model_info`
- `safe_list_database_tables`
- `safe_get_database_table`
- `safe_list_load_patterns`
- `safe_list_load_cases`
- `safe_list_load_combinations`
- `safe_get_object_statistics`
- `safe_get_analysis_status`
- `safe_unlock_model`
- `safe_save_model`
- `safe_apply_database_table_edit`
- `safe_create_design_strips`
- `safe_run_analysis`

新增只读查询还包括材料、框架和面截面、约束、隔板、分析单元、函数、广义位移、组、连接/钢筋/预应力筋/弹簧属性、轴网、塔楼、墙肢与连梁标签；支持按楼层列出点、框架、面、连接和预应力筋对象，并可读取点约束与隔板、框架截面/释放/局部轴、面截面/隔板/局部轴以及当前界面选择对象。

## 前提

1. Windows 已安装已验证的 CSI SAFE 22 或 23，并在桌面打开 `.fdb` 模型。其他版本将尝试兼容，但尚未完成程序集契约验证。
2. Python 安装了 `requirements.txt` 中的依赖。
3. 默认搜索 C/D/E/G 盘的常见安装目录；若仍无法定位，设置 `SAFE_INSTALL_DIR`，指向包含 `SAFEv1.dll` 的目录。

## 客户端绑定与重载

启动命令为 `python -m safe_mcp.server`。客户端绑定与重载见[仓库入口](../README.md)。逐板荷载与挠度核对见 [SAFE 工作流](../skills/safe-workflow/SKILL.md)。

`safe_get_database_table` 可传 `pid` 及 `expected_model_path` 校验目标 FDB，用 `next_offset` 继续翻页。`truncated` 表示当前响应省略了其他记录，末页的 `next_offset` 为 `null`。每一页使用当时的模型和筛选重新导出，完整对照宜使用同一次导出。

## 安全写入顺序

1. 读取运行实例与模型信息，记录 PID 和完整 `.fdb` 路径。
2. 读取完整编辑表，保留可导入字段键、原记录和 `table_version`。显示表的列名与版本需对照编辑定义。
3. 调用表修改工具并设置 `confirm_apply=true`。服务先核验编辑表版本、字段键和最小原记录数。验证通过后在原目录创建不重名的 `_修改副本.fdb`，随后只解锁并修改副本。逐对象核对记录键及实际差异。
4. 检查 `applied`、错误、警告和 `import_log`，再显式保存工作副本。
5. 需要时运行分析，并重新读取结果表核验。

所有数据均标记为实时 SAFE OAPI 来源。独立的解锁工具会清除当前模型的分析结果；受保护的表修改流程始终先另存，再解锁副本，因此不会清除原文件中的已有结果。数据库表修改不会自动保存修改后的内存状态，也不会自动运行分析。

创建板带工具接收板带名、层（`A`、`B` 或 `Other`）、自动加宽开关，以及首尾连续的线段列表。每段使用已有 SAFE 点对象名，并分别指定起点左/右宽度和终点左/右宽度；宽度采用模型当前长度单位。工具先读取并保留现有 `Strip Object Connectivity` 全表，再追加新板带，避免 SAFE 的整表导入语义删除既有板带。
