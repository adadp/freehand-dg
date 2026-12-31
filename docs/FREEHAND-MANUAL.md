# Freehand DG: overview and manual

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

This manual has four parts: what Freehand DG is, what the Windows edition adds, a few recommended workflows, and short troubleshooting notes. It describes upstream FreeHand v0.2.2 and Freehand DG 0.2.2-win.4. To change the manual language, go to **Settings → Appearance → Language**, select one of the twenty languages (English, Hebrew, Simplified Chinese, Traditional Chinese, French, German, Italian, Japanese, Russian, Spanish, Korean, Brazilian Portuguese, Polish, Dutch, Indonesian, Turkish, Ukrainian, Vietnamese, Arabic and Hindi) and reopen **Help → Freehand DG Manual** (F1).


> Undo and file-restoring rewind protect pre-existing ignored files when Git ignore rules or branches change. Default Changes output does not expose their contents. Historical checkpoints without enough evidence preserve ambiguous files or refuse restoration; a missing turn end refuses restoration. Back up your files and inspect proposed changes before restoring. File restoration is refused before changing files or conversation history if required checkpoints or saved content are unavailable. Checkpoints may depend on Git objects in your project that can disappear during repository cleanup; they are not a backup. The Windows checkpoint wait is bounded at ten seconds. New snapshots skip common partial downloads and individual files over 10 MiB. The combined changed-content budget is 100 MiB per turn; insufficient disk space or an exceeded turn budget can leave a turn without a recoverable checkpoint. Each session retains up to 100 checkpoints, and file history expires after 30 days without a new checkpoint or recorded turn end. A surviving message commit does not prove an expired or discarded checkpoint still covers file restoration. Undo history is not a backup. Completed checkpoints that were legitimately consumed by a successful restore no longer prevent a subsequent healthy Undo. If restoration history cannot be finalized, further file restoration is refused; files or conversation history may already have changed. Inspect the workspace and history before further Undo; do not repeat the restore. A push normally targets the current branch name on the selected remote, even when the branch tracks a differently named branch. Explicit upstream or tracking settings are honored. Push and pull request confirmations show the precise push destination, and Pull shows the tracked branch.

## Contents

