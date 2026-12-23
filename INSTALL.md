# 安装

复制给 Agent 的一句话：请仅安装 `skills/` 下的 `etabs-workflow`、`etabs-model-auditing`、`cad-etabs-sync`、`safe-workflow`，不要复制整个 `skills/`。以仓库或二进制包解压根目录为工作目录，注册 `python -m etabs_mcp.server` 与 `python -m safe_mcp.server`。

两项服务可独立安装。只用 SAFE 时只安装 `safe_mcp/requirements.txt`、注册 SAFE 服务并复制 `safe-workflow` 即可。

## 前提

1. Windows，已安装 ETABS 和/或 CSI SAFE。ETABS 服务自动查找 C/D/G 盘的 18～25 安装路径；SAFE 自动查找 C/D/E/G 盘的 20～25 安装路径，其中 22、23 是已完成程序集契约验证的版本，其他版本会尝试兼容。
2. Python 与结构软件位数一致。
3. 在线读取需要软件已在桌面打开目标模型（ETABS 为 `.edb`，SAFE 为 `.fdb`）。离线工具不连接软件，只读磁盘文件。

## 依赖

在仓库根目录使用 Windows Python 安装两个服务的依赖：

```powershell
python -m pip install -r etabs_mcp/requirements.txt -r safe_mcp/requirements.txt
```

| 服务 | 依赖 |
|---|---|
| ETABS MCP | `mcp>=1.28,<2`、`pythonnet>=3,<4`、`pywin32>=311`、`numpy`、`ezdxf>=1.3`、`shapely>=2.0`、`matplotlib>=3.8`、`python-docx>=1.1` |
| SAFE MCP | `mcp>=1.12,<2`、`pythonnet>=3.0,<4`、`pywin32>=306` |

> **可选本机前提（仅 6 个 ETABS 23.3.1 原生离线导出工具）**：`etabs_export_native_strip_forces`、`etabs_export_native_member_design`、`etabs_export_native_pier_leg_forces`、`etabs_export_native_column_forces`、`etabs_export_native_beam_forces`、`etabs_export_native_spandrel_forces` 需要本机在仓库同级目录存在相邻项目 `ETABS_SAFE_SlabImporter/native_strip_forces.py` 及 ETABS 23.3.1 安装目录（可通过 `ETABS_INSTALL_DIR` 或工具参数 `lib_dir` 指定）；缺失时返回 `missing_prerequisite` 提示，不影响不依赖该组件的工具。

只使用其中一个服务时，单独安装对应文件即可。

## MCP 注册

两个服务都以 STDIO 方式运行，需要从本仓库导入模块。注册时把工作目录设为仓库根目录，命令使用同一 Python 解释器：

| 服务 | 命令 | 参数 |
|---|---|---|
| ETABS | `python` | `-m etabs_mcp.server` |
| SAFE | `python` | `-m safe_mcp.server` |

多数客户端使用如下 JSON 结构，配置文件路径、字段名和服务名随客户端而异（Codex 使用 TOML），以目标客户端文档为准：

```json
{
  "mcpServers": {
    "etabs-oapi": {
      "command": "python",
      "args": ["-m", "etabs_mcp.server"],
      "cwd": "<仓库绝对路径>"
    },
    "safe-oapi": {
      "command": "python",
      "args": ["-m", "safe_mcp.server"],
      "cwd": "<仓库绝对路径>"
    }
  }
}
```

客户端无法设置服务工作目录时，在该服务的环境里把仓库绝对路径加入 `PYTHONPATH`。

## 环境变量

| 变量 | 作用 | 默认 |
|---|---|---|
| `ETABS_INSTALL_DIR` | 含 `ETABSv1.dll` 的目录，非标准安装位置时必填 | 搜索 C/D/G 盘的 18～25 |
| `SAFE_INSTALL_DIR` | 含 `SAFEv1.dll` 的目录，非标准安装位置时必填 | 搜索 C/D/E/G 盘的 20～25 |
| `ETABS_API_IDLE_MS` | 反射 OAPI 调用后的间隔，0～100 毫秒 | `10` |
| `ETABS_ATTACH_CACHE` | 按 PID 缓存 ETABS 挂接结果；仅 `1`、`true` 或 `yes` 开启 | 关闭 |
| `PYTHONNET_SITE_DIR` | pythonnet 所在 site-packages 目录 | 自动补回用户级路径 |
| `LOCALAPPDATA` | 显示表快照与更新检查缓存根目录（`%LOCALAPPDATA%/ETABS-MCP/`） | 未设置时回退到用户主目录 |
| `ETABS_MCP_DISABLE_UPDATE_CHECK` | 设为 `1` / `true` 关闭后台新版本检查与随路提示 | 开启（每 24 小时检查一次公开 Release） |

