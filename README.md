# ETABS 与 SAFE MCP（二进制分发版） · V1.3.0

[更新日志与接口迁移](CHANGELOG.md) · 本版统一分组编辑，支持按工况和施工阶段追溯组用途。安装时请核对压缩包版本，旧版服务不含新接口。

面向 Windows 桌面端 CSI ETABS 与 CSI SAFE 的工程级 MCP 工具集与结构审查技能库，让 AI Agent 在默认只读、可追溯、防误解锁的安全边界内完成模型取数、整体指标核算、跨软件传力对账与多规范结构/防火校审。

> **分发说明**：本分发版以预编译 `.pyd` 形式提供核心 MCP 服务，同时提供白名单内的正式技能与三规范（含结构消防防火）对照文档。许可边界见 [LICENSE](LICENSE)。

## 目录

- [工作原理](#工作原理)
- [快速开始与安装](#快速开始与安装)
  - [方式一：一句话交给 Agent 自动安装（推荐）](#方式一一句话交给-agent-自动安装推荐)
  - [方式二：手动安装](#方式二手动安装)
- [基本工作流](#基本工作流)
- [包含内容](#包含内容)
- [安全边界与排障](#安全边界与排障)
- [许可协议](#许可协议)

## 工作原理

![ETABS & SAFE MCP 系统架构总览](docs/architecture.png)

> 矢量原图见 [docs/architecture.svg](docs/architecture.svg)。

1. **ETABS 默认离线**：查模型、伴随文件与同源快照。缺项时提示核对最新修改是否已保存，询问是否在线补查，不自动联机。指定工况不存在时不自动替换。
2. **在线先定身份**：获准后通过运行对象表挂接，固定 PID、完整路径、单位、锁定状态与工况状态。大表采一次快照后离线翻页，原生极值扫描后恢复临时筛选。SAFE 独立使用在线通道。
3. **单体系锁定，防规范混用**：审查时先在 `01.04` 锁定项目唯一采用的规范体系（越南 TCVN/QCVN、欧洲规范 Eurocode 或美标 ACI/ASCE/IBC，均含结构消防防火条款），只读对应分册，杜绝跨规范混用条号与限值。
4. **默认只读，受控副本写入**：所有写操作均需显式确认与完整路径校验；数据库表修改前自动预检并在原目录另存 `_修改副本`，原模型与已有分析结果保持只读。

## 快速开始与安装

完整环境变量与分层验收步骤见 [INSTALL.md](INSTALL.md)。

### 方式一：一句话交给 Agent 自动安装（推荐）

直接把下面这段话发给你的 AI Agent（Claude Code / Codex / Antigravity 等）：

> 请帮我从 `https://github.com/Free-Cloud/etabs-safe-mcp-dist` 的最新 Release 下载对应本机 Python 版本的 `etabs-safe-mcp-pyd-cp312-win_amd64.zip`（需 Windows 64bit Python 3.12），解压到本地目录后安装 `etabs_mcp/requirements.txt` 与 `safe_mcp/requirements.txt` 依赖，将解压目录 `skills/` 下的正式技能（仅 `etabs-workflow`、`etabs-model-auditing`、`cad-etabs-sync`、`safe-workflow`）安装到你的技能目录，不要整树复制，并注册 `python -m etabs_mcp.server` 与 `python -m safe_mcp.server` 两个 MCP 服务（工作目录设为解压目录），最后按 `INSTALL.md` 验证安装。

### 方式二：手动安装

#### 1. 下载二进制分发包

从本仓库 **Releases** 页面下载与本机 Python 版本匹配的 `.pyd` 压缩包并解压（当前构建目标：**Windows 64bit Python 3.12 / `cp312-win_amd64`**）：

- `etabs-safe-mcp-pyd-cp312-win_amd64.zip`

> 若你的本机 Python 版本不是 `3.12`（64bit），请先安装对应版本 Python 或在 Issues 中留言适配版本。

#### 2. 安装 Python 依赖

在解压后的目录（含 `etabs_mcp/`、`safe_mcp/`、`core/`）运行：

```powershell
python -m pip install -r etabs_mcp/requirements.txt -r safe_mcp/requirements.txt
```

#### 3. 注册 MCP 服务

在客户端（Claude Code、Codex、Antigravity / Gemini CLI 等）中注册以下两个 STDIO 服务（工作目录设为解压目录绝对路径）：

```json
{
  "mcpServers": {
    "etabs-oapi": {
      "command": "python",
      "args": ["-m", "etabs_mcp.server"],
      "cwd": "<解压目录绝对路径>"
    },
    "safe-oapi": {
      "command": "python",
      "args": ["-m", "safe_mcp.server"],
      "cwd": "<解压目录绝对路径>"
    }
  }
}
```

#### 4. 安装技能目录

仅从 `skills/` 逐项复制所需正式目录：`etabs-workflow`、`etabs-model-auditing`、`cad-etabs-sync`、`safe-workflow`。只用 SAFE 时可单独安装其依赖、注册该服务并复制 `safe-workflow`。

- **Codex**：`~/.codex/skills/`
- **Claude Code**：`~/.claude/skills/`
- **Antigravity / Gemini**：`~/.gemini/config/skills/`

## 基本工作流

1. **获准在线后定标**：`etabs_list_instances` 选定 PID → `etabs_get_workflow_context` 一次固定路径、单位、锁定状态、楼层与工况。
2. **整体指标**：已有导出目录用 `etabs_get_global_results_summary`；在线查周期/基底反力用 `etabs_get_results`，全量位移角极值用 `etabs_get_drift_summary`，组合依赖用 `etabs_get_combination_audit`。
3. **多规范结构与防火校审**：按 `etabs-model-auditing` 执行，先查 [三规范横向总索引](skills/etabs-model-auditing/references/clause-map.md)，再只读对应分册（越南 / 欧标 / 美标）。
4. **受控副本表编辑**：读取完整可编辑字段键、原记录与 `table_version` → 带 `expected_model_path` 与 `confirm_apply=true` 提交至副本 → 检查错误/警告并逐键回读 → 显式保存副本。
5. **离线 CAD 墙柱/楼板/梁平面导出与校对叠图**：配合 `cad-etabs-sync` 技能，基于离线 `.e2k`/`.$et` 调用 `etabs_export_story_wall/slab/beam_plan` 导出楼层平面图 DWG（无 `accoreconsole.exe` 时自动降级 `.dxf`），或调用 `etabs_compare_cad_wall/slab/beam_plan` 展开含嵌套 XREF/`XCLIP` 的 CAD 图纸生成去云线叠图 DWG。
6. **离线原生构件取数与组合墙闭环试配**：本机存在相邻 `ETABS_SAFE_SlabImporter` 与 ETABS 23.3.1 DLL 时，可纯离线导出板带、柱/梁/墙肢/连梁内力与设计包络；组合墙试算、PROKON GenCol 纤维 PMM 计算书与工程详图由 `etabs_design_composite_pier_offline`、`etabs_generate_prokon_calcsheet`、`etabs_detail_composite_wall_offline` 提供。

## 包含内容

- **[ETABS 工具服务](etabs_mcp/README.md)（105 个工具：70 在线 + 35 离线；13 条内置工作流）**：模型身份与属性、数据库表与快照、结果核查、受控建模、求解与设计；离线支持文本与二进制、整体指标、原生构件、组合墙及 CAD 图模校对。工作流以 `etabs_discover_api` 为准。
- **[SAFE 工具服务](safe_mcp/README.md)（50 个在线工具）**：独立注册，提供对象与状态查询、分页读表、板带创建与受控修改。
- **4 项正式技能**（服务实际注册清单见解压目录 `BUILD_INFO.json` 的 `catalog`）：
  - [etabs-workflow](skills/etabs-workflow/)：在线/离线取数、连接与收敛排障、构件超限核查、原生构件取数、组合墙试配、梁转墙壳与副本试算。
  - [etabs-model-auditing](skills/etabs-model-auditing/)：只读校审清单 + [三规范横向总索引](skills/etabs-model-auditing/references/clause-map.md) + [越南](skills/etabs-model-auditing/references/clauses-tcvn.md) / [欧标](skills/etabs-model-auditing/references/clauses-eurocode.md) / [美标](skills/etabs-model-auditing/references/clauses-aci-asce.md) 条文详册（均含结构消防防火条款）。
  - [cad-etabs-sync](skills/cad-etabs-sync/)：离线 E2K/`.$et` 楼层墙柱、楼板与梁平面图 DWG 导出，以及含嵌套 XREF / 多级 `XCLIP` 裁剪的 CAD 图模校对与叠图对比 DWG 生成。
  - [safe-workflow](skills/safe-workflow/)：SAFE 板面荷载、跨软件传力对账、板跨相对挠度、板带创建与受控编辑。
- **架构图与安装指南**：[docs/architecture.png](docs/architecture.png) / [docs/architecture.svg](docs/architecture.svg)、[INSTALL.md](INSTALL.md)。

## 安全边界与排障

- **副本分组**：`etabs_edit_groups_in_copy(expected_model_path, pid, create_groups, delete_groups, additions, removals, confirm_edit=true)` 统一管理组及成员，多组不限数量，按实际用途和工况引用判断，不按命名推断。
- **设计**：仅启用或运行标志未知的未完成工况会阻止启动，另核目标设计依赖。不提供独立剪力墙设计启动工具。
- **CAD**：不按板厚推断降板，输出拒绝覆盖，冲突时换用新路径。
- **默认只读不解锁**：未锁定时 `etabs_get_results` 与 `etabs_get_drift_summary` 主动报错；解锁须单独授权。
- **单线程串行与跨进程互斥**：通过 `Local\CodexCSI_ETABS` / `Local\CodexCSI_SAFE` 协调，锁忙立即报错；离线工具与接口签名查询跳过互斥锁。
- **自动新版本提示**：服务启动时后台非阻塞检查本仓库最新 Release（每 24 小时缓存一次，断网静默跳过，纯只读无遥测）；有新版时在入口工具返回中随路附带 `update_notice`（设 `ETABS_MCP_DISABLE_UPDATE_CHECK=1` 可关闭）。
- **AutoCAD Core Console 与 DXF 降级**：离线 CAD 工具自动扫描本机 `accoreconsole.exe`（可设 `ETABS_CAD_ACCORECONSOLE` 指定）；未检测到或转换失败时自动降级输出 `.dxf` 并标明 `fallback_reason`。
- **常见安装问题**（如找不到 `ETABSv1.dll` / `SAFEv1.dll`、pythonnet 路径、重载服务）见 [INSTALL.md](INSTALL.md#常见问题)。

## 许可协议

`skills/` 与文档采用 MIT 许可；预编译 `.pyd` 二进制与薄壳入口仅限免费内部/个人工程使用并保留源码所有权。完整条款见 [LICENSE](LICENSE)。
