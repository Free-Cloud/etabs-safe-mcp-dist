# ETABS 与 SAFE MCP（二进制分发版） · V1.3.1

[更新日志与接口迁移](CHANGELOG.md) · 工程流程与注意事项统一由 Skill 维护。安装时请核对压缩包版本，保留服务配套的 `skills/` 目录并同步客户端技能。

面向 Windows 桌面端 CSI ETABS 与 CSI SAFE 的工程级 MCP 工具集与结构审查技能库，让 AI Agent 在默认只读、可追溯、防误解锁的安全边界内完成模型取数、整体指标核算、跨软件传力对账与多规范结构/防火校审。

> **分发说明**：本分发版以预编译 `.pyd` 形式提供核心 MCP 服务，同时提供白名单内的正式技能与三规范（含结构消防防火）对照文档。许可边界见 [LICENSE](LICENSE)。

## 目录

- [工作原理](#工作原理)
- [快速开始与安装](#快速开始与安装)
  - [方式一：一句话交给 Agent 自动安装（推荐）](#方式一一句话交给-agent-自动安装推荐)
  - [方式二：手动安装](#方式二手动安装)
- [包含内容](#包含内容)
- [安全边界与排障](#安全边界与排障)
- [许可协议](#许可协议)

## 工作原理

![ETABS & SAFE MCP 系统架构总览](docs/architecture.png)

> 矢量原图见 [docs/architecture.svg](docs/architecture.svg)。

- **Skill 是工程工作流和注意事项的唯一来源**。ETABS 通用规则见 [etabs-workflow/SKILL.md](skills/etabs-workflow/SKILL.md)，13 条流程正文见 [ETABS 参考资料](skills/etabs-workflow/references/)和 [CAD 参考资料](skills/cad-etabs-sync/references/)。
- **MCP 负责工具执行与强制保护**，包括模型身份校验、写入确认、表编辑预检和副本保护。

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

保留解压目录中与 `etabs_mcp/` 同级的 `skills/`，升级时与服务一起更新。`etabs_discover_api` 和 `etabs_read_workflow` 保留原接口，供查看器等客户端直接从这里只读获取流程目录和正文。使用 Skill 无需先调用这两个工具。

## 包含内容

- **[ETABS 工具服务](etabs_mcp/README.md)（105 个工具：70 在线 + 35 离线）**：模型身份与属性、数据库表与快照、结果核查、受控建模、求解与设计；离线支持文本与二进制、整体指标、原生构件、组合墙及 CAD 图模校对。
- **[SAFE 工具服务](safe_mcp/README.md)（50 个在线工具）**：独立注册，提供对象与状态查询、分页读表、板带创建与受控修改。
- **4 项正式技能**（服务实际注册清单见解压目录 `BUILD_INFO.json` 的 `catalog`）：
  - [etabs-workflow](skills/etabs-workflow/)：在线/离线取数、连接与收敛排障、构件超限核查、原生构件取数、组合墙试配、梁转墙壳与副本试算。
  - [etabs-model-auditing](skills/etabs-model-auditing/)：只读校审清单 + [三规范横向总索引](skills/etabs-model-auditing/references/clause-map.md) + [越南](skills/etabs-model-auditing/references/clauses-tcvn.md) / [欧标](skills/etabs-model-auditing/references/clauses-eurocode.md) / [美标](skills/etabs-model-auditing/references/clauses-aci-asce.md) 条文详册（均含结构消防防火条款）。
  - [cad-etabs-sync](skills/cad-etabs-sync/)：离线 E2K/`.$et` 楼层墙柱、楼板与梁平面图 DWG 导出，以及含嵌套 XREF / 多级 `XCLIP` 裁剪的 CAD 图模校对与叠图对比 DWG 生成。
  - [safe-workflow](skills/safe-workflow/)：SAFE 板面荷载、跨软件传力对账、板跨相对挠度、板带创建与受控编辑。
- **架构图与安装指南**：[docs/architecture.png](docs/architecture.png) / [docs/architecture.svg](docs/architecture.svg)、[INSTALL.md](INSTALL.md)。

## 安全边界与排障

- **副本分组**：`etabs_edit_groups_in_copy` 统一管理组及成员，要求 `expected_model_path`、`pid` 和 `confirm_edit=true`。
- **设计**：启用或运行标志未知的工况未完成时，工具拒绝启动设计。不提供独立剪力墙设计启动工具。
- **CAD**：输出拒绝覆盖已有文件，包括降级的 DXF 和配套报告。
- **默认只读不解锁**：未锁定时 `etabs_get_results` 与 `etabs_get_drift_summary` 主动报错；解锁须单独授权。
- **单线程串行与跨进程互斥**：通过 `Local\CodexCSI_ETABS` / `Local\CodexCSI_SAFE` 协调，锁忙立即报错；离线工具与接口签名查询跳过互斥锁。
- **自动新版本提示**：服务启动时后台非阻塞检查本仓库最新 Release（每 24 小时缓存一次，断网静默跳过，纯只读无遥测）；有新版时在入口工具返回中随路附带 `update_notice`（设 `ETABS_MCP_DISABLE_UPDATE_CHECK=1` 可关闭）。
- **AutoCAD Core Console 与 DXF 降级**：离线 CAD 工具自动扫描本机 `accoreconsole.exe`（可设 `ETABS_CAD_ACCORECONSOLE` 指定）；未检测到或转换失败时自动降级输出 `.dxf` 并标明 `fallback_reason`。
- **常见安装问题**（如找不到 `ETABSv1.dll` / `SAFEv1.dll`、pythonnet 路径、重载服务）见 [INSTALL.md](INSTALL.md#常见问题)。

## 许可协议

`skills/` 与文档采用 MIT 许可；预编译 `.pyd` 二进制与薄壳入口仅限免费内部/个人工程使用并保留源码所有权。完整条款见 [LICENSE](LICENSE)。