`ETABS_API_IDLE_MS` 只降低连续调用密度，不能抢占正在执行的长调用。快照目录不自动清理，单个 CSV 与最终快照各限 256 MiB。

## 技能安装

只复制以下四个正式技能中需要的目录，每个目录保留 `SKILL.md`、参考资料和脚本。不要遍历安装整个 `skills/`，开发目录不参与分发：

- `etabs-workflow`：ETABS 取数、排障、梁转墙壳和副本操作，梁转墙壳不另装技能。
- `etabs-model-auditing`：结构与防火规范校审。
- `cad-etabs-sync`：墙、板、梁图模校对与平面导出。
- `safe-workflow`：独立的 SAFE 查表、核对与板带操作。

| 客户端 | 技能目录 |
|---|---|
| Codex | `~/.codex/skills/` |
| Claude Code | `~/.claude/skills/` |

工程工作流和注意事项只在 Skill 中维护，MCP 负责工具执行与强制保护。ETABS 通用规则见 [etabs-workflow/SKILL.md](skills/etabs-workflow/SKILL.md)，13 条流程正文见 [ETABS 参考资料](skills/etabs-workflow/references/)和 [CAD 参考资料](skills/cad-etabs-sync/references/)。

**复制，不要移动。** 保留仓库或解压根目录中与 `etabs_mcp/` 同级的 `skills/`。查看器等客户端通过 `etabs_discover_api` 和 `etabs_read_workflow` 只读访问这份配套文件，不读取客户端安装目录。使用 Skill 无需先调用这两个接口。升级时一并更新服务和配套 `skills/`，再向各客户端同步已选技能。

## 验证安装

1. **注册**：按服务查看 MCP `tools/list`，不要按客户端合并后的总数判断。统一分组接口版本应为 ETABS 105 个工具（70 在线 + 35 离线，含 `etabs_edit_groups_in_copy`），SAFE 50 个在线工具。源码可用 `python -B scripts/build_pyd.py --catalog` 仅列注册清单，不构建；二进制包对照 `BUILD_INFO.json` 的 `catalog`。若不符，核对解释器、工作目录和加载版本。
2. **技能**：确认客户端能读取所选技能的 `SKILL.md` 和引用的 `references/` 文件。
3. **兼容接口与程序集（可选）**：`etabs_discover_api` 离线列出 13 条流程，`etabs_read_workflow` 按标识读取正文。若缺项，检查服务旁的 `skills/` 是否完整、版本是否匹配。`etabs_search_api`、`etabs_describe_api` 可验证本机 DLL 定位与反射。这些检查不挂接模型。
4. **模型挂接（按需、须授权）**：`etabs_list_instances` / `safe_list_instances` 只验证运行对象表枚举；用明确 PID 调用 `etabs_get_model_info` / `safe_get_model_info` 核对路径、锁定状态和单位。

## 重载

修改源码或技能后必须重新加载 MCP 或重启客户端，旧服务进程不会自动更新。配置内容变化后，部分客户端的连接器信任状态会失效，需要在连接器管理页重新确认。

## 测试

```powershell
python -m pytest -q
```

源码仓的回归测试覆盖工具注册、原生构件解析、组合墙/PROKON 计算书、CAD 墙/板/梁与 XREF/XCLIP、STDIO 协议及 SAFE 服务。`tests/test_etabs_api_stdio.py` 与 `tests/test_csi_execution_gc.py` 只反射本机 ETABS 程序集，不调用活动模型，需要本机已安装 ETABS。

## 常见问题

| 现象 | 原因与处理 |
|---|---|
| 找不到 `ETABSv1.dll` / `SAFEv1.dll` | 安装位置非标准，设置 `ETABS_INSTALL_DIR` 或 `SAFE_INSTALL_DIR` 指向含该 DLL 的目录 |
| 缺少 CLR / pythonnet 导入失败 | pythonnet 可能只装在用户级 site-packages，`core/csi_pythonnet.py` 的 `ensure_clr_importable()` 会自动补回；仍失败时设置 `PYTHONNET_SITE_DIR` |
| “另一 MCP 服务正在访问该软件” | 另一个升级版 MCP 服务正在访问同一软件，等待其操作结束。该锁不约束旧进程、软件界面和其他脚本 |
| “上一次 OAPI 操作仍在运行” | 取消或超时不代表求解已停止，等后台操作结束后再提交，不要重复提交 |
| 工具目录仍是旧版 | 旧服务进程不会自动更新，重新加载 MCP 或重启客户端 |
| 结果工具直接报错 | `etabs_get_results`、`etabs_get_drift_summary` 要求模型处于锁定状态；未锁定时不能确认现有结果有效，先核对锁定状态 |
| 读表只拿到首段 | SAFE 读表把返回的 `next_offset` 传为 `offset` 继续翻页，末页 `next_offset` 为 `null`；每页是当时的重新导出，完整对照宜使用同一次导出 |
