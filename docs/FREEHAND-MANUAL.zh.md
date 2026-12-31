# Freehand DG 概览与使用手册

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

本手册分为四个部分：什么是 Freehand DG、Windows 版新增了哪些内容、推荐工作流以及简短的故障排除说明。内容涵盖上游 FreeHand v0.2.2 与 Freehand DG 0.2.2-win.4。 如需切换手册语言，请在 **设置 → 外观 → 语言** 中选择二十种语言之一，然后重新打开 **帮助 → Freehand DG 手册**（F1）。


> Git 忽略规则或分支发生变化时，撤销及恢复文件的回退操作会保护原先存在的忽略文件。默认变更输出不显示其内容。历史检查点证据不足时，会保留无法确定的文件或拒绝恢复；未记录操作结束时拒绝恢复。恢复前请备份文件并检查拟议变更。 如果所需检查点或已保存的内容不可用，文件恢复会在修改任何文件或聊天历史之前被拒绝。检查点可能依赖项目中的 Git 对象，这些对象可能在清理仓库时消失；检查点不能替代备份。 Windows 检查点等待时间限定为十秒。已完成且在成功恢复中正常使用的检查点不再阻止后续正常撤销。如果无法完成恢复历史记录，将拒绝进一步文件恢复；文件或对话历史可能已经发生更改。再次撤销前请检查工作区和历史记录，不要重复恢复。 推送通常以所选远程上的当前分支名为目标，即使该分支跟踪不同名称的分支。明确设置的 upstream 或 tracking 模式仍有效。Push 和拉取请求确认显示准确的推送目标，Pull 显示所跟踪的分支。 快照跳过常见的部分下载和超过 10 MiB 的单个文件。每轮变更内容预算为 100 MiB；磁盘空间不足可能阻止检查点录入。每个会话最多保留 100 个检查点，30 天内无新记录边界则历史过期。 DG 保留经验证的文件句柄录入、忽略路径及防泄露保护、历史恢复检查以及基于已准备内容的恢复。丢弃或过期的检查点不等于成功消耗的检查点；覆盖不足时必须在修改文件或对话历史前拒绝文件恢复。

## 目录