1. [What Freehand DG is](#1-what-freehand-dg-is)
2. [Freehand DG for Windows](#2-freehand-dg-for-windows-adadpfreehand-dg)
3. [Recommended workflows](#3-recommended-workflows)
4. [Troubleshooting](#4-troubleshooting)

---

## 1. What Freehand DG is

The logo animates when the window opens and when you start a new conversation. If Windows requests reduced motion, the static logo is shown instead. To check this preference, open Windows Settings → Accessibility → Visual effects → Animation effects.

Freehand DG is ADADP's Windows community build of FreeHand, an agent harness from Microsoft Research. It gives a frontier model a short description of its environment (about 200 words), one tool (`bash`), and control over its own context. You ask for something, and the model decides how to do it: which files to read, which commands to run, and what to keep in its memory.

You can use the DG desktop, browser and bundled CLI in three ways. They share sessions and settings when launched with the same DG data home. Use DG’s bundled `freehand.exe` if Microsoft FreeHand is also on PATH:

- **Desktop app:** a window with the conversation beside panels for **Files**, **Changes**, **Git** and **Preview**, plus a terminal drawer.
- **Browser interface:** run `freehand web` to open the same interface in a browser on `127.0.0.1`.
- **Terminal interface:** run `freehand` in a project folder. `freehand -p "task"` runs one task without interaction.

### How a conversation works

```mermaid
flowchart TD
    U["You: a request in the conversation"] --> C["Freehand DG adds context: folder, OS,<br/>AGENTS.md, skill list, MCP server names"]
    C --> M["Model"]
    M -- "runs a bash command" --> B["Shell: files, git, tests, builds"]
    B -- "freehand mcp call" --> X["MCP servers"]
    B -- "reads SKILL.md" --> S["Skills"]
    X --> B
    S --> B
    B -- "output" --> M
    M -- "reply" --> R["Result: answer, changed files, diff"]
    R --> U
```

- **Folders and projects.** The sidebar lists **Projects**, the folders you have worked in, each with its sessions. **Conversations** holds sessions without a project, which work in a folder Freehand DG makes under `~/.freehand-dg/workspaces/`. The first time you work in a folder, Freehand DG asks *"Do you trust the files in this folder?"*. The answer only decides whether that folder's `AGENTS.md` and project skills are given to the model.
- **Models and services.** You can sign in with a ChatGPT plan or use an API key. Services include OpenAI, Anthropic, GitHub Copilot (experimental), Amazon Bedrock, Azure, Google Vertex AI, OpenAI-compatible endpoints and gateways. `/model` or the model chip beside the send button switches the model. Settings → **Models** manages saved connections.
- **Tools.** The model has one tool, `bash`, and builds what it needs from it. It reaches MCP servers with `freehand mcp tools` and `freehand mcp call`.
- **Skills.** A skill is a folder with a `SKILL.md`. The model sees each skill's name, description and path, and reads the file when a task matches. Typing `/NAME` asks the model to use that skill.
- **AGENTS.md.** Your own `~/.freehand-dg/AGENTS.md`, and the `AGENTS.md` files of a trusted folder, are added to the first message.
- **No approval prompt.** Freehand DG has no sandbox, and nothing asks you before a command runs. Commands run with your account's rights. Keep a boundary around Freehand DG, for example a container or VM for code you don't trust. A `pre_bash` hook in `config.json` can refuse commands, and undo can put files back.

### Main capabilities

- Streaming replies, interrupting with **Esc**, and sending a message while the model works. That message goes to its next step, or steers the reply being written with GPT-6 models at OpenAI.
- Undo and rewind. Before each of your messages the files are snapshotted, and **Undo these** or `/undo` restores them. Restoring requires an available, valid checkpoint and saved content.
- A diff of what changed since your last message, with **Comment / feedback** on a file. The comment goes into your draft, not straight to the model.
- Git in the app: status, diffs, stage, commit, branches, fetch, pull, push, and pull requests through `gh`.
- Worktrees, an integrated terminal, and previews of files and local sites.
- Sessions: search, rename, pin, archive, export as a web page, and a trash you can restore from.
- New in v0.1.4: math in replies renders better, you can step and swipe between images in the preview, and undo and rewind keep your own edits. ACP sessions (`freehand acp`) let editors and other tools drive Freehand DG with per-session MCP servers. They also work in the Windows build since win.2. The browser interface no longer keeps its sign-in token in a cookie: the page removes it from the address and sends it in a header (upstream #289).

### Keep a conversation before sending a message

Click the title of a new conversation, press **F2**, or use `/rename` to name it before sending anything. This saves it locally without sending a message. If a new Git worktree is queued, clear that choice before naming the conversation without sending.

Give a conversation a title or pin it. It will appear in its usual section in the sidebar, and you can find it in **Search** or **Go anywhere**. An untouched empty conversation stays out of history. Archived conversations still appear in search. A **No project** conversation retains its original working folder when you copy or move its contents to a project; to open that folder, use **Files → Folder actions → Open working folder**.

### Settings sections

| Section | What it's for |
|---|---|
| General | How conversations behave, the editor files open in, notifications, and, in the Windows build, minimize to tray on close, **Startup** (start maximized or in full screen) and **Updates** (automatic checks and downloads) |
| Appearance | Theme (System, Light, Dark, and in the Windows build CAB Parchment and Omarchy), type, density, language (twenty languages) |
| Shortcuts | Change the keys for common actions |
| Models | The default model and connections, and signing in |
| Context | Optional automatic summarising of long conversations (off by default) |
| MCP servers | Add, check and remove MCP servers |
| Skills | Your skills: install, import, write, edit, remove |
| GitHub | Windows build: gh, Git for Windows, GitHub sign-in, GitHub's MCP server |
| Usage | Estimated cost from token use |
| Workspaces | Folders Freehand DG made for conversations without a project |
| Trash | Deleted conversations |
| About | Version and service health, and (Windows build) **What's new** |
| Freehand DG Manual | Windows build: opens this manual in its own window |

### Keys and slash commands

| Key (desktop app / browser) | Action |
|---|---|
| `Ctrl+N` | New session |
| `Ctrl+O` (desktop app) | Open folder |
| `Ctrl+K` | Go anywhere / search sessions |
| `Ctrl+B` | Show or hide the sidebar |
| `Ctrl+,` | Settings |
| `Ctrl+F`, `Ctrl+G` | Find in the conversation, next match |
| `Alt+1` … `Alt+3` (desktop app) | Files, Git, Terminal panels |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | Send / new line / queue a follow-up |
| `Esc` | Stop the model |

| Slash command | Action |
|---|---|
| `/new`, `/resume`, `/rename` | Start, resume or name a session |
| `/model`, `/effort` | Switch model or reasoning effort |
| `/diff`, `/undo` | See changes, put files back |
| `/mcp`, `/skills` | Open the MCP servers or Skills settings |
| `/login`, `/settings`, `/help` | Sign in, open settings, list commands |
| `/NAME` | Ask the model to use the skill named NAME |

The terminal interface has more keys and commands, such as `/init`, `/review` and `/export`. They are listed by `?` and `/help`.

---


## 2. Freehand DG for Windows (adadp/freehand-dg)

> Freehand DG is a Windows edition of Microsoft’s FreeHand project, independently maintained by ADADP AI LTD. ADADP is not affiliated with Microsoft. Microsoft does not sponsor or endorse this edition.

Microsoft FreeHand supports macOS and Linux. Its [v0.2.0 preview](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) also offers an official native Windows x64 desktop installer, CLI and browser interface. See its [Windows guide](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md). Building from source is optional.

Freehand DG 0.2.2-win.4 is an independent Windows edition based on upstream v0.2.2. Both native editions use Git for Windows without WSL. DG adds optional Delivery Guard, verifiable delivery evidence and human approval records, a twenty-language interface with right-to-left support for Hebrew and Arabic, additional themes, localized manuals and its own Windows desktop and updater enhancements. Report DG issues to [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues); report Microsoft FreeHand issues to the upstream project.

**Important for upgrades:** Freehand DG 0.2.2-win.4 uses `%USERPROFILE%\.freehand-dg`, separate from Microsoft FreeHand's `%USERPROFILE%\.freehand`. Upgrading from older DG releases starts a fresh data profile unless the new home already exists. Old conversations, drafts, skills, settings and sign-in data are not moved or deleted. Only your saved desktop language and theme are carried into an absent default DG home; existing new-home settings and explicit override profiles are not overwritten. An empty conversation list does not mean data was lost. Keep your legacy folder and backup. An explicit `FREEHAND_HOME` overrides the default; do not point the two editions at the same data folder. The shared `~/.agents/skills` catalog, Windows Credential Manager and external Git/GitHub credentials are not isolated by this folder; explicit nondefault profiles do not discover shared skills.

**Before upgrading from 0.1.6-win.4:** While using the original DG installation and its original data profile, export conversations you want to read later as HTML (including host receipt summaries). For sealed Delivery Guard evidence, use Evidence → Export separately to save its Markdown report. These are reference copies, not importable profiles or complete receipt journals. Review them before sharing. Exit both editions and keep a private backup of the legacy data folder and the DG desktop preferences. Do not copy `auth.json`, credentials or the whole legacy folder into the new profile, or point both editions at the same home. To roll back, exit DG and restore the verified older installer in its original location; keep both data folders and use the original legacy home only after confirming Microsoft FreeHand is not using it. If access to old data is needed after upgrading, preserve the original and verify the restoration on a separate copy first. See the [coexistence and recovery checks](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md) for the tested scenarios.

### Install

1. **Git for Windows is required.** Install it from the optional Setup choice or follow [Set up Git for Windows](#set-up-git-for-windows-required) below.
2. **Download** `Freehand-DG-Windows-<version>-x64-Setup.exe` (releases before 0.1.6-win.4 used `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`) and `SHA256SUMS.txt` from the [latest release](https://github.com/adadp/freehand-dg/releases/latest).
3. **Check the download:** run `Get-FileHash .\Freehand-*-Windows-*.exe` in PowerShell and compare the hash with the line for that file in `SHA256SUMS.txt`.
4. **Run the installer after verification.** Even a digitally signed installer can trigger SmartScreen. Verify the expected signing status, publisher and checksum on the GitHub release; stop if they do not match. Setup offers a per-user install and lets you choose the folder. In 0.2.2-win.4, a fresh per-user install defaults to `%LOCALAPPDATA%\Programs\freehand-dg`. Upgrades retain a valid, separate DG installation folder. Never select Microsoft's `freehand-desktop` directory. If Setup reports a mixed installation or an unresolved old registration, stop and obtain recovery guidance; do not remove either profile. Finish active work and exit Freehand DG; its background service can remain active until idle. Setup and uninstall refuse while DG's own executable or backend is running, rather than forcing it to stop.
5. **Start Freehand DG** from the Start menu after Git for Windows is ready, then sign in. (An upgraded installation may retain its existing managed shortcut if the new name is occupied.)

### Set up Git for Windows (required)

Freehand DG uses both **Git** and **Git Bash** for repositories, file-change tracking, and shell commands. Git for Windows is required for Freehand DG to work correctly. The optional unchecked Git install choice on the final Setup page appears on a new installation when Git is missing. If it appears, finish Freehand DG Setup, complete Git's own installer, then start Freehand DG from Start. It uses WinGet's `Git.Git` entry with the official `winget` source, interactive choices and no automatic upgrade. WinGet is a Microsoft-maintained catalog, not maintained by the Git for Windows project. If WinGet is missing, use the [official Git for Windows download](https://git-scm.com/download/win). Cancellation, offline mode and skipping do not undo Freehand DG's installation. Install Git before using Freehand DG. If Git is partly configured, follow the guidance below rather than reinstalling blindly.

When Git Setup shows many choices, use these recommendations. The options may differ slightly by installer version; see the [official GUI settings reference](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html).

| Setup page | Recommended choice | Why |
|---|---|---|
| Destination / components | Keep the normal Git for Windows location and default components, including Git Bash. Shortcuts, Git GUI, file associations and Git LFS are personal choices. | Standard detection works; WSL bash is not a substitute. |
| Default editor | Nano, or Visual Studio Code / your preferred editor if already installed. | Choose an editor you can use for commit messages; Vim is not required. |
| Initial branch name | Override with `main`. | Affects new repositories only; existing branches are unchanged. |
| PATH | **Git from the command line and also from 3rd-party software** (middle option, required for reliable Freehand DG use). | Freehand DG needs `git.exe` on PATH; avoid globally replacing Windows system commands with Unix tools. |
| SSH executable | Bundled OpenSSH. | Works without separate SSH setup. Existing managed SSH configuration may instead use external OpenSSH. |
| HTTPS transport | Native Windows Secure Channel library (Schannel); OpenSSL is also supported. | Uses Windows certificate trust, especially useful on managed PCs. Never disable TLS verification. |
| Line endings | Checkout as-is, commit Unix-style line endings (recommended for cross-platform code). | Avoid unintended conversions; always respect the repository's `.gitattributes` and project policy. |
| Git Bash terminal | MinTTY (default), or Windows console if you prefer. | This affects your interactive Git Bash window, not Freehand DG's internal terminal. |
| Default `git pull` behavior | Only ever fast-forward (recommended). | If branches diverge Git stops and asks you to decide; it does not silently merge or rebase. |
| Credential helper | Git Credential Manager. | Secure browser-based sign-in when needed. GitHub CLI is separate and optional; never paste secrets into chats. |
| Extra / experimental options | Enable file system caching; leave symbolic links disabled unless your project explicitly needs them and the host supports them. Leave experimental options at defaults. | Avoid additional Windows changes and permission requirements. |

Close and reopen your terminal after Git Setup. In a **new PowerShell** check:

```powershell
git --version
where.exe git
```

Then open **Git Bash** from Start and run:

```bash
bash --version
git --version
```

Both must return versions. If PowerShell cannot find Git, reopen the Git installer and choose the middle PATH option or ask your administrator. If Git Bash isn't available, install the normal Git for Windows distribution. Restart Freehand DG and check **Settings → GitHub → Tools**. Follow your organization's approved installation and security policies. Existing Git settings, repositories, credentials and Git installations are not changed or removed by Freehand DG Setup or its uninstaller.

### How updates reach you

The automatic check for new Microsoft releases (`watch-upstream`) is currently disabled. Once ADADP publishes a DG release on GitHub, the desktop app can check for it and download it according to your settings.

```mermaid
flowchart TD
    RL["ADADP publishes a Freehand DG release on GitHub"]
    RL --> A["App checks quietly 15 s after start<br/>and every hour (if the switch is on),<br/>or on Help → Check for Updates…"]
    A --> Q{"Newer<br/>release?"}
    Q -- "no" --> Z["Nothing shown<br/>(the update window says up to date)"]
    Q -- "yes" --> D{"Download in the<br/>background on?"}
    D -- "no" --> AV["Notice: Update available.<br/>Download"]
    AV --> V
    D -- "yes" --> V["Download quietly, check the SHA-512<br/>from latest.yml"]
    V --> RS["Notice: Update ready.<br/>Restart to update"]
    RS --> IN["Installed on restart or quit,<br/>once the background service can stop"]
    IN --> WN["First start of the new version:<br/>What's new opens once"]
```

The app only reads releases from adadp/freehand-dg, never Microsoft's release feeds. Since 0.1.5-win.3 it updates like other desktop apps: it checks and downloads quietly and shows a small notice above the sidebar's footer when an update is ready; **Restart to update** installs it, and it can also install when you quit Freehand DG. Settings → **General** → **Updates** has the two switches (**Automatically check for updates**, **Automatically download updates in the background**), both on by default. Help → **Check for Updates…** opens the update window, which shows the check, the new version and its notes, the download's progress and **Restart to update**.

With automatic downloads off, the notice says **Update available** and offers **Download**. In the update window, **Later** keeps a downloaded update for the next start or quit. After an update, the **What's new** window opens once, by itself: the same window as **Help → What's new**, with every release listed on the left and the newest one selected (see the table below).

### Closing Freehand DG and upgrading safely

- **Minimize** (`–`) leaves Freehand DG in the taskbar. **Close** (`X`) hides the window in the system tray by default.
  Click the tray icon to bring it back. If you turn off **Minimize to tray on close** in Settings → **General**,
  closing the last window exits the desktop app.
- **File → Quit Freehand completely** (Ctrl+Q) or the tray menu's full quit saves drafts and stops the idle local service. If work or integrated terminals are running, finish them first. Closing the window normally leaves the service running.
- By default, the service stops after **10 minutes of inactivity**. The countdown does not run while a conversation
  task or terminal is running, or while a Freehand DG page is still listening for updates, including in another browser tab.
  Closing the desktop window does not start a fixed ten-minute countdown.
- Before upgrading, finish active tasks, save your drafts and terminal work, stop running terminals when you are done,
  and close other Freehand DG pages. For an in-app update, choose **Restart to update**. A downloaded update can also
  install on exit. Freehand DG defers installation if the service is busy or cannot be stopped safely.
- For a standalone upgrade, use **File → Quit Freehand completely** or the tray's **Quit Freehand completely** before running the installer. If it says
  Freehand DG is still running, postpone the upgrade, check for open windows or pages and active work, and give the
  background service time to stop on its own. Don't force-close a process to get past the prompt.
- **Upgrading to the 0.2.0-based edition:** read the separate-home notice at the beginning of this section before upgrading. The old data profile is not automatically migrated.
- **Older installations.** The installer was renamed in 0.1.6-win.4. If you use 0.1.6-win.2 or earlier, back up the old profile first, then download, verify and run the latest DG installer manually.

### Native port specifics

- **Git Bash.** The model's commands, `!commands` and hooks run in Git for Windows' `bash.exe`. WSL's `bash.exe` is never used. Windows paths look like `/c/...` inside that shell.
- **ConPTY.** The integrated terminal uses upstream native Windows ConPTY, without pywinpty. It honors `FREEHAND_TERMINAL_SHELL`, then a supported `SHELL`, Git Bash, PowerShell, and finally cmd. This user-operated terminal is distinct from the agent's Git Bash tool.
- **ACP.** `freehand acp` runs on Windows like on Linux and macOS: JSON-RPC over stdin and stdout. Windows pipes can't be polled, so a background thread reads stdin, and writes block. Python on Windows has no Unix sockets, so the broker that lets the model's `freehand mcp` commands reach the session's MCP servers listens on a loopback port and every request carries a secret kept in the session's own folder. Those servers start hidden in a process group of their own and are stopped with `taskkill /T`.
- **Hidden consoles.** Background processes (git, bash, hooks, MCP servers) start without a console, so no window flashes. Since win.2, the launcher the desktop app starts has no console at all.

### Features added by the Windows build

| Feature | Click path | What it does |
|---|---|---|
| GitHub | Settings → **GitHub** | **Tools:** shows whether gh and Git for Windows are installed, with versions, and offers **Install with winget…** after showing the command and asking you to confirm.<br/>**Account:** **Sign in with GitHub** runs `gh auth login --web --git-protocol https`. The one-time code is shown with **Copy code**, and github.com/login/device opens. When signed in, you get **Set up Git credentials** (`gh auth setup-git`) and **Sign out…**.<br/>**MCP:** the **Add GitHub MCP server** switch adds `https://api.githubcopilot.com/mcp/`. Its header is `Bearer ${gh:token}`, so Freehand DG asks gh for the token each time and never stores it. |
| MCP installer | Settings → **MCP servers** → **Add from registry / repo** | Searches the official MCP Registry, or takes a GitHub repository URL. Supports npm (`npx`), PyPI (`uvx`), Docker images, and remote servers (streamable HTTP, SSE). Nothing runs before you confirm. |
| Skill installer | Settings → **Skills** → **Install…** | Reads a GitHub repository, a `tree/<branch>/<path>` folder, or a `.zip`. It lists the skills it finds, checks their front matter, and installs each one whole into the skills folder after you choose **Install**. |
| Import… | Settings → **Skills** → **Import…** | For a single `SKILL.md`. Since win.3, a `.zip` picked here opens the Install… preview. Other non-text files are refused with a message. The name comes from the front matter or is a slug of the file name. |
| Minimize to tray on close | Settings → **General** | **On by default.** Closing the window hides it to a tray icon. Click the icon to bring it back. The icon's menu has **Show Freehand DG**, **Check for Updates…** and **Quit Freehand completely**. The first time, a notification says Freehand DG is still running in the tray. The explicit full quit stops the idle service after saving drafts; active work or integrated terminals block it. |
| About | **Help → About Freehand DG** | A window of its own with the build's version, the upstream version and commit, the unofficial notice, the copyright, and links to the repository, the licence and the third-party notices. It follows the theme and the language, and closes with `Esc` or the title bar's close button. |
| Updates | Automatic; **Help → Check for Updates…**; Settings → **General** → **Updates** | Checks quietly 15 seconds after start and then every hour while the app is open (and when the computer wakes from sleep), downloads in the background, and shows **Update ready → Restart to update** in the sidebar; the update can also install when you quit. **Check for Updates…** opens the update window (checking, up to date, the new version and its notes, progress, restart, or what went wrong). Two switches, both on by default: automatic checks and automatic downloads. |
| Startup options | Settings → **General** → **Startup** | Two switches, both **off by default**: **Start Freehand DG maximized** and **Start Freehand DG in full screen**. They apply at the next start; the window still opens hidden in the theme's colour and appears already maximized or full screen once its page has drawn. They can't both apply: turning one on turns the other off (full screen wins if a settings file has both). `F11` leaves full screen. The window's last ordinary place is remembered, so un-maximizing or leaving full screen puts it back, and a place on a screen that is no longer connected is dropped. |
| What's new | Opens by itself on the first launch after an update; **Help → What's new**; Settings → **About** → **What's new** | A window like About and the update window (themed, right to left in Hebrew, no flash, closed with `Esc` or the title bar). It lists every release on the left, the newest first and selected, and for the release you pick it shows two sections: **the original FreeHand's changes** (shown with the first release based on each upstream version) and **this Windows build's changes** (added, changed, fixed). It looks and works the same whether it opened by itself after an update or from the menu. The footer checkbox **Show again on next launch** is off each time the window opens; closing the window in any way marks these notes as seen, and only if the box is ticked do they come up again at the next start. A new install shows nothing. |
| Freehand DG Manual | **Help → Freehand DG Manual** (`F1`), or Settings → **Freehand DG Manual** → **Open the manual** | Opens this manual in a window of its own. It works offline: the Markdown viewer and its Mermaid diagrams are bundled with the app, nothing is loaded from the internet. The Contents list on the left and the `#` links jump within the page, web links open in your default browser, and the colours follow the app's theme (the window opens in it, with no white flash). |
| Hebrew | Settings → **Appearance** → **Language** → **עברית** | Translates the interface text (sidebar, settings, panels, buttons, tooltips). Names such as Freehand DG, MCP, GitHub, Git, gh, `SKILL.md` and `AGENTS.md` stay in English. The desktop menus (File, Edit, View, Window, Help), the tray menu, the update and recovery dialogs and the **About Freehand DG** window follow the language too, and the menus change at once when you switch. Since 0.1.5-win.2 the whole page is laid out right to left, the sidebar on the right, and it changes at once when you switch. Code, paths, terminals and diagrams stay left to right, and each chat message follows its own text, so an English reply reads left to right. The manual opens in Hebrew (`FREEHAND-MANUAL.he.md`), right to left; it falls back to English if the file is missing. In the model list and in the model chip beside the send button, a model's brand icon keeps a space before its name, in Hebrew and English alike. |
| Themes | Settings → **Appearance** → **Theme** | Besides System, Light and Dark: **CAB Parchment**, a warm paper theme, and **Omarchy (Tokyo Night)**, a dark blue one, both with the colours of the ADADP CAB application. They colour the page, Settings, the dropdowns, the manual and its diagrams, and About. |

```mermaid
flowchart TD
    S["Settings → MCP servers →<br/>Add from registry / repo"] --> Q["Search the MCP Registry,<br/>or paste a GitHub repo URL"]
    Q --> C["Choose a server"]
    C --> W["Pick how to run it:<br/>npx, uvx, docker, or remote"]
    W --> F["Fill in settings; secrets go<br/>into password fields"]
    F --> P{"Runtime installed?<br/>Node.js, uv, Docker"}
    P -- "no" --> WI["Install with winget…<br/>(after confirmation)"]
    WI --> RV
    P -- "yes" --> RV["Review and add…: exact command,<br/>source, where secrets go"]
    RV -- "cancel" --> S
    RV -- "Add and test" --> ST["Secrets saved in Windows<br/>Credential Manager as Freehand/NAME"]
    ST --> CF["Server written to config.json;<br/>it only names the secrets"]
    CF --> TT["Test: list the server's tools"]
```

### Optional Anthropic cache refresh

Windows leaves paid cache refresh off by default. In an ordinary Anthropic session, refreshing a cached prompt during a long command can incur a provider charge even when no reply appears. The session total includes those charges and records them separately. Delivery Guard always disables these refreshes.

To opt in, add the field `"cache_keepalive_s": 240` to the existing JSON object in `config.json`. Choose an interval greater than zero and below 300 seconds. Set it to `0` or `null` to disable it. A saved session can retain an explicitly configured interval.

Example configuration with cache refresh off:

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**Start here.** Choose **Try Delivery Guard** for guided, clearly labeled simulations of changed code and a changed test expectation. No model calls, files or delivery decisions are created by these examples. For a real review, choose **Review my changes** and select an available text diff in Git. Inspect the requirement, submitted text and route before deliberately sending it. Stage the intended changes before reviewing a staged diff.

After a completed Review, choose **View evidence** and create a seal for that exact review receipt. Form errors preserve the selected review and entered fields. Review-bound approval, manual approval without review, and historical decisions have distinct labels; a successful check is not acceptance. If bound evidence changes, run a fresh review and seal its new receipt. Last checked time identifies an observation, not continuous monitoring. Check current state before deciding. Acknowledgment accepts a specific finding without resolving it or approving delivery. The optional Commit advisory reports last recorded evidence and unverified coverage without running a new scan in the confirmation or blocking Git.

[Watch the review demo](https://freehand.adadp.com/#demo) (35 seconds) · [Watch the billing example](https://freehand.adadp.com/#evidence) (42 seconds)

In the billing example, the review covers `return subtotal + tax`. Someone removes `+ tax` before you seal the evidence. Delivery Guard detects the change and disables **Record approval**. Review the updated diff and seal the new receipt before deciding. The model reply is scripted. The local evidence check runs in a test Git project.

**Route and receipt.** The indicator beside Send shows Regular chat, guarded Review, or a local Probe, Work or Verify.
The outgoing-text preview identifies the selected connection, time limit and attempt limit; the header is not part of
the Review body. The host rechecks when you send. A blocked or invalid command leaves the draft intact. A receipt
distinguishes permitted, reserved and dispatched attempts, local cleanup, observed usage, and acceptance HOLD.
Missing usage is Unknown. Git's Review selected diff opens an explicit review preview; add a requirement and check
the selected text and side before sending. If the diff changes, refresh and select again. Copy preserves an occupied
draft. The Changes since last checkpoint panel compares against the conversation checkpoint, not Git status;
manual edits are included. Use View Git changes to see repository changes. The display name Freehand DG does not
change the existing installed product or profile identity.

Select the **Delivery Guard** shield next to **Attach**. The panel lists **Probe**, **Review**, **Work**, and **Verify**. The shield opens on Probe, a local capability check. Selecting `/adadp-delivery-guard` from the slash menu opens the same panel without sending. Expand **Parameters and limits** for both Probe forms. **Insert example** fills an eligible empty composer without sending anything; edit the example, then explicitly choose **Send**. If the composer contains text (even spaces), an attachment, or is busy, use **Copy** instead. Opening or closing the panel does not activate Guard or change the draft.

Use Delivery Guard to check a plan, spot a missing requirement, or try and verify a small text change without touching your files. It's bundled and off by default. Only a command you send directly from the chat box starts it. Ordinary chat is unchanged; each command applies to one turn.

**Start with Probe.** Paste one of these on its own line. It checks local capabilities without calling a model. The second form works even if slash suggestions are not available.

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**Review text.** Start the command at the very first character, use spaces between options and put the request on the next line. The host sends your review text together with fixed instructions. It excludes earlier chat, project instructions and attachments. Use your normal Freehand DG model connection. It makes at most one model attempt, with no tools, child agents, fallback or automatic retry. Include any relevant requirements or checkpoint in the text.

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**Work and Verify inline.** In a new conversation, send Work first, then Verify as a separate message in the same conversation. Work replaces one literal match in the text you supply and saves a private candidate in the local conversation. Verify checks the exact saved candidate against your expected text. The Verify example already contains the digest for this sample; for your own text, copy the candidate digest from the Work receipt. Neither command calls a model or opens a project file. Don't paste secrets into these examples.

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| Option | What it means |
|---|---|
| `mode` | `review` for a text review, `work` for one literal replacement, `verify` to check the saved result. |
| `wall` | Time limit for this turn: a positive whole number followed by `s` (seconds) or `m` (minutes). |
| `calls`, `tools`, `agents` | Include all three. Use `1/0/0` for Review, `0/1/0` for Work or Verify. The one inline operation is a local text action, not permission to run tools. |
| `order`, `batch` | Required for Work and Verify only. Start each name with an ASCII letter or digit; use only letters, digits, underscores or hyphens (up to 64 characters). Reuse the order, batch and allocation when verifying that candidate. |
| `allocation` | Required for Work/Verify and fixed for the order. Three positive whole numbers: milliseconds of cumulative operation time, total host operations, and maximum Work batches. `30000:10:5` means 30 seconds, 10 operations and 5 batches. Work and a new Verify cost one operation each. Reusing an exact saved check costs none. |
| `require`, `tokens` | Optional `require` on Review lists comma-separated controls the host must enforce (for example `timer,calls,tools,agents`). Leave `tokens` out: hard token caps are unsupported. An unavailable required control returns HOLD. |

**Stalls and budgets.** These rules apply to one order in one conversation, not the whole project. After two different repairs fail the check, or two batches are still unchecked, new Work is held. You can still verify existing candidates if budget allows. The most-used budget dimension triggers one warning at **70%** and blocks new Work at **85%**. At the cumulative wall deadline (**100%**) the active action cannot succeed. A full operations allowance blocks new charged operations; a full batch allowance blocks new batches, not an otherwise eligible Verify. An exact saved check can still be reused. General project Work/Verify and project-wide budgets are not supported.

**Read the receipt.** `FINISHED` means the host completed the step; Verify can report a mismatch, and even an exact match isn't release approval. `HOLD` means a prerequisite is missing or the host refused the step. Check the first line, remove attachments, and use the same order, batch and digest for Verify. If a personal skill has the same name, neither copy runs; resolve the name conflict before retrying. `TIMEOUT` or `CANCELLED`: wait for local cleanup before sending again; the host cannot confirm when the provider stopped. `BUDGET_STOP`: check an already saved result where allowed rather than retrying a blocked batch. `INCOMPLETE` or `ERROR`: review the receipt; a saved, interrupted reservation is not reset on reopen. Don't retry unchanged work or start a new order just to reset a limit.

**Verifiable delivery evidence (optional, since 0.1.6-win.4).** These local commands record what was asked, what was reviewed and who decided. They never call a model or the network, and nothing is recorded unless you send the command. Each one writes a host receipt whose **Evidence** section shows the fingerprints; acceptance stays HOLD.

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` records SHA-256 fingerprints of the requirement, declared scope, exclusions, and project state (Git HEAD, changes and selected files). Add `"review":"<run>"` to bind a completed Review receipt. The host completes a bounded initial workspace observation before model dispatch, and records a separate end observation. The model deadline is not extended. Sealing requires consistent and complete start, end and seal observations; changes during review or before sealing cause divergence, and unavailable, inconsistent or unfinished observations cause incomplete evidence. Approval of unfinished, stale, divergent or incomplete bound evidence is refused. The submitted model input, observed workspace state and sealed scope are separate; a file in a seal is not proof the model reviewed that file. A standalone seal is `CAPTURED`, not a model review.
- `evidence=status` compares the latest seal (or `{"seal":"<run>"}`) with the project now and marks the evidence **stale** if the commit, the working tree changes or a reviewed file changed. Add `{"requirement":"..."}` to check that the requirement is still the sealed one.
- `evidence=approve` with `{"decision":"approved"}` or `{"decision":"rejected"}` records a local operator decision separately from the host outcome. The receipt binds the UTC time, local action origin, exact seal, bound review (if present), evidence fingerprint and current advisory records. Identity is not independently authenticated; older records retain their original attribution. Stale, divergent, incomplete or unfinished bound reviews and incomplete latest advisory checks cannot be approved. Never-run advisory checks are optional. The decision does not authorize GitHub merges.
- Use `evidence=acknowledge` with the exact `seal`, `check` receipt and `finding` ID from `evidence=status`, optionally adding `note`. Acknowledgment accepts that particular recorded finding, not its resolution or delivery approval. A new check or seal does not inherit it. Acknowledgment is optional; incomplete checks still block approval.
- `evidence=checkwash` runs the existing experimental local test-integrity checks, not the native CheckWash engine. `evidence=checkwashrun` explicitly invokes bundled CheckWash 0.13.2; supply `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` or select Run CheckWash in the evidence drawer. It requires a current clean Git seal, exact raw committed bytes, a nonempty ancestor range, and a supported normal Git for Windows object store. Both commit IDs must be full lowercase IDs. The local disposable copy excludes ignored and untracked content, uses a sanitized environment and fixed Git path, and never uploads findings. A shared 30-second deadline, 6,000 object/path limit, 32 MiB object/pack limits, 256 KiB output limit and 200-finding limit apply. Shallow/alternate/promisor stores, linked worktrees, reparse points, submodules, unverified filters or encoding, unreadable inputs and unsupported or empty ranges are refused or explicitly incomplete/not applicable. An admitted but incomplete result blocks approval until a complete rerun. A native pass can contain advisory findings; silence does not prove correctness or target examination.
- `evidence=offscript` imports an operator-supplied record tied to the exact seal. The legacy `commit` and `result` (`PASS` or `FAIL`) format is still supported. The richer `record` contains `base`, `head`, `exit_code`, optional `contract_sha256` and `adapter` (schema_version, gate, version, verdict and findings). Actual record and adapter digests are distinguished from claimed external hashes. The task-agnostic source adapter `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` emits OffScript protocol v1 (allow/0, flag/1, error/2); task contracts are unsupported. A gate result is not approval; imported provenance is operator-supplied, not independently verified. No blind corpus or scoring is included.
- The evidence drawer exposes the same local actions, including native CheckWash and acknowledgment. Opening the drawer, ordinary chat, replay or importing evidence never launches the engine. A running check can be cancelled without interrupting unrelated conversation work.
- `evidence=export` writes a **local PR-ready report** (Markdown) bound to the sealed commit into the conversation folder, under `delivery-guard-evidence/`. Add `{"preview": true}` to see the report without writing it. Saving requires `"expected_digest"`, the SHA-256 of the previewed report; if the evidence changed since the preview, saving is refused, nothing is written, and you preview the changed report again, so the saved file is exactly what you previewed. Add `{"pull_request":12}` to label it for a pull request; without it, the file is the local commit-pinned fallback. Tokens, secrets and local absolute paths are removed, but redaction is best-effort: preview the report and check it before sharing. Nothing is uploaded or written to GitHub.

**Delivery evidence drawer.** Open it with the **Evidence** button in the conversation header or with **View evidence** on a Delivery Guard receipt. It sits beside the conversation, which stays visible, in all twenty languages and in all four themes. It shows whether the evidence is current, stale or incomplete, the host outcome (Captured, or the bound review outcome) apart from your decision (Pending, Approved or Rejected), and the sealed inputs, with fingerprints and scope under **Fingerprints & scope details**. Under **Advisory checks** (marked **Not approval**) you can run the test-integrity check and attach an OffScript record. The buttons **Check current state**, **New seal...**, **Record approval...**, **Reject...** and **Export...** run the same local actions as the typed commands; **Export...** shows a preview of the local PR-ready report before you save or copy it. Approval and rejection happen only when you confirm them. **View evidence** on a receipt opens that receipt's own seal; on a review receipt it opens the latest seal bound to that review. Drawer requests and confirmations are tied to their conversation and to the selected seal or review, so switching conversations, seals or reviews never shows or changes another conversation's or selection's evidence. On a review receipt that has no seal yet, **View evidence** shows **No seal for this review** and preselects that review in the seal form, instead of showing a later unrelated seal. Before the first seal, the drawer lists the review receipts that a first seal can bind.

Evidence stays in the conversation where it was sealed. A fingerprint proves that content did not change; it is not an approval.

### Versions and release history

A release is named `<upstream version>-win.<n>` and tagged `v<version>`. For example, `0.1.3-win.3` is the third Windows build of FreeHand v0.1.3.

| Version | Date | Main changes |
|---|---|---|
| 0.1.3-win.1 | 9 Dec 2026 | First native Windows build of FreeHand v0.1.3, updating from this repository |
| 0.1.3-win.2 | 9 Dec 2026 | Tray on close, About Freehand DG, Settings → GitHub, MCP installer, skill installer. Fixes: cmd window at start, duplicate model groups, unreadable dropdowns, skill removal |
| 0.1.3-win.3 | 9 Dec 2026 | Import… sends a `.zip` to the skill installer and refuses binary files. CI drives the Skills page |
| 0.1.3-win.4 | 9 Dec 2026 | **Help → Freehand DG Manual** (`F1`) and Settings → **Freehand DG Manual**: this manual in an offline viewer with diagrams. Hebrew (עברית) in Settings → Appearance → Language |
| 0.1.4-win.1 | 9 Dec 2026 | Based on FreeHand v0.1.4: the token-in-cookie security fix, math and image preview, undo that keeps your edits. The Windows patch is ported to its bundled-CLI MCP workers; `freehand acp` is not available yet |
| 0.1.4-win.2 | 9 Dec 2026 | `freehand acp` (ACP sessions) works on Windows. Hebrew now covers the desktop menus, tray, dialogs and About window, 138 more interface strings, and a Hebrew manual (right to left in the viewer) |
| 0.1.4-win.3 | 9 Dec 2026 | ACP: Windows blocking-write timeout and process/path/locking test corrections; both upstream ACP suites are mandatory in Windows CI. |
| 0.1.5-win.1 | 10 Dec 2026 | Based on FreeHand v0.1.5: fallback compaction, escape-sequence safety and better mouse copy in the terminal, a private `~/.freehand`, MCP and undo fixes. The Windows patch is ported; the private-home check no longer breaks Windows; Hebrew for the new compaction note |
| 0.1.5-win.2 | 11 Dec 2026 | Interface release: the Guide opens dark with no white flash, Hebrew for every string, the page right to left in Hebrew, the CAB Parchment and Omarchy (Tokyo Night) themes, and a designed About window |
| 0.1.5-win.3 | 11 Dec 2026 | Quiet automatic updates (check, background download, Restart to update, install on quit) with two switches in Settings, and an update window instead of message boxes. The Hebrew model selector keeps a space after the icon; About is wider without a Close button |
| 0.1.5-win.4 | 11 Dec 2026 | **Settings → General → Startup** (start maximized, start in full screen) and the window's place kept better; the **What's new** window after an update and from **Help → What's new**, with the original FreeHand's changes and this build's for every release since yours; this manual brought up to date |
| 0.1.5-win.5 | 12 Dec 2026 | The app now checks for updates every hour while it is open (it was every four hours), and after sleep. Behind the scenes: how updates are built, checked and published (overlay-based source preparation, source identity checks, pinned build tools, draft-first publishing). No change to how the app works |
| 0.1.5-win.6 | 12 Dec 2026 | Security hardening: remote MCP servers cannot receive your credentials at another address or over plain HTTP, adding an MCP server installs exactly what you confirmed, stricter skill imports, Windows secrets only in Credential Manager, stricter update metadata checks, and clearer notes that installers are unsigned. No new features |
| 0.1.5-win.7 | 15 Dec 2026 | The repository moved to **adadp/freehand-windows** (links, About and the update address now point there; installed copies keep updating). The **What's new** window after an update is now the same full window as **Help → What's new**, with every release on the left. Every scrollbar in the app and its windows is now the thin, subtle one of the Settings navigation. No other changes |
| 0.1.5-win.8 | 15 Dec 2026 | Slim, arrow-free scrollbars throughout the app. In **What's new**, the details scrollbar sits at the window edge and the release list has more space beside its scrollbar. Windows contrast themes keep their native scrollbars. |
| 0.1.6-win.1 | 20 Dec 2026 | Based on FreeHand v0.1.6. Adds Delivery Guard 0.3.0, Windows context menus and opt-in Anthropic cache refresh. Fixes Windows folder actions and discovery of named or pinned conversations. |
| 0.1.6-win.2 | 22 Dec 2026 | Freehand DG branding, Ribbon icon, Delivery Guard preview and selected Git diff review, improved file selection and checkpoint Changes, named draft conversations, and optional Git for Windows setup. |
| 0.1.6-win.3 | 24 Dec 2026 | Freehand DG Ribbon artwork on the Setup welcome, finish and header pages and on the Setup and uninstaller programs. Delivery Guard Review accepts a saved, refreshable ChatGPT sign-in in its offline preview and renews an expired access token on an explicit Send. A review keeps the previewed connection and account; signing out or changing the connection before Send stops it instead of using another credential. Installation identity, folders, shortcuts and the Setup file name are unchanged. |
| 0.1.6-win.4 | 24 Dec 2026 | The welcome page shows the two-line tagline "Give your AI agents a free hand." / "Keep the final say.", with matching Hebrew lettering in Hebrew. The Setup file is named `Freehand-DG-Windows-<version>-x64-Setup.exe`; the updater still accepts the earlier name. Delivery Guard adds optional, local evidence commands: SHA-256 receipt fingerprints, separate host outcome and human approval, stale evidence marking, a local PR-ready report with preview, the local test-integrity checks (experimental) and optional operator-supplied OffScript records. A seal can bind to a Delivery Guard review receipt; otherwise it is a state capture (`CAPTURED`). Incomplete evidence fails closed. A collapsible Delivery evidence drawer shows the evidence beside the conversation. |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 27 Dec 2026 | Based on Microsoft FreeHand v0.2.0 Preview with native ConPTY. DG uses a separate `.freehand-dg` profile. Older conversations stay in place without automatic import. |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 28 Dec 2026 | The interface, manuals and What’s New are available in nine languages. New installations use a separate DG folder by default. Setup checks for running DG processes. |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 30 Dec 2026 | Undo safety, 13 languages, digitally signed installer and independent acceptance record. |
| 0.2.2-win.1 | 30 Dec 2026 | Microsoft v0.2.2 migration, 18-language support and bounded checkpoint storage; DG protections retained. |
| 0.2.2-win.2 | 2026-12-31 | Delivery Guard review binding and local decision attribution, finding acknowledgment, optional CheckWash and OffScript evidence, updater notes fix. |
| 0.2.2-win.3 | 2026-12-31 | Clearer Delivery Guard receipts separate the result, exact local decision provenance and current approval eligibility. Technical details remain available, and passive status reads remain audited without flooding the conversation. |
| 0.2.2-win.4 | 2027-01-01 | Adds Arabic and Hindi, bringing the desktop interface, manuals, release history, accessibility and welcome artwork to 20 languages. Redesigned Try Delivery Guard with clearly identifiable example cards, better spacing, keyboard focus and theme-aware styling. Native commands that cannot operate during a Delivery Guard modal are disabled and restored when it closes. |

### Where data and secrets live

| Location | Contents |
|---|---|
| `%USERPROFILE%\.freehand-dg\` (or `%FREEHAND_HOME%`) | Sessions, `config.json` (settings and MCP servers), `auth.json` (model sign-in and keys), `skills\`, `AGENTS.md`, snapshots |
| Windows Credential Manager, `Freehand/<NAME>` | Secrets saved by the MCP installer. `config.json` only holds `${secret:NAME}` |
| gh's own storage | The GitHub token. Freehand DG reads it with `gh auth token` when needed |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | Desktop preferences: window position, shortcuts, `minimizeToTray` |

### Known limits

- The model's shell is Git Bash, where paths look like `/c/...`.
- Persistent MCP servers restart on every call.
- ACP on Windows writes to its client with blocking writes, so a client that stops reading can stall it; on Linux and macOS it detects that and stops.
- In terminals that support clipboard images, Ctrl+V can attach an image when no text is being pasted. True-colour terminals use their supported colours.
- The MCP installer runs the server's code, so add only servers you trust. Only stdio packages and remotes are supported, and a command guessed from a repository may need editing.
- winget installs can ask for Windows permission, and Freehand DG may need a restart to see a newly installed tool.
- Check the GitHub release notes for the signing status of your version.
- The native recovery message boxes are translated but laid out left to right (updates have their own window). Dates are written the English way, and the model replies in whatever language it writes.

---


**Distribution trust:** Check the GitHub release notes for the installer’s signing status; do not assume it is signed. SHA-256 and SHA-512 checks verify integrity against trusted release metadata, not independent publisher identity. Windows credentials use Credential Manager; plaintext storage is for explicit tests only. Remote MCP connections carrying credentials require HTTPS except for local loopback.

## 3. Recommended workflows

### 3.1 Work on a GitHub repository

1. Sign in once: Settings → **GitHub** → **Sign in with GitHub**. Enter the code shown, then choose **Set up Git credentials**.
2. Clone the repository in a terminal, for example `git clone https://github.com/<owner>/<repo>`.
3. In the app, choose **File → Open Folder…** (`Ctrl+O`) and pick the clone. Answer the trust question.
4. Start a **New conversation** in that project and describe the task. Look at the result in **Changes**.
5. Use the **Git actions…** menu in the workspace overview to commit and push, or **Commit, push & PR** to open a pull request with `gh`.

```mermaid
flowchart LR
    A["Settings → GitHub:<br/>sign in, set up Git credentials"] --> B["git clone"]
    B --> C["File → Open Folder…"]
    C --> D["New conversation:<br/>describe the task"]
    D --> E["Review Changes"]
    E --> F["Git actions…:<br/>Commit, push & PR"]
```

### 3.2 Add an MCP server from the registry

1. Open Settings → **MCP servers** and scroll to **Add from registry / repo**.
2. Type a name or paste a GitHub repository URL, then choose **Search** and **Choose** a result.
3. Pick how to run it under **Run with**, and fill in the settings it lists.
4. Choose **Review and add…**. Check the exact command and source, then **Add and test**.
5. In a new conversation, ask the model to use the server. It lists the server's tools itself.

### 3.3 Install and use a skill

1. Open Settings → **Skills** → **Install…**.
2. Choose **Choose a .zip…** and pick the skill's `.zip`, or paste a GitHub URL and choose **Read**.
3. In the preview, tick the skills you want and choose **Install**. If you used **Import…** with a `.zip`, you get the same preview.
4. In a conversation, type `/android-kotlin` to ask the model to use the skill. Or just describe an Android task, and the model reads the skill when it matches.
5. To remove it later, use **Remove…** beside the skill. This deletes its whole folder after you confirm.

```mermaid
flowchart TD
    A["Settings → Skills"] --> B{"Source"}
    B -- "zip" --> C["Install… → Choose a .zip…"]
    B -- "GitHub URL" --> D["Install… → paste URL → Read"]
    C --> E["Preview: tick skills"]
    D --> E
    E --> F["Install"]
    F --> G["Conversation: /android-kotlin<br/>or describe the task"]
```

### 3.4 Review and fix loop

Freehand DG doesn't ask before running commands. You stay in control by reviewing the diff and undoing turns.

1. Ask for a change, for example "Add tests for the parser".
2. When the turn ends, open **Changes** (the chip in the header) to see what changed.
3. On a file, choose **Comment / feedback** and describe what should be different. It goes into your draft. Add more comments, then send.
4. If a turn went wrong, use **Undo these** or **Revert this file…**.
5. Repeat until the diff looks right, then commit.

### 3.5 Keep up to date

1. Do nothing: the app checks quietly 15 seconds after it starts and then every hour while it is open, and downloads a new release in the background (both switches are in Settings → **General** → **Updates**). To look now, use **Help → Check for Updates…**.
2. When the download is ready, a notice above the sidebar's footer says **Update ready**. Choose **Restart to update**, or quit Freehand DG after finishing your work: the update installs if the background service can stop safely. Save your drafts and work first. With automatic downloads off, the notice says **Update available** and offers **Download**.
3. After the update, **What's new** opens once, listing every release with the newest selected. Open it again from **Help → What's new**.
4. Check the version in **Help → About Freehand DG**.

---

## 4. Troubleshooting

| Problem | What to try |
|---|---|
| SmartScreen warns about the installer | Check the release's signing status and SHA-256. Stop if they do not match, or if your organization blocks the installer. |
| "Git for Windows' bash.exe was not installed" | Install Git for Windows, or set `FREEHAND_BASH` to the full path of its `bash.exe` |
| A new tool installed with winget isn't found | Restart Freehand DG so it picks up the new PATH |
| An MCP server was added but didn't answer | Check its settings in the review step, and that Node.js, uv or Docker is installed. Remove it under Settings → **MCP servers** and add it again |
| GitHub MCP server won't turn on | Sign in under Settings → **GitHub** first. If another server is named `github`, remove it |
| Freehand DG opens maximized or in full screen and you don't want it | Turn off Settings → **General** → **Startup**. `F11` leaves full screen, and un-maximizing brings the window back to the size it had |
| The What's new window comes up again, or you want it back | It comes up once after an update, or again if you ticked **Show again on next launch** before closing it. Open it any time from **Help → What's new** |
| The window disappeared when you closed it | It's in the tray (on by default). Click the tray icon, or turn off Settings → **General** → **Minimize to tray on close** |
| The model changed files you didn't want | Use **Undo these**, **Revert this file…**, or rewind to before one of your messages |

---

*Community Windows build maintained by ADADP AI. Not affiliated with Microsoft.*