1. [什么是 Freehand DG](#1-什么是-freehand-dg)
2. [Freehand DG Windows 版](#2-freehand-dg-windows-版adadpfreehand-dg)
3. [推荐工作流](#3-推荐工作流)
4. [故障排除](#4-故障排除)

---

## 1. 什么是 Freehand DG

窗口打开和新建聊天时，徽标会播放动画。如果你在 Windows 中开启了“减少动画”，则会显示静态徽标。你可以在“Windows 设置 → 辅助功能 → 视觉效果 → 动画效果”中检查此项。

Freehand DG 是由 ADADP 维护的 Windows 社区构建版，基于 Microsoft Research 的智能体运行框架（agent harness）FreeHand。它向前沿模型提供简短的环境说明（约 200 词）、单一工具（`bash`），并由模型自主管理上下文。你只需提出任务，由模型决定如何完成：读取哪些文件、运行哪些命令以及在内存中保留哪些信息。

DG 桌面应用、Web 界面和内置 CLI 有三种使用方式。当使用相同的 DG 数据目录启动时，它们共享会话和设置。如果 PATH 中同时安装了 Microsoft FreeHand，请使用 DG 内置的 `freehand.exe`：

- **桌面应用：** 一个主窗口，聊天区旁配有 **文件（Files）**、**更改（Changes）**、**Git** 和 **预览（Preview）** 面板，以及底部可拉出的终端。
- **Web 界面：** 运行 `freehand web`，在浏览器中通过 `127.0.0.1` 打开相同界面。
- **终端界面：** 在项目文件夹中运行 `freehand`。`freehand -p "task"` 可非交互式地执行单个任务。

### 聊天的运行方式

```mermaid
flowchart TD
    U["你：在聊天中输入任务"] --> C["Freehand DG 添加上下文：文件夹、操作系统、<br/>AGENTS.md、技能列表、MCP 服务器名称"]
    C --> M["模型"]
    M -- "运行 bash 命令" --> B["Shell：文件、git、测试、构建"]
    B -- "freehand mcp call" --> X["MCP 服务器"]
    B -- "读取 SKILL.md" --> S["技能（Skills）"]
    X --> B
    S --> B
    B -- "输出" --> M
    M -- "回复" --> R["结果：回复内容、已编辑文件、diff"]
    R --> U
```

- **文件夹与项目。** 侧边栏中的 **项目（Projects）** 显示你工作过的文件夹，下方列出对应会话。**聊天（Chats）** 保存无项目会话，它们在 Freehand DG 于 `~/.freehand-dg/workspaces/` 下创建的文件夹中运行。首次打开文件夹时，Freehand DG 会询问：“*你信任此文件夹中的文件吗？*”。回答“是”或“否”仅控制是否将该文件夹中的 `AGENTS.md` 与项目技能提供给模型。
- **模型与服务。** 你可以使用 ChatGPT 订阅登录，或使用 API 密钥。支持 OpenAI、Anthropic、GitHub Copilot（实验性）、Amazon Bedrock、Azure、Google Vertex AI 以及 OpenAI 兼容端点和网关。可通过 `/model` 或发送按钮旁的模型标签切换模型，在 设置 → **模型** 中管理已保存的连接。
- **工具。** 模型只有一个工具 `bash`，并在此基础上完成其他所有操作。它通过 `freehand mcp tools` 和 `freehand mcp call` 调用 MCP 服务器。
- **技能（Skills）。** 技能是包含 `SKILL.md` 的文件夹。模型会看到每个技能的名称、描述和路径，在任务匹配时读取该文件。输入 `/NAME` 可要求模型使用对应技能。
- **AGENTS.md。** 你的个人 `~/.freehand-dg/AGENTS.md` 以及受信任文件夹中的 `AGENTS.md` 文件会附加到首条消息中。
- **无审批弹窗。** Freehand DG 没有沙箱，在运行命令前不会弹窗请求批准。命令以你的账户权限运行。对于不受信任的代码，请从外部隔离 Freehand DG，例如使用容器或虚拟机。`config.json` 中的 `pre_bash` 钩子可拒绝命令，撤销（undo）可恢复文件。

### 主要功能

- 流式输出回复、按 **Esc** 中断，以及在模型运行期间发送新消息。在 OpenAI 的 GPT-6 模型上，新消息会进入下一轮或引导当前回复。
- 撤销（Undo）与回退（rewind）。每次发送消息前都会对文件拍摄快照，通过 **撤销这些更改（Undo these）** 或 `/undo` 即可恢复。 恢复操作需要可用的有效检查点及已保存的内容。
- 查看自上一条消息以来的更改 diff，并支持在文件上添加 **批注 / 反馈（Comment / feedback）**。批注会进入你的草稿，不会直接发给模型。
- 内置 Git：状态、diff、暂存（stage）、提交、分支、fetch、pull、push 以及通过 `gh` 创建 pull request。
- Worktree、内置终端，以及文件和本地网站预览。
- 会话管理：搜索、重命名、置顶、归档、导出为网页以及带恢复功能的回收站。
- v0.1.4 新增：优化回复中的数学公式渲染、预览中翻阅图片，以及在撤销和回退时保留你的手动编辑。ACP 会话（`freehand acp`）允许编辑器及其他工具控制 Freehand DG 并为每个会话配置独立 MCP 服务器（Windows 版自 win.2 起支持）。Web 界面不再将登录令牌存入 Cookie：页面会将其从地址栏移除并改用请求头发送（上游 #289）。

### 在发送消息前保存聊天

点击新建聊天的标题、按 **F2** 或输入 `/rename`，即可在发送任何内容前为其命名。该聊天会保存在本地而不发送消息。如果已选择排队新建 Git worktree，请先取消该选择，再重命名未发送的聊天。

为聊天命名或置顶后，它会出现在侧边栏对应分组、**搜索（Search）** 和 **随处跳转（Go anywhere）** 中。未触碰的空白聊天不会保留在历史记录中。已归档的聊天仍可被搜索到。**无项目（No project）** 聊天在将其内容复制或移动到项目后，仍会保留其原始工作文件夹；你可以通过 **文件 → 文件夹操作 → 打开工作文件夹（Open working folder）** 打开它。

### 设置分区

| 分区 | 用途 |
|---|---|
| 常规 | 聊天行为、用于打开文件的编辑器、通知；Windows 版还包含关闭时最小化到托盘、**启动（Startup）**（最大化或全屏启动）和 **更新（Updates）**（自动检查与自动下载） |
| 外观 | 主题（跟随系统、浅色、深色；Windows 版还包含 CAB Parchment 和 Omarchy）、字体、界面密度、语言（二十种语言） |
| 键盘快捷键 | 自定义常用操作的快捷键 |
| 模型 | 默认模型、连接与账户登录 |
| 上下文 | 可选的长聊天自动摘要（默认关闭） |
| MCP 服务器 | 添加、测试和移除 MCP 服务器 |
| 技能（Skills） | 你的技能：安装、导入、创建、编辑、删除 |
| GitHub | Windows 版：gh、Git for Windows、GitHub 登录、GitHub MCP 服务器 |
| 用量 | 根据 token 消耗估算的费用 |
| 工作区（Workspaces） | Freehand DG 为无项目聊天创建的文件夹 |
| 回收站 | 已删除的聊天 |
| 关于 | 版本、服务状态，以及（Windows 版）**更新内容（What's new）** |
| Freehand DG 手册 | Windows 版：在独立窗口中打开本手册 |

### 快捷键与斜杠命令

| 快捷键（应用 / 浏览器） | 操作 |
|---|---|
| `Ctrl+N` | 新建会话 |
| `Ctrl+O`（应用） | 打开文件夹 |
| `Ctrl+K` | 随处跳转 / 搜索会话 |
| `Ctrl+B` | 显示或隐藏侧边栏 |
| `Ctrl+,` | 设置 |
| `Ctrl+F`、`Ctrl+G` | 在聊天中查找、下一个匹配项 |
| `Alt+1` … `Alt+3`（应用） | 文件、Git、终端面板 |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | 发送 / 换行 / 将下一条消息加入队列 |
| `Esc` | 停止模型 |

| 斜杠命令 | 操作 |
|---|---|
| `/new`、`/resume`、`/rename` | 新建、恢复或重命名会话 |
| `/model`、`/effort` | 切换模型或推理强度 |
| `/diff`、`/undo` | 查看更改、恢复文件 |
| `/mcp`、`/skills` | 打开 MCP 服务器或技能设置 |
| `/login`、`/settings`、`/help` | 登录、打开设置、列出命令 |
| `/NAME` | 要求模型使用名为 NAME 的技能 |

终端界面还提供更多快捷键和命令，包括 `/init`、`/review` 和 `/export`；可通过 `?` 和 `/help` 查看完整列表。

---


## 2. Freehand DG Windows 版（adadp/freehand-dg）

> Freehand DG 是由 ADADP AI LTD 独立维护的 Microsoft FreeHand Windows 发行版。ADADP 与 Microsoft 无关。Microsoft 未赞助也未认可此发行版。

Microsoft FreeHand 支持 macOS 和 Linux。[v0.2.0 预览版](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) 同样提供官方原生 Windows x64 安装程序、CLI 和 Web 界面；请参阅 [Windows 指南](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md)。从源码构建是可选的。

Freehand DG 0.2.2-win.4 是基于上游 v0.2.2 的独立 Windows 发行版。两个原生发行版均使用 Git for Windows 而非 WSL。DG 新增了可选的 Delivery Guard、可验证交付证据与人工审批记录、支持二十种语言的界面（希伯来语和阿拉伯语从右向左显示）、额外主题、本地化手册以及专属的 Windows 桌面与更新改进。请在 [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) 报告 DG 相关问题，并在上游仓库报告 Microsoft FreeHand 的问题。

**升级重要提示：** Freehand DG 0.2.2-win.4 使用 `%USERPROFILE%\.freehand-dg`，与 Microsoft FreeHand 的 `%USERPROFILE%\.freehand` 相互独立。如果新的主目录尚不存在，从旧版 DG 升级将从一个全新的数据配置文件开始。旧聊天、草稿、技能、设置和登录状态既不会自动迁移，也不会被删除。仅当默认 DG 主目录不存在时，才会将已保存的桌面语言和主题带入其中；不会覆盖新主目录中已有的设置或显式覆盖的配置文件。空聊天列表并不代表数据丢失。请保留旧文件夹及备份。显式设置 `FREEHAND_HOME` 会覆盖默认目录；切勿让两个发行版指向同一个数据文件夹。共享的 `~/.agents/skills` 目录、Windows 凭据管理器以及外部 Git/GitHub 凭据不会通过该主目录隔离；显式指定的非默认配置文件不会自动发现共享技能。

**从 0.1.6-win.4 升级前：** 在仍运行原有 DG 安装及其原数据配置文件时，请将需要的聊天导出为 HTML（含宿主回执摘要）。对于已封存的 Delivery Guard 证据，请另行通过 Evidence → Export 保存 Markdown 报告。这些导出文件仅供查阅参考，并非可导入的配置文件或完整回执日志；分享前请务必复查。退出两个发行版，并为旧数据文件夹和 DG 桌面设置做好私密备份。切勿将 `auth.json`、凭据或整个旧文件夹复制到新配置文件中，也不要将两个发行版指向同一个主目录。如需回滚，请退出 DG 并在原位置重新安装经校验的旧版安装程序；保留两个数据文件夹，且仅在确认 Microsoft FreeHand 未使用旧文件夹后才使用它。如果升级后仍需访问旧数据，请保留原始文件，并先在单独的副本上测试恢复流程。已经过验证的共存与恢复步骤请参阅 [共存与恢复检查](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md)。

### 安装

1. **必须安装 Git for Windows。** 可通过安装程序中的可选步骤安装，或按下方 [Git for Windows 设置](#git-for-windows-设置必需) 操作。
2. 从[最新版本](https://github.com/adadp/freehand-dg/releases/latest) **下载** `Freehand-DG-Windows-<version>-x64-Setup.exe`（0.1.6-win.4 之前的版本命名为 `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`）和 `SHA256SUMS.txt`。
3. **校验下载文件：** 在 PowerShell 中运行 `Get-FileHash .\Freehand-*-Windows-*.exe`，并与 `SHA256SUMS.txt` 中该文件对应的哈希值比对。
4. **校验通过后再运行安装程序。** 即使安装程序已经数字签名，SmartScreen 也可能提示警告。请在 GitHub 发布页核对发布者、预期签名状态与校验和。 安装程序提供支持自定义文件夹的当前用户安装。 0.2.2-win.4 的全新当前用户安装默认使用 `%LOCALAPPDATA%\Programs\freehand-dg`。升级保留有效且独立的 DG 安装目录。切勿选择 Microsoft 的 `freehand-desktop` 目录。如果安装程序报告混合安装或无法处理的旧注册记录，请停止并寻求恢复指导，不要删除任何配置文件目录。先完成正在进行的工作并退出 Freehand DG；后台服务可能继续运行直至空闲。DG 应用或后台服务仍在运行时，安装和卸载会拒绝继续，而不会强制结束进程。
5. 待 Git for Windows 就绪后，从开始菜单 **启动 Freehand DG** 并登录。（如果新名称已被占用，升级可能会保留现有的托管快捷方式。）

### Git for Windows 设置（必需）

Freehand DG 同时依赖 **Git** 和 **Git Bash** 来处理代码仓库、文件变更跟踪与 Shell 命令。必须安装 Git for Windows 才能使 Freehand DG 正常工作。在全新安装且未检测到 Git 时，安装程序最后一页会出现一个默认未勾选的可选复选框，用于安装 Git。如看到该选项，请先完成 Freehand DG 安装程序，再完成 Git 自身的安装程序，然后从开始菜单启动 Freehand DG。该步骤会交互式调用官方 `winget` 源中的 WinGet 包 `Git.Git`，以便你逐项检查设置，且不会自动升级。WinGet 是由 Microsoft 而非 Git for Windows 项目维护的软件目录。如果 WinGet 不可用，请使用 [Git for Windows 官方下载](https://git-scm.com/download/win)。取消、离线或跳过不会回滚 Freehand DG 的安装。请在使用 Freehand DG 之前先安装 Git。如果 Git 仅完成了部分配置，请参考下表调整，而非盲目重装。

当 Git 安装程序展示各项选项时，建议采用以下配置。具体文案可能因安装程序版本略有差异，请参阅 [官方 GUI 设置说明](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html)。

| 安装向导页面 | 推荐选项 | 原因 |
|---|---|---|
| 目标位置 / 组件 | 保留 Git for Windows 的标准位置与默认组件（包含 Git Bash）。快捷方式、Git GUI、文件关联和 Git LFS 按需选择。 | 保证标准自动检测正常工作；WSL 的 bash 不能替代。 |
| 默认编辑器 | Nano，或 Visual Studio Code / 你已安装的常用编辑器。 | 选择你习惯用于编写提交信息的编辑器；不必使用 Vim。 |
| 初始分支名称 | 覆盖为 `main`。 | 仅影响新建仓库；现有分支不受影响。 |
| PATH | **Git from the command line and also from 3rd-party software**（中间选项，为 Freehand DG 稳定运行所必需）。 | Freehand DG 需要在 PATH 中找到 `git.exe`；避免用 Unix 工具全局覆盖 Windows 系统命令。 |
| SSH 可执行文件 | 内置 OpenSSH（Bundled OpenSSH）。 | 无需额外配置 SSH 即可使用。仅当你已有受管 SSH 配置时再选择外部 OpenSSH。 |
| HTTPS 传输后端 | 原生 Windows Secure Channel 库（Schannel）；也支持 OpenSSL。 | 使用 Windows 受信任证书存储，特别适合企业设备。切勿禁用 TLS 校验。 |
| 行尾符转换 | Checkout as-is, commit Unix-style line endings（推荐用于跨平台代码）。 | 避免意外转换；始终遵守仓库的 `.gitattributes` 与项目规范。 |
| Git Bash 终端模拟器 | MinTTY（默认）或 Windows 控制台，按个人喜好选择。 | 仅影响你手动打开的 Git Bash 窗口，不影响 Freehand DG 的内置终端。 |
| `git pull` 默认行为 | Only ever fast-forward（推荐）。 | 当分支分叉时 Git 会暂停并由你决定，而不会静默执行 merge 或 rebase。 |
| 凭据助手 | Git Credential Manager。 | 需要时可通过浏览器安全登录。GitHub CLI 相互独立且为可选；切勿在聊天中粘贴密钥。 |
| 额外 / 实验性选项 | 启用文件系统缓存；除非项目明确要求且宿主环境支持，否则保持符号链接关闭。实验性选项保持默认。 | 避免不必要的 Windows 更改与额外权限要求。 |

完成 Git 安装后，请关闭并重新打开终端。在**新的 PowerShell 窗口**中检查：

```powershell
git --version
where.exe git
```

接着从开始菜单打开 **Git Bash** 并运行：

```bash
bash --version
git --version
```

两项检查都应输出版本号。如果 PowerShell 找不到 Git，请重新运行 Git 安装程序并选择中间的 PATH 选项，或联系管理员。如果缺少 Git Bash，请安装标准版 Git for Windows。重启 Freehand DG 并检查 **设置 → GitHub → 工具**。请遵守所在组织批准的安装与安全策略。Freehand DG 的安装程序和卸载程序绝不会修改或删除你现有的 Git 设置、仓库、凭据或 Git 安装。

### 更新推送机制

目前自动检查 Microsoft 新版本的机制（`watch-upstream`）已停用。每当 ADADP 在 GitHub 上发布新的 DG 版本时，桌面应用会根据你的设置进行检查与下载。

```mermaid
flowchart TD
    RL["ADADP 在 GitHub 发布 Freehand DG 新版本"]
    RL --> A["应用在启动 15 秒后静默检查，<br/>此后每小时检查一次（若开关已启用），<br/>或通过 帮助 → 检查更新… 手动触发"]
    A --> Q{"是否有更新版本？"}
    Q -- "否" --> Z["不显示提示<br/>（更新窗口显示：已是最新版本）"]
    Q -- "是" --> D{"是否开启后台下载？"}
    D -- "否" --> AV["提示：有可用更新。<br/>下载"]
    AV --> V
    D -- "是" --> V["静默下载，并使用 latest.yml 中的<br/>SHA-512 进行校验"]
    V --> RS["提示：更新已就绪。<br/>重启以更新"]
    RS --> IN["在重启时，或退出且后台服务<br/>可安全停止时完成安装"]
    IN --> WN["新版本首次启动：<br/>自动打开一次“更新内容”"]
```

应用仅从 adadp/freehand-dg 读取版本信息，绝不请求 Microsoft 的发布源。自 0.1.5-win.3 起，更新体验与其他桌面应用一致：静默检查与下载，准备就绪后在侧边栏底部上方显示小提示；点击 **重启以更新** 即可安装，退出 Freehand DG 时也可自动安装。设置 → **常规** → **更新** 中有两个开关（**自动检查更新**、**在后台自动下载更新**），默认均开启。**帮助 → 检查更新…** 会打开独立的更新窗口，展示检查状态、新版本与说明、下载进度及 **重启以更新** 按钮。

关闭自动下载后，提示会显示 **有可用更新** 及 **下载** 按钮。在更新窗口中点击 **稍后** 会保留已下载的更新，直到下次重启或退出。更新完成后，**更新内容（What's new）** 会自动打开一次——与 **帮助 → 更新内容** 窗口完全一致，左侧列出所有版本并默认选中最新版本（见下表）。

### 安全关闭 Freehand DG 与更新

- **最小化**（`–`）会将 Freehand DG 留在任务栏。**关闭**（`X`）默认将窗口隐藏到系统托盘，点击托盘图标即可恢复。若在 设置 → **常规** 中关闭 **关闭时最小化到托盘**，关闭最后一个窗口会退出桌面应用。
- **文件 → 完全退出 Freehand**（Ctrl+Q）或托盘中的相同命令会保存草稿并停止空闲服务。请先完成运行中的任务并关闭集成终端，否则无法完全退出。
- 后台服务默认在 **空闲 10 分钟** 后停止。只要有聊天任务正在运行、终端处于打开状态，或有 Freehand DG 页面（包括其他浏览器标签页）正在监听更新，服务就不视为空闲。关闭应用窗口本身并不会启动固定的 10 分钟倒计时。
- 更新前，请等待活跃任务结束，保存草稿与终端中的工作，并关闭不需要的终端及其他 Freehand DG 页面。应用内更新请使用 **重启以更新**；已下载的更新也可能在退出时安装。如果服务正忙或无法安全停止，Freehand DG 会推迟安装。
- 手动升级时，请在运行安装程序前使用 **文件 → 完全退出 Freehand** 或托盘中的相同命令。如果服务仍在运行，请推迟升级，不要强行结束进程以绕过警告。
- **升级至基于 0.2.0 的发行版：** 升级前请务必阅读本节开头的独立主目录提示。旧数据配置文件不会自动迁移。
- **更早的安装版本。** 安装程序文件名在 0.1.6-win.4 中发生了变更。如果你当前运行 0.1.6-win.2 或更早版本，请先备份旧配置文件，然后手动下载、校验并运行最新的 DG 安装程序。

### 原生移植的技术差异

- **Git Bash。** 模型命令、`!commands` 和钩子均在 Git for Windows 的 `bash.exe` 中运行，绝不使用 WSL 的 `bash.exe`。在该 Shell 内，Windows 路径格式为 `/c/...`。
- **ConPTY。** 内置终端采用上游原生的 Windows ConPTY，不再依赖 pywinpty。它会依次检查 `FREEHAND_TERMINAL_SHELL`、受支持的 `SHELL`、Git Bash、PowerShell，最后回退到 cmd。该用户终端与智能体使用的 Git Bash 工具相互独立。
- **ACP。** `freehand acp` 在 Windows 上的工作方式与 Linux 和 macOS 相同：通过 stdin 和 stdout 传输 JSON-RPC。由于 Windows 管道无法轮询，应用通过后台线程读取 stdin，且写入为阻塞模式。Windows 版 Python 不支持 Unix 套接字，因此供模型 `freehand mcp` 命令与会话 MCP 服务器通信的代理监听在回环端口上，每次请求都附带会话文件夹中的密钥。这些服务器在各自的进程组中隐藏启动，并使用 `taskkill /T` 停止。
- **隐藏控制台。** 后台进程（git、bash、钩子、MCP 服务器）均无控制台窗口启动，不会闪烁黑框。自 win.2 起，桌面启动器也完全不带控制台窗口。

### Windows 版新增功能

| 功能 | 位置 | 说明 |
|---|---|---|
| GitHub | 设置 → **GitHub** | **工具：** 显示 gh 和 Git for Windows 是否已安装及其版本，并在展示命令且经你确认后提供 **使用 winget 安装…**。<br/>**账户：** **使用 GitHub 登录** 会运行 `gh auth login --web --git-protocol https`，显示一次性验证码并提供 **复制代码**，同时打开 github.com/login/device。登录后提供 **配置 Git 凭据**（`gh auth setup-git`）和 **退出登录…**。<br/>**MCP：** **添加 GitHub MCP 服务器** 开关会添加 `https://api.githubcopilot.com/mcp/`。其请求头为 `Bearer ${gh:token}`，Freehand DG 每次都会向 gh 请求令牌而绝不将其持久化存储。 |
| MCP 安装器 | 设置 → **MCP 服务器** → **从注册表 / 仓库添加** | 可搜索官方 MCP Registry 或输入 GitHub 仓库 URL。支持 npm（`npx`）、PyPI（`uvx`）、Docker 镜像与远程服务器（streamable HTTP、SSE）。在你确认之前不会执行任何操作。 |
| 技能安装器 | 设置 → **技能** → **安装…** | 支持读取 GitHub 仓库、`tree/<branch>/<path>` 子目录或 `.zip` 文件。列出发现的技能、校验 front matter，点击 **安装** 后将每个技能完整安装到你的技能文件夹中。 |
| 导入… | 设置 → **技能** → **导入…** | 用于导入单个 `SKILL.md`。自 win.3 起，在此选择 `.zip` 会自动打开“安装…”预览。其他非文本文件会被拒绝并提示。名称取自 front matter 或文件名生成的 slug。 |
| 关闭时最小化到托盘  |  设置 → **常规** | 默认关闭窗口将其隐藏到托盘。单击图标可恢复窗口；菜单提供显示与完全退出，后者会保存草稿并停止空闲服务。 |
| 关于 | **帮助 → 关于 Freehand DG** | 独立窗口，展示构建版本、上游版本与提交、非官方构建声明、版权信息，以及仓库、许可证和第三方声明链接。跟随主题与语言，按 `Esc` 或标题栏关闭按钮即可关闭。 |
| 更新 | 自动检查；**帮助 → 检查更新…**；设置 → **常规** → **更新** | 启动 15 秒后静默检查，运行期间每小时检查一次（以及休眠唤醒后），后台下载并在侧边栏显示 **更新已就绪 → 重启以更新**；退出时也可安装。**检查更新…** 会打开更新窗口（检查中、已是最新、新版本与说明、进度、重启或错误）。两个开关默认均开启：自动检查与自动下载。 |
| 启动 | 设置 → **常规** → **启动** | 两个开关，默认均**关闭**：**最大化启动 Freehand DG** 与 **全屏启动 Freehand DG**。下次启动时生效；窗口以主题背景色隐藏创建，再以最大化或全屏显示，无闪烁。两项互斥：开启一项会自动关闭另一项（若配置文件中同时开启，以全屏为准）。按 `F11` 退出全屏。会记住上次常规窗口位置，若所在显示器已断开则自动重置。 |
| 更新内容（What's new） | 更新后首次启动自动打开；**帮助 → 更新内容**；设置 → **关于** → **更新内容** | 与“关于”和更新窗口风格一致（跟随主题、希伯来语 RTL、无闪烁，支持按 `Esc` 或标题栏关闭）。左侧列出所有版本，最新在顶并默认选中；所选版本展示两部分：**原版 FreeHand 变更**（每个上游版本的首个构建显示）与 **本 Windows 版变更**（新增、变更、修复）。更新后自动弹出与从菜单打开的外观和行为完全一致。**下次启动时再次显示** 每次打开均默认不勾选；无论以何种方式关闭都会标记为已读，仅勾选时才会在下次重现。全新安装不会弹出。 |
| Freehand DG 手册 | **帮助 → Freehand DG 手册**（`F1`）或 设置 → **Freehand DG 手册** → **打开手册** | 在独立窗口中打开本手册。完全离线运行：Markdown 查看器与 Mermaid 图表均内置在应用中，无需联网加载。左侧目录和 `#` 锚点链接支持页内跳转，外部网页链接通过默认浏览器打开，配色跟随应用主题（无白屏闪烁）。 |
| 希伯来语 | 设置 → **外观** → **语言** → **עברית** | 翻译界面文本（侧边栏、设置、面板、按钮与提示）。Freehand DG、MCP、GitHub、Git、gh、`SKILL.md` 和 `AGENTS.md` 等名称保留英文。应用菜单（File、Edit、View、Window、Help）、托盘菜单、更新与恢复对话框以及 **关于 Freehand DG** 窗口同样跟随语言并即时重建。自 0.1.5-win.2 起整页支持从右向左（RTL）排版，侧边栏位于右侧且即时切换。代码、路径、终端与图表保持从左向右，每条聊天消息跟随自身文本方向。手册以希伯来语（`FREEHAND-MANUAL.he.md`）RTL 打开，缺失时回退为英文。模型选择器及发送按钮旁的模型标签中，品牌图标在希伯来语和英语下均与名称保持间距。 |
| 主题 | 设置 → **外观** → **主题** | 除跟随系统、浅色和深色外，还提供 **CAB Parchment**（暖纸色调主题）与 **Omarchy (Tokyo Night)**（深蓝色主题），均采用 ADADP CAB 应用配色，涵盖主页面、设置、下拉菜单、手册及其图表以及“关于”窗口。 |

```mermaid
flowchart TD
    S["设置 → MCP 服务器 →<br/>从注册表 / 仓库添加"] --> Q["搜索 MCP Registry<br/>或粘贴 GitHub 仓库 URL"]
    Q --> C["选择服务器"]
    C --> W["选择运行方式：<br/>npx、uvx、docker 或远程"]
    W --> F["填写设置；密钥<br/>填入密码输入框"]
    F --> P{"运行环境是否已安装？<br/>Node.js、uv、Docker"}
    P -- "否" --> WI["使用 winget 安装…<br/>（确认后执行）"]
    WI --> RV
    P -- "是" --> RV["检查并添加…：精确命令、<br/>来源及密钥存储位置"]
    RV -- "取消" --> S
    RV -- "添加并测试" --> ST["密钥以 Freehand/NAME 形式<br/>保存至 Windows 凭据管理器"]
    ST --> CF["服务器写入 config.json；<br/>文件中仅记录密钥名称"]
    CF --> TT["测试：获取服务器的工具列表"]
```

### 可选的 Anthropic 缓存保活

在 Windows 上，付费缓存刷新默认关闭。在普通 Anthropic 会话中，在长时间命令执行期间刷新提示词缓存可能会产生服务商费用，即便最终并未生成回复。会话总计会包含这些费用并单独列出。Delivery Guard 始终禁用此类刷新。

如需启用，请在 `config.json` 现有的 JSON 对象中添加 `"cache_keepalive_s": 240`。请选择大于 0 且小于 300 秒的间隔；设为 `0` 或 `null` 表示禁用。已保存的会话可能会保留显式设置的间隔。

禁用缓存刷新的配置示例：

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**从这里开始。** 选择**试用 Delivery Guard**，体验清晰标注的引导演示，了解代码变更和测试预期值变更。这些示例不会调用模型、创建文件或记录交付决定。进行真实审查时，选择**审查我的修改**，并在 Git 中选择可用的文本 diff。明确发送前，请检查需求、将提交的文本和处理路径。审查暂存 diff 前，请先暂存计划包含的修改。

审查完成后，选择**查看证据**，为该确切审查回执创建封存。表单错误会保留选定的审查及已输入的字段。与审查关联的批准、无关联审查的手动批准和历史决定具有不同标签；检查通过不等于接受交付。如果关联证据发生变化，请重新审查并封存新回执。最后检查时间表示一次观察，而非持续监控。决定前请检查当前状态。确认表示接受某条具体发现，不代表解决问题或批准交付。可选的 Commit 建议显示最近记录的证据和未经验证的覆盖范围，不会在确认时重新扫描或阻止 Git。

[观看审查演示](https://freehand.adadp.com/#demo)（35 秒）· [观看计费示例](https://freehand.adadp.com/#evidence)（42 秒）

在计费示例中，审查涵盖 `return subtotal + tax`。有人在你封存证据前删掉了 `+ tax`。Delivery Guard 检测到这一变化并禁用 **记录审批（Record approval）**。请重新审查更新后的 diff 并封存新的回执后再做决定。演示中的模型回复为脚本预设；本地证据检查运行在测试 Git 项目上。

**路由与回执。** 发送（Send）旁的指示器会显示 普通聊天（Regular chat）、受保护 Review（guarded Review）或本地 Probe、Work、Verify。发送前预览会列出所选连接、时间上限和尝试上限；命令头不属于 Review 正文。宿主在发送时会重新校验全部条件。被拦截或格式错误的命令会保留你的草稿不动。回执区分允许、预留与已发送的尝试次数、本地清理状态、观测用量以及处于 HOLD 的验收状态；无可用用量时显示为 Unknown。Git 操作“Review selected diff”会打开显式审查预览；发送前请补充需求并核对所选文本及左右侧。如果 diff 已变更，请刷新并重新选择。复制（Copy）会保留正在使用的草稿。“自上次检查点以来的更改”（Changes since last checkpoint）对比的是聊天检查点而非 Git 状态，包含手动编辑；查看仓库变更请使用“查看 Git 更改”（View Git changes）。显示名称 Freehand DG 不会改变现有的产品或配置文件标识。

点击 **附件（Attach）** 旁的 **Delivery Guard** 盾牌图标。面板介绍 **Probe**、**Review**、**Work** 与 **Verify**。盾牌默认打开 Probe——一项本地能力检查。在斜杠菜单中选择 `/adadp-delivery-guard` 会打开同一面板且不会发送。展开 **参数与限制（Parameters and limits）** 可查看两种 Probe 形式。**插入示例（Insert example）** 会填充符合条件的空输入框且不发送；请编辑示例后再显式点击 **发送（Send）**。如果输入框内已有文本（包括空格）、附件或正忙，请使用 **复制（Copy）**。打开或关闭面板绝不会激活 Guard，也不会改动你的草稿。

可使用 Delivery Guard 审查方案、发现遗漏需求，或在不修改文件的前提下试运行并验证小段文本编辑。它已内置且默认关闭，仅由你直接从聊天输入框发送的命令触发。普通聊天不受影响；每条命令仅作用于单轮对话。

**从 Probe 开始。** 单独粘贴以下任一行。它会检查本地能力，不发起任何模型调用。即使斜杠提示不可用，第二种形式也同样有效。

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**审查文本（Review）。** 命令必须从第一个字符开始，参数之间以空格分隔，并在下一行填写你的请求。宿主会将你的审查文本与固定指令一并发送，不包含先前聊天、项目指令与附件。该操作使用你常规的 Freehand DG 模型连接，最多尝试一次模型调用，禁用工具、子智能体、回退与自动重试。请将所需的要求或检查点直接写在文本中。

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**内联 Work 与 Verify。** 在新聊天中，先发送 Work，再在同一聊天中以第二条消息发送 Verify。Work 会在你提供的文本中替换一处字面匹配，并将私密候选结果保存在该聊天本地；Verify 则将已保存的候选结果与预期文本进行比对。下方 Verify 示例已包含本样例的摘要（digest）；处理你自己的文本时，请从 Work 回执中复制候选摘要。这两个命令均不调用模型，也不打开项目文件。请勿在这些示例中粘贴密钥。

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| 参数 | 含义 |
|---|---|
| `mode` | `review` 用于审查文本，`work` 用于一次字面替换，`verify` 用于校验已保存结果。 |
| `wall` | 单轮墙钟时间上限：正整数加单位 `s`（秒）或 `m`（分钟）。 |
| `calls`、`tools`、`agents` | 三者必须同时提供。Review 使用 `1/0/0`，Work 或 Verify 使用 `0/1/0`。唯一的内置操作是本地文本处理，并非授予运行工具的权限。 |
| `order`、`batch` | 仅 Work 和 Verify 必填。名称必须以 ASCII 字母或数字开头，且仅包含字母、数字、下划线或连字符（最长 64 个字符）。校验候选结果时需使用相同的 order、batch 和 allocation。 |
| `allocation` | Work/Verify 必填，且在同一订单（order）内固定不变。包含三个正整数：总操作时间（毫秒）、宿主总操作数和最大 Work 批次数。`30000:10:5` 表示 30 秒、10 次操作和 5 个批次。每次 Work 与新的 Verify 各消耗一次操作；复用已保存的完全匹配校验免费。 |
| `require`、`tokens` | Review 中可选的 `require` 以逗号列出宿主必须强制执行的约束（例如 `timer,calls,tools,agents`）。请勿填写 `tokens`：不支持硬性 token 上限。若要求的约束不可用，则返回 HOLD。 |

**停止与预算。** 这些规则仅适用于单个聊天中的单个订单，而非整个项目。当两处不同的修复均未通过校验，或存在两个未校验批次时，新的 Work 会被暂挂（held）。只要预算允许，仍可校验已有候选结果。消耗最快的预算维度在 **70%** 时发出警告，在 **85%** 时阻止新的 Work。达到总时间上限（**100%**）时，当前操作无法成功完成。操作数耗尽会阻止新的计费操作；批次数耗尽会阻止新批次，但不阻止允许的 Verify。已保存的精确校验始终可以复用。不支持跨聊天共享 Work/Verify 或项目级全局预算。

**阅读回执。** `FINISHED` 表示宿主完成了该步骤；Verify 仍可能报告不匹配，而且即便完全匹配也不代表发布审批。`HOLD` 表示缺少前置条件或被宿主拒绝：请检查首行命令、移除附件，并在 Verify 时使用相同的 order、batch 和摘要。若存在同名个人技能，两个副本都不会运行；请先解决命名冲突再重试。`TIMEOUT` 或 `CANCELLED`：请等待本地清理完成后再发送新消息——宿主无法确认服务商何时停止。`BUDGET_STOP`：请在允许时校验已保存结果，而不要重试被阻止的批次。`INCOMPLETE` 或 `ERROR`：请检查回执；已保存的中断预留不会因重新打开而重置。请勿重复未改动的任务，也不要仅为重置限额而另开新订单。

**可验证交付证据（可选，自 0.1.6-win.4 起）。** 这些本地命令记录了提出了什么要求、检查了什么内容以及由谁作出决定。它们绝不调用模型或访问网络，且在你发送命令前不会写入任何内容。每条命令都会生成一份带有 **Evidence** 区块（显示指纹）的宿主回执；验收状态保持 HOLD。

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` 记录需求、声明范围、排除项及项目状态（Git HEAD、变更和选定文件）的 SHA-256 指纹。添加 `"review":"<run>"` 可绑定已完成的 Review 回执。宿主在向模型分派任务前完成有界的初始工作区观测，并记录独立的结束观测。模型的截止时间不会延长。封存要求起始、结束和封存时的观测一致且完整；审查期间或封存前发生的变更会造成状态偏离，观测不可用、不一致或未完成则会导致证据不完整。未完成、过期、偏离或不完整的绑定证据将被拒绝批准。实际提交给模型的输入、观测到的工作区状态和封存范围彼此独立；文件出现在封存中并不证明模型审查过该文件。独立封存是 `CAPTURED`，而非模型审查。
- `evidence=status` 将最新封存（或 `{"seal":"<run>"}`）与当前项目状态对比，若提交、工作树或被审查文件发生变化，则将证据标记为 **过期（stale）**。可添加 `{"requirement":"..."}` 以检查某项需求是否与已封存需求一致。
- `evidence=approve` 配合 `{"decision":"approved"}` 或 `{"decision":"rejected"}` 将本地操作员决定与宿主结果分开记录。回执绑定 UTC 时间、本地操作来源、确切封存、绑定审查（如有）、证据指纹以及当前建议性检查记录。身份未经过独立认证；旧记录保留原有归属信息。过期、偏离、不完整或未完成的绑定审查，以及最新且不完整的建议性检查，均不得批准。从未运行的建议性检查为可选项。该决定不授权 GitHub 合并。
- 使用 `evidence=acknowledge` 并提供来自 `evidence=status` 的确切 `seal`、`check` 回执及 `finding` ID，可选添加 `note`。确认表示接受特定的已记录发现，并不代表该问题已经解决或交付已经获批。新的检查或封存不会继承确认。确认是可选项；不完整的检查仍会阻止批准。
- `evidence=checkwash` 运行现有的实验性本地测试完整性检查，而非原生 CheckWash 引擎。`evidence=checkwashrun` 显式调用内置的 CheckWash 0.13.2；请提供 `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}`，或在证据面板中选择运行 CheckWash。该功能要求当前有效且干净的 Git 封存、已提交内容的确切原始字节、非空的祖先提交范围，以及受支持的常规 Git for Windows 对象存储。两个提交 ID 都必须是完整的小写 ID。本地一次性副本排除忽略和未跟踪内容，使用经过清理的环境和固定 Git 路径，且绝不上传发现。共享的 30 秒截止时间、6,000 个对象/路径限制、32 MiB 对象/打包限制、256 KiB 输出限制及 200 项发现限制适用。浅层/替代/承诺对象存储、链接工作树、重解析点、子模块、未经验证的过滤器或编码、不可读的输入以及不受支持或为空的范围，都会被拒绝或明确标为不完整/不适用。已接纳但不完整的结果会阻止批准，直至重新运行并得到完整结果。原生检查通过仍可能包含建议性发现；没有发现并不能证明正确性或已经检查目标。
- `evidence=offscript` 导入操作员提供并绑定至确切封存的记录。旧版 `commit` 和 `result`（`PASS` 或 `FAIL`）格式仍受支持。更丰富的 `record` 包含 `base`、`head`、`exit_code`、可选的 `contract_sha256` 和 `adapter`（schema_version、gate、version、verdict 和 findings）。实际记录及适配器摘要与所声称的外部哈希值明确区分。与任务无关的源适配器 `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` 输出 OffScript 协议 v1（allow/0、flag/1、error/2）；不支持任务契约。关卡结果并非批准；导入的来源信息由操作员提供，未经独立验证。不包含盲测语料库或评分。
- 证据面板提供相同的本地操作，包括原生 CheckWash 及发现确认。打开面板、普通聊天、重放或导入证据均不会启动引擎。正在运行的检查可以取消，而不影响无关的对话工作。
- `evidence=export` 将绑定至已封存提交的 **本地 PR 就绪报告**（Markdown）写入聊天的 `delivery-guard-evidence/` 文件夹。添加 `{"preview": true}` 可在不写入文件的情况下预览。保存时必须提供 `"expected_digest"`（即预览报告的 SHA-256）；若预览后证据发生变化，保存会被拒绝且不写入文件，需重新预览，以确保保存的文件与你审阅的内容完全一致。添加 `{"pull_request":12}` 可为指定 pull request 打标签；省略则生成绑定至提交的本地文件。系统会尽力移除令牌、密钥和本地绝对路径，但脱敏属于尽力而为（best-effort）：分享前请务必检查预览内容。绝不会向 GitHub 上传或写入任何内容。

**交付证据（Delivery evidence）面板。** 点击聊天标题栏中的 **Evidence**，或点击 Delivery Guard 回执上的 **View evidence** 即可打开。它显示在可见聊天旁，支持全部二十种语言和四种主题。面板展示证据当前是最新、过期还是不完整，将宿主结果（Captured 或绑定审查的结果）与你的决定（待定、已批准或已拒绝）分开显示，并在 **Fingerprints & scope details** 下展示已封存的输入、指纹与范围。**Advisory checks**（标有 **Not approval**）可用于运行测试完整性检查和附加 OffScript 记录。**Check current state**、**New seal...**、**Record approval...**、**Reject...** 和 **Export...** 执行与手动输入命令相同的本地操作；**Export...** 会在保存或复制前展示本地 PR 就绪报告的预览。批准和拒绝仅在你确认后才会记录。点击回执上的 **View evidence** 会打开该回执对应的封存；点击审查回执上的该按钮则会打开绑定到该审查的最新封存。面板请求与确认均绑定至所属聊天及所选封存或审查，切换聊天或选择绝不会展示或改动其他聊天/选择的证据。对于尚无封存的审查回执，**View evidence** 会显示 **No seal for this review** 并在封存表单中预选该审查，而不会误显示更晚的无关封存。在首次封存之前，面板会列出可供绑定的审查回执。

证据保留在其封存所在的聊天中。指纹仅证明内容未被篡改，并不构成审批。

### 版本与发布历史

版本命名格式为 `<upstream version>-win.<n>`，标签为 `v<version>`。例如 `0.1.3-win.3` 表示基于 FreeHand v0.1.3 的第三个 Windows 构建版。

| 版本 | 日期 | 主要变更 |
|---|---|---|
| 0.1.3-win.1 | 2026年12月9日 | 首个原生 Windows 构建版（基于 FreeHand v0.1.3），更新来自本仓库 |
| 0.1.3-win.2 | 2026年12月9日 | 关闭时最小化到托盘、“关于 Freehand DG”、设置 → GitHub、MCP 安装器、技能安装器。修复：启动闪烁 cmd 窗口、模型分组重复、下拉框不可读、技能删除问题 |
| 0.1.3-win.3 | 2026年12月9日 | 导入… 将 `.zip` 转入技能安装器并拒绝二进制文件。CI 增加技能页面测试 |
| 0.1.3-win.4 | 2026年12月9日 | **帮助 → Freehand DG 手册**（`F1`）及 设置 → **Freehand DG 手册**：支持图表的离线手册查看器。设置 → 外观 → 语言新增希伯来语（עברית） |
| 0.1.4-win.1 | 2026年12月9日 | 基于 FreeHand v0.1.4：令牌 Cookie 安全修复、数学公式与图片预览、撤销时保留你的编辑。Windows 补丁移植至内置 CLI 的 MCP worker；`freehand acp` 暂不可用 |
| 0.1.4-win.2 | 2026年12月9日 | `freehand acp`（ACP 会话）支持 Windows。希伯来语覆盖菜单、托盘、对话框与“关于”，另含 138 条界面文案及希伯来语手册（查看器支持 RTL） |
| 0.1.4-win.3 | 2026年12月9日 | ACP：修复 Windows 阻塞写入超时及进程、路径和锁测试；Windows CI 必须运行两套上游 ACP 测试。 |
| 0.1.5-win.1 | 2026年12月10日 | 基于 FreeHand v0.1.5：回退上下文压缩、终端转义序列防护与优化鼠标复制、私密 `~/.freehand` 以及 MCP 与撤销修复。移植 Windows 补丁；主目录权限检查不再在 Windows 上报错；新增压缩提示的希伯来语翻译 |
| 0.1.5-win.2 | 2026年12月11日 | 界面打磨版本：手册深色打开无白屏闪烁、全部界面文案支持希伯来语、希伯来语 RTL 布局、CAB Parchment 与 Omarchy (Tokyo Night) 主题，以及全新样式的“关于”窗口 |
| 0.1.5-win.3 | 2026年12月11日 | 静默自动更新（检查、后台下载、“重启以更新”、退出时安装），设置中新增两个开关，并以独立更新窗口替代 Windows 系统弹窗。修复希伯来语模型选择器图标间距；加宽“关于”窗口并移除“关闭”按钮 |
| 0.1.5-win.4 | 2026年12月11日 | **设置 → 常规 → 启动**（最大化、全屏）与更完善的窗口位置记忆；更新后及 **帮助 → 更新内容** 打开的 **更新内容** 窗口，分别展示原版 FreeHand 与本构建版变更；更新手册 |
| 0.1.5-win.5 | 2026年12月12日 | 应用运行期间改为每小时检查一次更新（原为每 4 小时）并在休眠唤醒后检查。内部改进：overlay 源码准备、源码一致性校验、锁定构建工具、草稿发布流程。无应用行为变更 |
| 0.1.5-win.6 | 2026年12月12日 | 安全加固：远程 MCP 服务器不会向其他地址或明文 HTTP 发送凭据、添加 MCP 服务器严格按确认内容安装、更严格的技能导入、Windows 密钥仅存凭据管理器、严格校验更新元数据以及未签名安装程序明确提示。无新功能 |
| 0.1.5-win.7 | 2026年12月15日 | 仓库迁移至 **adadp/freehand-windows**（链接、“关于”与更新地址同步更新；已安装副本继续正常更新）。更新后弹出的 **更新内容** 现与 **帮助 → 更新内容** 完全一致，左侧列出所有版本。全局统一细滚动条 |
| 0.1.5-win.8 | 2026年12月15日 | 全应用采用无箭头细滚动条。**更新内容** 详情面板滚动条紧贴窗口边缘，版本列表增加内边距。Windows 高对比度主题保留系统滚动条。 |
| 0.1.6-win.1 | 2026年12月20日 | 基于 FreeHand v0.1.6。新增 Delivery Guard 0.3.0、Windows 右键上下文菜单及可选 Anthropic 缓存刷新。修复 Windows 文件夹操作及已命名/置顶聊天的发现问题。 |
| 0.1.6-win.2 | 2026年12月22日 | Freehand DG 品牌标识、Ribbon 图标、Delivery Guard 预览与选定 Git diff 审查、改进的文件选择与检查点 Changes、已命名聊天草稿以及可选的 Git for Windows 安装。 |
| 0.1.6-win.3 | 2026年12月24日 | 安装程序欢迎页、完成页、页眉以及 Setup 与卸载程序采用 Freehand DG Ribbon 视觉资源。Delivery Guard Review 在离线预览中接受已保存的可刷新 ChatGPT 登录，并在显式点击 Send 时刷新过期令牌。审查保留预览时的连接与账户；发送前退出或切换连接会停止发送而非改用其他凭据。安装 ID、目录、快捷方式与 Setup 文件名保持不变。 |
| 0.1.6-win.4 | 2026年12月24日 | 欢迎页展示双行标语“Give your AI agents a free hand.” / “Keep the final say.”（希伯来语使用对应译文）。Setup 文件名改为 `Freehand-DG-Windows-<version>-x64-Setup.exe`；更新器仍兼容旧文件名。Delivery Guard 新增可选本地证据命令：SHA-256 回执指纹、宿主结果与人工决定分离、过期证据标记、带预览的本地 PR 就绪报告、本地测试完整性检查（实验性）及操作员提供的可选 OffScript 记录。封存可绑定至 Delivery Guard 审查回执，否则为状态快照（`CAPTURED`）。不完整证据默认拒绝通过（fail closed）。可折叠的 Delivery evidence 面板在聊天旁展示证据。 |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 2026年12月27日 | 基于支持原生 ConPTY 的 Microsoft FreeHand v0.2.0 Preview。DG 使用独立配置文件 `.freehand-dg`。旧聊天保留在原处且不自动导入。 |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 2026年12月28日 | 界面、手册和更新说明均支持九种语言。全新安装时默认使用独立的 DG 文件夹。安装程序会检查是否仍有 DG 进程在运行。 |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026-12-30 | Undo 安全性、13 种语言、数字签名安装程序及独立验收记录。 |
| 0.2.2-win.1 | 2026-12-30 | 迁移到 Microsoft v0.2.2、18 种语言及有限的检查点存储；保留 DG 保护措施。 |
| 0.2.2-win.2 | 2026-12-31 | Delivery Guard 审查绑定和本地决定归属、发现确认、可选 CheckWash 和 OffScript 证据，以及更新说明修复。 |
| 0.2.2-win.3 | 2026-12-31 | 更清晰的 Delivery Guard 回执将操作结果、确切的本地决定来源和当前批准资格分开显示。技术详情仍然可用，被动状态读取仍记录在审计日志中，但不会使对话拥挤。 |
| 0.2.2-win.4 | 2027-01-01 | 新增阿拉伯语和印地语，桌面界面、手册、发布历史、无障碍功能和欢迎插图现支持 20 种语言。 重新设计“试用 Delivery Guard”，提供清晰可辨的示例卡片、更好的间距、键盘焦点和适配主题的样式。模态窗口打开时不可用的原生命令将禁用，关闭后恢复。 |

### 数据与密钥的存储位置

| 位置 | 内容 |
|---|---|
| `%USERPROFILE%\.freehand-dg\`（或 `%FREEHAND_HOME%`） | 会话、`config.json`（设置与 MCP 服务器）、`auth.json`（模型登录与密钥）、`skills\`、`AGENTS.md`、快照 |
| Windows 凭据管理器，`Freehand/<NAME>` | 由 MCP 安装器保存的密钥。`config.json` 中仅保存 `${secret:NAME}` |
| gh 自有凭据存储 | GitHub 令牌。Freehand DG 在需要时通过 `gh auth token` 获取 |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | 桌面偏好设置：窗口位置、快捷键、`minimizeToTray` |

### 已知限制

- 模型的 Shell 为 Git Bash，因此路径格式为 `/c/...`。
- 持久化 MCP 服务器在每次调用时都会重新启动。
- Windows 上的 ACP 采用阻塞写入客户端的方式，若客户端停止读取可能会阻塞；Linux 与 macOS 上可检测并退出。
- 在支持剪贴板图片的终端中，未粘贴文本时 Ctrl+V 可以附加图片。真彩色终端使用其支持的颜色。
- MCP 安装器会运行服务器代码，因此请仅添加受信任的服务器。仅支持 stdio 包与远程服务器，从仓库推断的启动命令可能需要手动调整。
- 使用 winget 安装可能会请求 Windows 权限，新安装的工具可能需要重启 Freehand DG 后才能被检测到。
- 请在 GitHub 发布说明中核对你所用构建版本的数字签名状态。
- 系统恢复对话框虽已翻译，但仍以从左向右方向显示（更新功能使用自有窗口）。日期采用英文格式，模型回复语言取决于模型输出本身。

---


**分发信任：** 请在 GitHub 发布说明中核对安装程序的签名状态，切勿默认其已签名。SHA-256 与 SHA-512 校验仅验证文件与受信任发布元数据的一致性，不代表独立的发布者身份认证。Windows 凭据使用凭据管理器保存；明文存储仅用于显式测试。携带凭据的远程 MCP 连接必须使用 HTTPS（本地回环地址除外）。

## 3. 推荐工作流

### 3.1 在 GitHub 仓库中工作

1. 登录一次：设置 → **GitHub** → **使用 GitHub 登录**。输入显示的验证码并选择 **配置 Git 凭据**。
2. 在终端中克隆仓库，例如 `git clone https://github.com/<owner>/<repo>`。
3. 在应用中选择 **文件 → 打开文件夹…**（`Ctrl+O`）并选择克隆后的目录。回答信任提示。
4. 在该项目中发起 **新建聊天** 并描述任务。在 **Changes** 中审阅结果。
5. 使用工作区概览中的 **Git 操作…** 提交并推送，或使用 **Commit, push & PR** 通过 `gh` 创建 pull request。

```mermaid
flowchart LR
    A["设置 → GitHub：<br/>登录、配置 Git 凭据"] --> B["git clone"]
    B --> C["文件 → 打开文件夹…"]
    C --> D["新建聊天：<br/>描述任务"]
    D --> E["审阅 Changes"]
    E --> F["Git 操作…：<br/>Commit, push & PR"]
```

### 3.2 从注册表添加 MCP 服务器

1. 打开 设置 → **MCP 服务器** 并滚动到 **从注册表 / 仓库添加**。
2. 输入名称或粘贴 GitHub 仓库 URL，点击 **搜索**，在匹配结果上点击 **选择**。
3. 在 **运行方式（Run with）** 中选择启动方式，并填写列出的设置项。
4. 点击 **检查并添加…**。核对精确命令与来源，然后点击 **添加并测试**。
5. 在新聊天中要求模型使用该服务器，模型会自行列出其工具。

### 3.3 安装并使用技能

1. 打开 设置 → **技能** → **安装…**。
2. 点击 **选择 .zip…** 选取技能 `.zip` 文件，或粘贴 GitHub URL 并点击 **读取（Read）**。
3. 在预览中勾选所需技能并点击 **安装**。通过 **导入…** 选择 `.zip` 时也会打开相同预览。
4. 在聊天中输入 `/android-kotlin` 要求模型使用该技能，或者直接描述 Android 任务，模型会自行读取合适的技能。
5. 日后如需移除，点击其旁的 **删除…**，确认后将删除整个技能文件夹。

```mermaid
flowchart TD
    A["设置 → 技能"] --> B{"来源"}
    B -- "zip" --> C["安装… → 选择 .zip…"]
    B -- "GitHub URL" --> D["安装… → 粘贴 URL → 读取"]
    C --> E["预览：勾选技能"]
    D --> E
    E --> F["安装"]
    F --> G["聊天：/android-kotlin<br/>或直接描述任务"]
```

### 3.4 审查与修正循环

Freehand DG 在运行命令前不会请求批准。你可以通过查看 diff 和撤销出错的轮次来保持掌控。

1. 提出修改需求，例如“为解析器添加测试”。
2. 本轮结束后，打开 **Changes**（标题栏中的标签）查看改动内容。
3. 在某个文件上选择 **批注 / 反馈** 并说明需要调整之处。批注会进入草稿，可继续补充后再发送。
4. 如果本轮效果不理想，点击 **撤销这些更改（Undo these）** 或 **还原此文件…（Revert this file…）**。
5. 重复上述步骤直至 diff 符合预期，然后提交更改。

### 3.5 保持版本最新

1. 无需任何手动操作：应用在启动 15 秒后及运行期间每小时静默检查更新，并在后台下载新版本（两个开关位于 设置 → **常规** → **更新**）。如需立即检查，请使用 **帮助 → 检查更新…**。
2. 下载完成后，侧边栏底部上方会显示 **更新已就绪**。点击 **重启以更新**，或在工作完成后退出 Freehand DG：只要后台服务可安全停止，更新就会自动安装。请先保存草稿与工作。若已关闭自动下载，提示会显示 **有可用更新** 与 **下载**。
3. 更新完成后，**更新内容（What's new）** 会自动打开一次，列出所有版本并选中最新版本。你可随时通过 **帮助 → 更新内容** 再次打开。
4. 可在 **帮助 → 关于 Freehand DG** 中查看当前版本。

---

## 4. 故障排除

| 问题 | 可尝试的解决方法 |
|---|---|
| SmartScreen 对安装程序发出警告 | 核对发布页的签名状态与 SHA-256。若不匹配或所在组织阻止该安装程序，请停止安装。 |
| “Git for Windows' bash.exe was not installed” | 安装 Git for Windows，或将 `FREEHAND_BASH` 设为 `bash.exe` 的完整路径 |
| 使用 winget 新安装的工具无法找到 | 重启 Freehand DG 以加载更新后的 PATH |
| 已添加的 MCP 服务器无响应 | 在测试步骤检查其设置，并确认已安装 Node.js、uv 或 Docker。在 设置 → **MCP 服务器** 中移除后重新添加 |
| GitHub MCP 服务器无法启用 | 请先在 设置 → **GitHub** 中登录。如果已有其他服务器命名为 `github`，请先将其移除 |
| Freehand DG 以最大化或全屏打开，但你不希望如此 | 在 设置 → **常规** → **启动** 中关闭相应选项。按 `F11` 退出全屏，取消最大化可恢复之前的常规窗口大小 |
| “更新内容”再次弹出，或想重新查看 | 它在更新后仅自动打开一次，或在关闭前勾选 **下次启动时再次显示** 后再次出现。可随时通过 **帮助 → 更新内容** 打开 |
| 关闭窗口后界面消失 | 窗口已最小化到系统托盘（默认开启）。点击托盘图标，或关闭 设置 → **常规** → **关闭时最小化到托盘** |
| 模型修改了错误的文件 | 使用 **撤销这些更改（Undo these）**、**还原此文件…（Revert this file…）**，或回退到你的某条消息之前 |

---

*由 ADADP AI 维护的 Windows 社区构建版。与 Microsoft 无关。*
