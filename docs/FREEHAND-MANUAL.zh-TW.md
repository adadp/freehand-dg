# Freehand DG 概覽與使用手冊

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

本手冊分為四個部分：Freehand DG 的簡介、Windows 版本新增的功能、建議的工作流程，以及簡短的疑難排解說明。內容涵蓋上游 FreeHand v0.2.2 與 Freehand DG 0.2.2-win.4。若要切換手冊語言，請前往 **設定 → 外觀 → 語言**，選取二十種語言之一（英文、希伯來語、簡體中文、繁體中文、法語、德語、義大利語、日語、俄語、西班牙語、韓語、巴西葡萄牙語、波蘭語、荷蘭語、印尼語、土耳其語、烏克蘭語、越南語、阿拉伯語和印地語），然後重新開啟 **說明 → Freehand DG 手冊**（F1）。


> Git 忽略規則或分支變更時，復原和還原檔案的回溯會保護原先存在的忽略檔案。預設的變更輸出不會揭露其內容。歷史檢查點證據不足時，會保留無法確定的檔案或拒絕還原；缺少回合結束記錄時會拒絕還原。還原前請備份檔案並檢查擬議變更。如果必要檢查點或已儲存的內容無法取得，則會在變更任何檔案或對話歷史之前拒絕還原檔案。檢查點可能相依於專案中的 Git 物件，而這些物件可能因存放庫清理而消失；檢查點不能取代備份。Windows 的檢查點等待時間上限為十秒。新的快照會略過常見的未完成下載檔案及超過 10 MiB 的單一檔案。每個回合的變更內容合計上限為 100 MiB；磁碟空間不足或超出回合預算，可能使該回合沒有可還原的檢查點。每個工作階段最多保留 100 個檢查點；若 30 天內未新增檢查點或記錄回合結束，檔案歷史即會失效。仍存在的訊息提交並不能證明已過期或捨棄的檢查點仍涵蓋檔案還原。復原歷史不能取代備份。已完成且在成功還原時正常使用的檢查點不再阻止後續正常復原。若無法完成還原歷史記錄，則會拒絕進一步還原檔案；檔案或對話歷史可能已變更。再次復原前請檢查工作區與歷史記錄；請勿重複還原。推送通常以所選遠端的目前分支名稱為目標，即使該分支追蹤不同名稱的分支。明確設定的上游或追蹤設定仍有效。推送及提取要求的確認會顯示精確的推送目的地，而提取則會顯示被追蹤的分支。

## 目錄

1. [什麼是 Freehand DG](#1-什麼是-freehand-dg)
2. [Freehand DG Windows 版](#2-freehand-dg-windows-版adadpfreehand-dg)
3. [建議的工作流程](#3-建議的工作流程)
4. [疑難排解](#4-疑難排解)

---

## 1. 什麼是 Freehand DG

視窗開啟和新建聊天時，徽標會播放動畫。如果你在 Windows 中開啟了“減少動畫”，則會顯示靜態徽標。你可以在“Windows 設定 → 輔助功能 → 視覺效果 → 動畫效果”中檢查此項。

Freehand DG 是由 ADADP 維護的 Windows 社群建置版，基於 Microsoft Research 的智慧體執行框架（agent harness）FreeHand。它向前沿模型提供簡短的環境說明（約 200 詞）、單一工具（`bash`），並由模型自主管理內容脈絡。你只需提出工作，由模型決定如何完成：讀取哪些檔案、執行哪些指令以及在記憶體中保留哪些資訊。

DG 桌面應用、Web 介面和內建 CLI 有三種使用方式。當使用相同的 DG 資料目錄啟動時，它們共享工作階段和設定。如果 PATH 中同時安裝了 Microsoft FreeHand，請使用 DG 內建的 `freehand.exe`：

- **桌面應用：** 一個主視窗，聊天區旁配有 **檔案（Files）**、**變更（Changes）**、**Git** 和 **預覽（Preview）** 面板，以及底部可拉出的終端機。
- **Web 介面：** 執行 `freehand web`，在瀏覽器中通過 `127.0.0.1` 開啟相同介面。
- **終端機介面：** 在專案資料夾中執行 `freehand`。`freehand -p "task"` 可非互動式地執行單個工作。

### 聊天的執行方式

```mermaid
flowchart TD
    U["你：在聊天中輸入工作"] --> C["Freehand DG 新增內容脈絡：資料夾、作業系統、<br/>AGENTS.md、技能清單、MCP 伺服器名稱"]
    C --> M["模型"]
    M -- "執行 bash 指令" --> B["Shell：檔案、git、測試、建置"]
    B -- "freehand mcp call" --> X["MCP 伺服器"]
    B -- "讀取 SKILL.md" --> S["技能（Skills）"]
    X --> B
    S --> B
    B -- "輸出" --> M
    M -- "回覆" --> R["結果：回覆內容、已編輯檔案、diff"]
    R --> U
```

- **資料夾與專案。** 側邊欄中的 **專案（Projects）** 顯示你工作過的資料夾，下方列出對應工作階段。**聊天（Chats）** 儲存無專案工作階段，它們在 Freehand DG 於 `~/.freehand-dg/workspaces/` 下建立的資料夾中執行。首次開啟資料夾時，Freehand DG 會詢問：“*你信任此資料夾中的檔案嗎？*”。回答“是”或“否”僅控制是否將該資料夾中的 `AGENTS.md` 與專案技能提供給模型。
- **模型與服務。** 你可以使用 ChatGPT 訂閱登入，或使用 API 金鑰。支援 OpenAI、Anthropic、GitHub Copilot（實驗性）、Amazon Bedrock、Azure、Google Vertex AI 以及 OpenAI 相容端點和網關。可通過 `/model` 或傳送按鈕旁的模型標簽切換模型，在 設定 → **模型** 中管理已儲存的連線。
- **工具。** 模型只有一個工具 `bash`，並在此基礎上完成其他所有操作。它通過 `freehand mcp tools` 和 `freehand mcp call` 呼叫 MCP 伺服器。
- **技能（Skills）。** 技能是包含 `SKILL.md` 的資料夾。模型會看到每個技能的名稱、說明和路徑，在工作匹配時讀取該檔案。輸入 `/NAME` 可要求模型使用對應技能。
- **AGENTS.md。** 你的個人 `~/.freehand-dg/AGENTS.md` 以及受信任資料夾中的 `AGENTS.md` 檔案會附加到首條訊息中。
- **無核准彈窗。** Freehand DG 沒有沙箱，在執行指令前不會彈窗請求核准。指令以你的帳戶權限執行。對於不受信任的程式碼，請從外部隔離 Freehand DG，例如使用容器或虛擬機。`config.json` 中的 `pre_bash` 鉤子可拒絕指令，復原（undo）可還原檔案。

### 主要功能

- 流式輸出回覆、按 **Esc** 中斷，以及在模型執行期間傳送新訊息。在 OpenAI 的 GPT-6 模型上，新訊息會進入下一輪或引導目前回覆。
- 復原（Undo）與退回（rewind）。每次傳送訊息前都會對檔案拍攝快照，通過 **復原這些變更（Undo these）** 或 `/undo` 即可還原。 還原操作需要可用的有效檢查點及已儲存的內容。
- 查看自上一則訊息以來的變更 diff，並支援在檔案上新增 **批注 / 意見回饋（Comment / feedback）**。批注會進入你的草稿，不會直接發給模型。
- 內建 Git：狀態、diff、暫存（stage）、提交、分支、fetch、pull、push 以及通過 `gh` 建立 pull request。
- Worktree、內建終端機，以及檔案和本機網站預覽。
- 工作階段管理：搜尋、重新命名、置頂、封存、匯出為網頁以及帶還原功能的回收站。
- v0.1.4 新增：優化回覆中的數學公式轉譯、預覽中翻閱圖片，以及在復原和退回時保留你的手動編輯。ACP 工作階段（`freehand acp`）允許編輯器及其他工具控制 Freehand DG 並為每個工作階段設定獨立 MCP 伺服器（Windows 版自 win.2 起支援）。Web 介面不再將登入權杖存入 Cookie：頁面會將其從地址欄移除並改用請求頭傳送（上游 #289）。

### 在傳送訊息前儲存聊天

點選新建聊天的標題、按 **F2** 或輸入 `/rename`，即可在傳送任何內容前為其命名。該聊天會儲存在本機而不傳送訊息。如果已選取排隊新建 Git worktree，請先取消該選取，再重新命名未傳送的聊天。

為聊天命名或置頂後，它會出現在側邊欄對應分組、**搜尋（Search）** 和 **隨處跳轉（Go anywhere）** 中。未觸碰的空白聊天不會保留在歷程記錄中。已封存的聊天仍可被搜尋到。**無專案（No project）** 聊天在將其內容複製或移動到專案後，仍會保留其原始工作資料夾；你可以通過 **檔案 → 資料夾操作 → 開啟工作資料夾（Open working folder）** 開啟它。

### 設定分區

| 分區 | 用途 |
|---|---|
| 一般 | 聊天行為、用於開啟檔案的編輯器、通知；Windows 版還包含關閉時最小化到系統匣、**啟動（Startup）**（最大化或全螢幕啟動）和 **更新（Updates）**（自動檢查與自動下載） |
| 外觀 | 主題（跟隨系統、淺色、深色；Windows 版還包含 CAB Parchment 和 Omarchy）、字體、介面密度、語言（二十種語言） |
| 鍵盤快速鍵 | 自訂常用操作的快速鍵 |
| 模型 | 預設模型、連線與帳戶登入 |
| 內容脈絡 | 可選的長聊天自動摘要（預設關閉） |
| MCP 伺服器 | 新增、測試和移除 MCP 伺服器 |
| 技能（Skills） | 你的技能：安裝、匯入、建立、編輯、刪除 |
| GitHub | Windows 版：gh、Git for Windows、GitHub 登入、GitHub MCP 伺服器 |
| 用量 | 根據 token 消耗估算的費用 |
| 工作區（Workspaces） | Freehand DG 為無專案聊天建立的資料夾 |
| 回收站 | 已刪除的聊天 |
| 關於 | 版本、服務狀態，以及（Windows 版）**更新內容（What's new）** |
| Freehand DG 手冊 | Windows 版：在獨立視窗中開啟本手冊 |

### 快速鍵與斜線指令

| 快速鍵（應用 / 瀏覽器） | 操作 |
|---|---|
| `Ctrl+N` | 新建工作階段 |
| `Ctrl+O`（應用） | 開啟資料夾 |
| `Ctrl+K` | 隨處跳轉 / 搜尋工作階段 |
| `Ctrl+B` | 顯示或隱藏側邊欄 |
| `Ctrl+,` | 設定 |
| `Ctrl+F`、`Ctrl+G` | 在聊天中尋找、下一個匹配項 |
| `Alt+1` … `Alt+3`（應用） | 檔案、Git、終端機面板 |
| `Enter` / `Shift+Enter` / `Ctrl+Enter` | 傳送 / 換行 / 將下一則訊息加入佇列 |
| `Esc` | 停止模型 |

| 斜線指令 | 操作 |
|---|---|
| `/new`、`/resume`、`/rename` | 新建、還原或重新命名工作階段 |
| `/model`、`/effort` | 切換模型或推理強度 |
| `/diff`、`/undo` | 查看變更、還原檔案 |
| `/mcp`、`/skills` | 開啟 MCP 伺服器或技能設定 |
| `/login`、`/settings`、`/help` | 登入、開啟設定、列出指令 |
| `/NAME` | 要求模型使用名為 NAME 的技能 |

終端機介面還提供更多快速鍵和指令，包括 `/init`、`/review` 和 `/export`；可通過 `?` 和 `/help` 查看完整清單。

---


## 2. Freehand DG Windows 版（adadp/freehand-dg）

> Freehand DG 是由 ADADP AI LTD 獨立維護的 Microsoft FreeHand Windows 發行版本。ADADP 與 Microsoft 無關。Microsoft 未贊助也未認可此發行版本。

Microsoft FreeHand 支援 macOS 和 Linux。[v0.2.0 預覽版](https://github.com/microsoft/FreeHand/releases/tag/v0.2.0) 同樣提供官方原生 Windows x64 安裝程式、CLI 和 Web 介面；請參閱 [Windows 指南](https://github.com/microsoft/FreeHand/blob/v0.2.0/docs/windows.md)。從原始碼建置是可選的。

Freehand DG 0.2.2-win.4 是以 Microsoft 上游 v0.2.2 為基礎的獨立 Windows 版本。這兩個原生版本均使用 Git for Windows，無需 WSL。DG 新增選用的 Delivery Guard、可驗證的交付證據與人工核准記錄、支援二十種語言的介面（希伯來語和阿拉伯語支援由右至左顯示）、額外的佈景主題、在地化手冊，以及專屬的 Windows 桌面和更新改進。請至 [adadp/freehand-dg](https://github.com/adadp/freehand-dg/issues) 回報 DG 相關問題，並至上游專案回報 Microsoft FreeHand 相關問題。

**升級重要提示：** Freehand DG 0.2.2-win.4 使用 `%USERPROFILE%\.freehand-dg`，與 Microsoft FreeHand 的 `%USERPROFILE%\.freehand` 相互獨立。如果新的主目錄尚不存在，從舊版 DG 升級將從一個全新的資料組態檔開始。舊聊天、草稿、技能、設定和登入狀態既不會自動遷移，也不會被刪除。僅當預設 DG 主目錄不存在時，才會將已儲存的桌面語言和主題帶入其中；不會覆蓋新主目錄中已有的設定或顯式覆蓋的組態檔。空聊天清單並不代表資料丟失。請保留舊資料夾及備份。顯式設定 `FREEHAND_HOME` 會覆蓋預設目錄；切勿讓兩個發行版本指向同一個資料資料夾。共享的 `~/.agents/skills` 目錄、Windows 認證資訊管理器以及外部 Git/GitHub 認證資訊不會通過該主目錄隔離；顯式指定的非預設組態檔不會自動發現共享技能。

**從 0.1.6-win.4 升級前：** 在仍執行原有 DG 安裝及其原資料組態檔時，請將需要的聊天匯出為 HTML（含宿主回條摘要）。對於已封存的 Delivery Guard 證據，請另行通過 Evidence → Export 儲存 Markdown 報告。這些匯出檔案僅供查閱參考，並非可匯入的組態檔或完整回條記錄；分享前請務必復查。結束兩個發行版本，並為舊資料資料夾和 DG 桌面設定做好私密備份。切勿將 `auth.json`、認證資訊或整個舊資料夾複製到新組態檔中，也不要將兩個發行版本指向同一個主目錄。如需復原，請結束 DG 並在原位置重新安裝經校驗的舊版安裝程式；保留兩個資料資料夾，且僅在確認 Microsoft FreeHand 未使用舊資料夾後才使用它。如果升級後仍需存取舊資料，請保留原始檔案，並先在單獨的副本上測試還原流程。已經過驗證的共存與還原步驟請參閱 [共存與還原檢查](https://github.com/adadp/freehand-dg/blob/main/docs/EDITION-ACCEPTANCE.md)。

### 安裝

1. **必須安裝 Git for Windows。** 可通過安裝程式中的可選步驟安裝，或按下方 [Git for Windows 設定](#git-for-windows-設定必需) 操作。
2. 從[最新版本](https://github.com/adadp/freehand-dg/releases/latest) **下載** `Freehand-DG-Windows-<version>-x64-Setup.exe`（0.1.6-win.4 之前的版本命名為 `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`）和 `SHA256SUMS.txt`。
3. **校驗下載檔案：** 在 PowerShell 中執行 `Get-FileHash .\Freehand-*-Windows-*.exe`，並與 `SHA256SUMS.txt` 中該檔案對應的雜湊值比對。
4. **完成驗證後再執行安裝程式。** 即使安裝程式具備數位簽章，也可能觸發 SmartScreen。請在 GitHub 發行頁面核對預期的簽章狀態、發行者和總和檢查碼；若不相符請立即停止。安裝程式支援個別使用者安裝，並讓你選取資料夾。0.2.2-win.4 全新的個別使用者安裝預設使用 `%LOCALAPPDATA%\Programs\freehand-dg`。升級時會保留有效且獨立的 DG 安裝資料夾。切勿選取 Microsoft 的 `freehand-desktop` 目錄。若安裝程式回報混合安裝或未解決的舊登錄問題，請停止並取得復原指引；請勿刪除任一設定檔。先完成使用中的工作並結束 Freehand DG；其背景服務可能會持續執行直到閒置。DG 的執行檔或後端仍在執行時，安裝程式及解除安裝程式會拒絕繼續，而非強制停止它。
5. 待 Git for Windows 就緒後，從開始選單 **啟動 Freehand DG** 並登入。（如果新名稱已被占用，升級可能會保留現有的托管捷徑。）

### Git for Windows 設定（必需）

Freehand DG 同時相依 **Git** 和 **Git Bash** 來處理程式碼存放庫、檔案變更追蹤與 Shell 指令。必須安裝 Git for Windows 才能使 Freehand DG 正常工作。在全新安裝且未偵測到 Git 時，安裝程式最後一頁會出現一個預設未勾選的可選核取方塊，用於安裝 Git。如看到該選項，請先完成 Freehand DG 安裝程式，再完成 Git 自身的安裝程式，然後從開始選單啟動 Freehand DG。該步驟會互動式呼叫官方 `winget` 源中的 WinGet 包 `Git.Git`，以便你逐項檢查設定，且不會自動升級。WinGet 是由 Microsoft 而非 Git for Windows 專案維護的軟體目錄。如果 WinGet 無法使用，請使用 [Git for Windows 官方下載](https://git-scm.com/download/win)。取消、離線或跳過不會復原 Freehand DG 的安裝。請在使用 Freehand DG 之前先安裝 Git。如果 Git 僅完成了部分設定，請參考下表調整，而非盲目重裝。

當 Git 安裝程式展示各項選項時，建議採用以下設定。具體文案可能因安裝程式版本略有差異，請參閱 [官方 GUI 設定說明](https://gitforwindows.org/mapping-between-git-installer-gui-settings-and-command-line-arguments.html)。

| 安裝向導頁面 | 建議選項 | 原因 |
|---|---|---|
| 目標位置 / 元件 | 保留 Git for Windows 的標準位置與預設元件（包含 Git Bash）。捷徑、Git GUI、檔案關聯和 Git LFS 按需選取。 | 保證標準自動偵測正常工作；WSL 的 bash 不能替代。 |
| 預設編輯器 | Nano，或 Visual Studio Code / 你已安裝的常用編輯器。 | 選取你習慣用於編寫提交資訊的編輯器；不必使用 Vim。 |
| 初始分支名稱 | 覆蓋為 `main`。 | 僅影響新建存放庫；現有分支不受影響。 |
| PATH | **Git from the command line and also from 3rd-party software**（中間選項，為 Freehand DG 穩定執行所必需）。 | Freehand DG 需要在 PATH 中找到 `git.exe`；避免用 Unix 工具全局覆蓋 Windows 系統指令。 |
| SSH 可執行檔案 | 內建 OpenSSH（Bundled OpenSSH）。 | 無需額外設定 SSH 即可使用。僅當你已有受管 SSH 設定時再選取外部 OpenSSH。 |
| HTTPS 傳輸後端 | 原生 Windows Secure Channel 庫（Schannel）；也支援 OpenSSL。 | 使用 Windows 受信任憑證儲存，特別適合企業裝置。切勿停用 TLS 校驗。 |
| 行尾符轉換 | Checkout as-is, commit Unix-style line endings（推薦用於跨平臺程式碼）。 | 避免意外轉換；始終遵守存放庫的 `.gitattributes` 與專案規范。 |
| Git Bash 終端機模擬器 | MinTTY（預設）或 Windows 控制臺，按個人喜好選取。 | 僅影響你手動開啟的 Git Bash 視窗，不影響 Freehand DG 的內建終端機。 |
| `git pull` 預設行為 | Only ever fast-forward（推薦）。 | 當分支分叉時 Git 會暫停並由你決定，而不會靜默執行 merge 或 rebase。 |
| 認證資訊助理 | Git Credential Manager。 | 需要時可通過瀏覽器安全登入。GitHub CLI 相互獨立且為可選；切勿在聊天中貼上金鑰。 |
| 額外 / 實驗性選項 | 啟用檔案系統快取；除非專案明確要求且宿主環境支援，否則保持符號連結關閉。實驗性選項保持預設。 | 避免不必要的 Windows 變更與額外權限要求。 |

完成 Git 安裝後，請關閉並重新開啟終端機。在**新的 PowerShell 視窗**中檢查：

```powershell
git --version
where.exe git
```

接著從開始選單開啟 **Git Bash** 並執行：

```bash
bash --version
git --version
```

兩項檢查都應輸出版本號。如果 PowerShell 找不到 Git，請重新執行 Git 安裝程式並選取中間的 PATH 選項，或聯系管理員。如果缺少 Git Bash，請安裝標準版 Git for Windows。重新啟動 Freehand DG 並檢查 **設定 → GitHub → 工具**。請遵守所在組織核准的安裝與安全策略。Freehand DG 的安裝程式和解除安裝程序絕不會修改或刪除你現有的 Git 設定、存放庫、認證資訊或 Git 安裝。

### 更新推送機制

目前自動檢查 Microsoft 新版本的機制（`watch-upstream`）已停用。每當 ADADP 在 GitHub 上發行新的 DG 版本時，桌面應用會根據你的設定進行檢查與下載。

```mermaid
flowchart TD
    RL["ADADP 在 GitHub 發行 Freehand DG 新版本"]
    RL --> A["應用在啟動 15 秒後靜默檢查，<br/>此後每小時檢查一次（若開關已啟用），<br/>或通過 說明 → 檢查更新… 手動觸發"]
    A --> Q{"是否有更新版本？"}
    Q -- "否" --> Z["不顯示提示<br/>（更新視窗顯示：已是最新版本）"]
    Q -- "是" --> D{"是否開啟背景下載？"}
    D -- "否" --> AV["提示：有可用更新。<br/>下載"]
    AV --> V
    D -- "是" --> V["靜默下載，並使用 latest.yml 中的<br/>SHA-512 進行校驗"]
    V --> RS["提示：更新已就緒。<br/>重新啟動以更新"]
    RS --> IN["在重新啟動時，或結束且背景服務<br/>可安全停止時完成安裝"]
    IN --> WN["新版本首次啟動：<br/>自動開啟一次“更新內容”"]
```

應用僅從 adadp/freehand-dg 讀取版本資訊，絕不請求 Microsoft 的發行源。自 0.1.5-win.3 起，更新體驗與其他桌面應用一致：靜默檢查與下載，準備就緒後在側邊欄底部上方顯示小提示；點選 **重新啟動以更新** 即可安裝，結束 Freehand DG 時也可自動安裝。設定 → **一般** → **更新** 中有兩個開關（**自動檢查更新**、**在背景自動下載更新**），預設均開啟。**說明 → 檢查更新…** 會開啟獨立的更新視窗，展示檢查狀態、新版本與說明、下載進度及 **重新啟動以更新** 按鈕。

關閉自動下載後，提示會顯示 **有可用更新** 及 **下載** 按鈕。在更新視窗中點選 **稍後** 會保留已下載的更新，直到下次重新啟動或結束。更新完成後，**更新內容（What's new）** 會自動開啟一次——與 **說明 → 更新內容** 視窗完全一致，左側列出所有版本並預設選取最新版本（見下表）。

### 安全關閉 Freehand DG 與更新

- **最小化**（`–`）會將 Freehand DG 留在工作列。**關閉**（`X`）預設將視窗隱藏到系統匣，點選系統匣圖示即可還原。若在 設定 → **一般** 中關閉 **關閉時最小化到系統匣**，關閉最後一個視窗會結束桌面應用。
- **檔案 → 完全結束 Freehand**（Ctrl+Q），或從系統匣選單選取完全結束，會先儲存草稿，再停止閒置的本機服務。若仍有工作或整合式終端機在執行，請先完成它們。通常關閉視窗會讓服務繼續執行。
- 背景服務預設在 **空閑 10 分鐘** 後停止。只要有聊天工作正在執行、終端機處於開啟狀態，或有 Freehand DG 頁面（包括其他瀏覽器標簽頁）正在監聽更新，服務就不視為空閑。關閉應用視窗本身並不會啟動固定的 10 分鐘倒計時。
- 更新前，請等待活躍工作結束，儲存草稿與終端機中的工作，並關閉不需要的終端機及其他 Freehand DG 頁面。應用內更新請使用 **重新啟動以更新**；已下載的更新也可能在結束時安裝。如果服務正忙或無法安全停止，Freehand DG 會推遲安裝。
- 單獨升級時，請在執行安裝程式前，先使用 **檔案 → 完全結束 Freehand**，或系統匣中的 **完全結束 Freehand**。如果安裝程式表示 Freehand DG 仍在執行，請延後升級，檢查是否有開啟的視窗或頁面及尚未完成的工作，並等待服務停止。請勿為了略過提示而強制終止程序。
- **升級至基於 0.2.0 的發行版本：** 升級前請務必閱讀本節開頭的獨立主目錄提示。舊資料組態檔不會自動遷移。
- **更早的安裝版本。** 安裝程式檔名在 0.1.6-win.4 中發生了變更。如果你目前執行 0.1.6-win.2 或更早版本，請先備份舊組態檔，然後手動下載、校驗並執行最新的 DG 安裝程式。

### 原生移植的技術差異

- **Git Bash。** 模型指令、`!commands` 和鉤子均在 Git for Windows 的 `bash.exe` 中執行，絕不使用 WSL 的 `bash.exe`。在該 Shell 內，Windows 路徑格式為 `/c/...`。
- **ConPTY。** 內建終端機採用上游原生的 Windows ConPTY，不再相依 pywinpty。它會依次檢查 `FREEHAND_TERMINAL_SHELL`、受支援的 `SHELL`、Git Bash、PowerShell，最後退回到 cmd。該使用者終端機與智慧體使用的 Git Bash 工具相互獨立。
- **ACP。** `freehand acp` 在 Windows 上的工作方式與 Linux 和 macOS 相同：通過 stdin 和 stdout 傳輸 JSON-RPC。由於 Windows 管道無法輪詢，應用通過背景執行緒讀取 stdin，且寫入為阻塞模式。Windows 版 Python 不支援 Unix 套接字，因此供模型 `freehand mcp` 指令與工作階段 MCP 伺服器通信的代理程式監聽在回環端口上，每次請求都附帶工作階段資料夾中的金鑰。這些伺服器在各自的程序組中隱藏啟動，並使用 `taskkill /T` 停止。
- **隱藏控制臺。** 背景程序（git、bash、鉤子、MCP 伺服器）均無控制臺視窗啟動，不會閃爍黑框。自 win.2 起，桌面啟動器也完全不帶控制臺視窗。

### Windows 版新增功能

| 功能 | 位置 | 說明 |
|---|---|---|
| GitHub | 設定 → **GitHub** | **工具：** 顯示 gh 和 Git for Windows 是否已安裝及其版本，並在展示指令且經你確認後提供 **使用 winget 安裝…**。<br/>**帳戶：** **使用 GitHub 登入** 會執行 `gh auth login --web --git-protocol https`，顯示單次驗證碼並提供 **複製程式碼**，同時開啟 github.com/login/device。登入後提供 **設定 Git 認證資訊**（`gh auth setup-git`）和 **結束登入…**。<br/>**MCP：** **新增 GitHub MCP 伺服器** 開關會新增 `https://api.githubcopilot.com/mcp/`。其請求頭為 `Bearer ${gh:token}`，Freehand DG 每次都會向 gh 請求權杖而絕不將其持久化儲存。 |
| MCP 安裝程式 | 設定 → **MCP 伺服器** → **從登錄目錄 / 存放庫新增** | 可搜尋官方 MCP Registry 或輸入 GitHub 存放庫 URL。支援 npm（`npx`）、PyPI（`uvx`）、Docker 鏡像與遠端伺服器（streamable HTTP、SSE）。在你確認之前不會執行任何操作。 |
| 技能安裝程式 | 設定 → **技能** → **安裝…** | 支援讀取 GitHub 存放庫、`tree/<branch>/<path>` 子目錄或 `.zip` 檔案。列出發現的技能、校驗 front matter，點選 **安裝** 後將每個技能完整安裝到你的技能資料夾中。 |
| 匯入… | 設定 → **技能** → **匯入…** | 用於匯入單個 `SKILL.md`。自 win.3 起，在此選取 `.zip` 會自動開啟“安裝…”預覽。其他非文字檔案會被拒絕並提示。名稱取自 front matter 或檔名產生的 slug。 |
| 關閉時最小化至系統匣 | 設定 → **一般** | **預設開啟。** 關閉視窗會將其隱藏至系統匣圖示；點選圖示可重新開啟。圖示選單包含 **顯示 Freehand DG**、**檢查更新…** 與 **完全結束 Freehand**。第一次隱藏時，通知會告知你 Freehand DG 仍在系統匣中執行。明確要求完全結束會先儲存草稿並停止閒置的服務；使用中的工作或整合式終端機會阻止此動作。 |
| 關於 | **說明 → 關於 Freehand DG** | 獨立視窗，展示建置版本、上游版本與提交、非官方建置聲明、版權資訊，以及存放庫、授權條款和第三方聲明連結。跟隨主題與語言，按 `Esc` 或標題欄關閉按鈕即可關閉。 |
| 更新 | 自動檢查；**說明 → 檢查更新…**；設定 → **一般** → **更新** | 啟動 15 秒後靜默檢查，執行期間每小時檢查一次（以及休眠喚醒後），背景下載並在側邊欄顯示 **更新已就緒 → 重新啟動以更新**；結束時也可安裝。**檢查更新…** 會開啟更新視窗（檢查中、已是最新、新版本與說明、進度、重新啟動或錯誤）。兩個開關預設均開啟：自動檢查與自動下載。 |
| 啟動 | 設定 → **一般** → **啟動** | 兩個開關，預設均**關閉**：**最大化啟動 Freehand DG** 與 **全螢幕啟動 Freehand DG**。下次啟動時生效；視窗以主題背景色隱藏建立，再以最大化或全螢幕顯示，無閃爍。兩項互斥：開啟一項會自動關閉另一項（若組態檔中同時開啟，以全螢幕為準）。按 `F11` 結束全螢幕。會記住上次一般視窗位置，若所在顯示器已中斷則自動重設。 |
| 更新內容（What's new） | 更新後首次啟動自動開啟；**說明 → 更新內容**；設定 → **關於** → **更新內容** | 與“關於”和更新視窗風格一致（跟隨主題、希伯來語 RTL、無閃爍，支援按 `Esc` 或標題欄關閉）。左側列出所有版本，最新在頂並預設選取；所選版本展示兩部分：**原版 FreeHand 變更**（每個上游版本的首個建置顯示）與 **本 Windows 版變更**（新增、變更、修復）。更新後自動彈出與從選單開啟的外觀和行為完全一致。**下次啟動時再次顯示** 每次開啟均預設不勾選；無論以何種方式關閉都會標記為已讀，僅勾選時才會在下次重現。全新安裝不會彈出。 |
| Freehand DG 手冊 | **說明 → Freehand DG 手冊**（`F1`）或 設定 → **Freehand DG 手冊** → **開啟手冊** | 在獨立視窗中開啟本手冊。完全離線執行：Markdown 查看器與 Mermaid 圖表均內建在應用中，無需聯網載入。左側目錄和 `#` 錨點連結支援頁內跳轉，外部網頁連結通過預設瀏覽器開啟，配色跟隨應用主題（無白屏閃爍）。 |
| 希伯來語 | 設定 → **外觀** → **語言** → **עברית** | 翻譯介面文字（側邊欄、設定、面板、按鈕與提示）。Freehand DG、MCP、GitHub、Git、gh、`SKILL.md` 和 `AGENTS.md` 等名稱保留英文。應用選單（File、Edit、View、Window、Help）、系統匣選單、更新與還原對話方塊以及 **關於 Freehand DG** 視窗同樣跟隨語言並即時重建。自 0.1.5-win.2 起整頁支援從右向左（RTL）排版，側邊欄位於右側且即時切換。程式碼、路徑、終端機與圖表保持從左向右，每條聊天訊息跟隨自身文字方向。手冊以希伯來語（`FREEHAND-MANUAL.he.md`）RTL 開啟，缺失時退回為英文。模型選取器及傳送按鈕旁的模型標簽中，品牌圖示在希伯來語和英文下均與名稱保持間距。 |
| 主題 | 設定 → **外觀** → **主題** | 除跟隨系統、淺色和深色外，還提供 **CAB Parchment**（暖紙色調主題）與 **Omarchy (Tokyo Night)**（深藍色主題），均採用 ADADP CAB 應用配色，涵蓋首頁面、設定、下拉式選單、手冊及其圖表以及“關於”視窗。 |

```mermaid
flowchart TD
    S["設定 → MCP 伺服器 →<br/>從登錄目錄 / 存放庫新增"] --> Q["搜尋 MCP Registry<br/>或貼上 GitHub 存放庫 URL"]
    Q --> C["選取伺服器"]
    C --> W["選取執行方式：<br/>npx、uvx、docker 或遠端"]
    W --> F["填寫設定；金鑰<br/>填入密碼輸入欄位"]
    F --> P{"執行環境是否已安裝？<br/>Node.js、uv、Docker"}
    P -- "否" --> WI["使用 winget 安裝…<br/>（確認後執行）"]
    WI --> RV
    P -- "是" --> RV["檢查並新增…：精確指令、<br/>來源及金鑰儲存位置"]
    RV -- "取消" --> S
    RV -- "新增並測試" --> ST["金鑰以 Freehand/NAME 形式<br/>儲存至 Windows 認證資訊管理器"]
    ST --> CF["伺服器寫入 config.json；<br/>檔案中僅記錄金鑰名稱"]
    CF --> TT["測試：獲取伺服器的工具清單"]
```

### 可選的 Anthropic 快取保活

在 Windows 上，付費快取重新整理預設關閉。在普通 Anthropic 工作階段中，在長時間指令執行期間重新整理提示詞快取可能會產生服務商費用，即便最終並未產生回覆。工作階段總計會包含這些費用並單獨列出。Delivery Guard 始終停用此類重新整理。

如需啟用，請在 `config.json` 現有的 JSON 對象中新增 `"cache_keepalive_s": 240`。請選取大於 0 且小於 300 秒的間隔；設為 `0` 或 `null` 表示停用。已儲存的工作階段可能會保留顯式設定的間隔。

停用快取重新整理的設定範例：

```json
{"cache_keepalive_s": 0}
```

### Delivery Guard 0.3.0

**從這裡開始。** 選擇**試用 Delivery Guard**，體驗清楚標註的引導模擬，了解程式碼變更及測試預期值變更。這些範例不會呼叫模型、建立檔案或記錄交付決定。進行實際審查時，選擇**審查我的變更**，並在 Git 中選擇可用的文字 diff。明確送出前，請檢查需求、將提交的文字及處理路徑。審查暫存 diff 前，請先暫存預計包含的變更。

審查完成後，選擇**檢視證據**，為該確切審查回執建立封存。表單錯誤會保留選定的審查及已輸入的欄位。與審查連結的核准、沒有連結審查的手動核准和歷史決定均有不同標籤；檢查通過不等於接受交付。如果連結的證據變更，請重新審查並封存新回執。最後檢查時間表示一次觀察，而非持續監控。決定前請檢查目前狀態。確認表示接受某項特定發現，不代表解決問題或核准交付。選用的 Commit 建議顯示最近記錄的證據及未經驗證的涵蓋範圍，不會在確認時重新掃描或阻止 Git。

[觀看審查演示](https://freehand.adadp.com/#demo)（35 秒）· [觀看計費範例](https://freehand.adadp.com/#evidence)（42 秒）

在計費範例中，審查涵蓋 `return subtotal + tax`。有人在你封存證據前刪掉了 `+ tax`。Delivery Guard 偵測到這一變化並停用 **記錄核准（Record approval）**。請重新審查更新後的 diff 並封存新的回條後再做決定。演示中的模型回覆為腳本預設；本機證據檢查執行在測試 Git 專案上。

**路由與回條。** 傳送（Send）旁的指示器會顯示 普通聊天（Regular chat）、受保護 Review（guarded Review）或本機 Probe、Work、Verify。傳送前預覽會列出所選連線、時間上限和嘗試上限；指令頭不屬於 Review 正文。宿主在傳送時會重新校驗全部條件。被攔截或格式錯誤的指令會保留你的草稿不動。回條區分允許、預留與已傳送的嘗試次數、本機清理狀態、觀測用量以及處於 HOLD 的驗收狀態；無可用用量時顯示為 Unknown。Git 操作“Review selected diff”會開啟顯式審查預覽；傳送前請補充需求並核對所選文字及左右側。如果 diff 已變更，請重新整理並重新選取。複製（Copy）會保留正在使用的草稿。“自上次檢查點以來的變更”（Changes since last checkpoint）對比的是聊天檢查點而非 Git 狀態，包含手動編輯；查看存放庫變更請使用“查看 Git 變更”（View Git changes）。顯示名稱 Freehand DG 不會改變現有的產品或組態檔識別。

點選 **附件（Attach）** 旁的 **Delivery Guard** 盾牌圖示。面板介紹 **Probe**、**Review**、**Work** 與 **Verify**。盾牌預設開啟 Probe——一項本機能力檢查。在斜線選單中選取 `/adadp-delivery-guard` 會開啟同一面板且不會傳送。展開 **參數與限制（Parameters and limits）** 可查看兩種 Probe 形式。**插入範例（Insert example）** 會填充符合條件的空輸入欄位且不傳送；請編輯範例後再顯式點選 **傳送（Send）**。如果輸入欄位內已有文字（包括空白字元）、附件或正忙，請使用 **複製（Copy）**。開啟或關閉面板絕不會激活 Guard，也不會改動你的草稿。

可使用 Delivery Guard 審查方案、發現遺漏需求，或在不修改檔案的前提下試執行並驗證小段文字編輯。它已內建且預設關閉，僅由你直接從聊天輸入欄位傳送的指令觸發。普通聊天不受影響；每條指令僅作用於單輪對話。

**從 Probe 開始。** 單獨貼上以下任一行。它會檢查本機能力，不發起任何模型呼叫。即使斜線提示無法使用，第二種形式也同樣有效。

~~~text
/adadp-delivery-guard DG/1 probe
~~~

~~~text
DG/1 invoke=adadp-delivery-guard probe
~~~

**審查文字（Review）。** 指令必須從第一個字元開始，參數之間以空白字元分隔，並在下一行填寫你的請求。宿主會將你的審查文字與固定指令一並傳送，不包含先前聊天、專案指令與附件。該操作使用你一般的 Freehand DG 模型連線，最多嘗試一次模型呼叫，停用工具、子智慧體、退回與自動重試。請將所需的要求或檢查點直接寫在文字中。

~~~text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs must remain exact and distinct. Does this diff meet that requirement?
-Maya=0042
+Maya=42
 Leo=42
~~~

**內嵌 Work 與 Verify。** 在新聊天中，先傳送 Work，再在同一聊天中以第二條訊息傳送 Verify。Work 會在你提供的文字中替換一處字面匹配，並將私密候選結果儲存在該聊天本機；Verify 則將已儲存的候選結果與預期文字進行比對。下方 Verify 範例已包含本樣例的摘要（digest）；處理你自己的文字時，請從 Work 回條中複製候選摘要。這兩個指令均不呼叫模型，也不開啟專案檔案。請勿在這些範例中貼上金鑰。

~~~text
/adadp-delivery-guard DG/1 mode=work order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"baseline":"state=draft","find":"draft","replace":"ready","expected":"state=ready"}
~~~

~~~text
/adadp-delivery-guard DG/1 mode=verify order=demo batch=a wall=5s calls=0 tools=1 agents=0 allocation=30000:10:5
{"candidate":"444cd35535a17281c7002994c0df5f1d131a95415fe9073ddc6a45be050f8828"}
~~~

| 參數 | 含義 |
|---|---|
| `mode` | `review` 用於審查文字，`work` 用於一次字面替換，`verify` 用於校驗已儲存結果。 |
| `wall` | 單輪墻鐘時間上限：正整數加單位 `s`（秒）或 `m`（分鐘）。 |
| `calls`、`tools`、`agents` | 三者必須同時提供。Review 使用 `1/0/0`，Work 或 Verify 使用 `0/1/0`。唯一的內建操作是本機文字處理，並非授予執行工具的權限。 |
| `order`、`batch` | 僅 Work 和 Verify 必填。名稱必須以 ASCII 字母或數字開頭，且僅包含字母、數字、下劃線或連字元（最長 64 個字元）。校驗候選結果時需使用相同的 order、batch 和 allocation。 |
| `allocation` | Work/Verify 必填，且在同一訂單（order）內固定不變。包含三個正整數：總操作時間（毫秒）、宿主總操作數和最大 Work 批次數。`30000:10:5` 表示 30 秒、10 次操作和 5 個批次。每次 Work 與新的 Verify 各消耗一次操作；重複使用已儲存的完全匹配校驗免費。 |
| `require`、`tokens` | Review 中可選的 `require` 以逗號列出宿主必須強制執行的約束（例如 `timer,calls,tools,agents`）。請勿填寫 `tokens`：不支援硬性 token 上限。若要求的約束無法使用，則返回 HOLD。 |

**停止與預算。** 這些規則僅適用於單個聊天中的單個訂單，而非整個專案。當兩處不同的修復均未通過校驗，或存在兩個未校驗批次時，新的 Work 會被暫掛（held）。只要預算允許，仍可校驗已有候選結果。消耗最快的預算維度在 **70%** 時發出警告，在 **85%** 時阻止新的 Work。達到總時間上限（**100%**）時，目前操作無法成功完成。操作數耗盡會阻止新的計費操作；批次數耗盡會阻止新批次，但不阻止允許的 Verify。已儲存的精確校驗始終可以重複使用。不支援跨聊天共享 Work/Verify 或專案級全局預算。

**閱讀回條。** `FINISHED` 表示宿主完成了該步驟；Verify 仍可能報告不匹配，而且即便完全匹配也不代表發行核准。`HOLD` 表示缺少前置條件或被宿主拒絕：請檢查首行指令、移除附件，並在 Verify 時使用相同的 order、batch 和摘要。若存在同名個人技能，兩個副本都不會執行；請先解決命名沖突再重試。`TIMEOUT` 或 `CANCELLED`：請等待本機清理完成後再傳送新訊息——宿主無法確認服務商何時停止。`BUDGET_STOP`：請在允許時校驗已儲存結果，而不要重試被阻止的批次。`INCOMPLETE` 或 `ERROR`：請檢查回條；已儲存的中斷預留不會因重新開啟而重設。請勿重複未改動的工作，也不要僅為重設限額而另開新訂單。

**可驗證交付證據（可選，自 0.1.6-win.4 起）。** 這些本機指令記錄了提出了什么要求、檢查了什么內容以及由誰作出決定。它們絕不呼叫模型或存取網路，且在你傳送指令前不會寫入任何內容。每條指令都會產生一份帶有 **Evidence** 區塊（顯示指紋）的宿主回條；驗收狀態保持 HOLD。

```text
/adadp-delivery-guard DG/1 evidence=seal
{"requirement":"Ticket IDs stay distinct.","scope":"src/","exclusions":"docs/","files":["src/billing.py"]}
```

- `evidence=seal` 會記錄需求、宣告範圍、排除項目及專案狀態（Git HEAD、變更與所選檔案）的 SHA-256 指紋。加入 `"review":"<run>"` 可繫結已完成的 Review 回條。主機會在向模型派送工作前完成有界的初始工作區觀測，並記錄獨立的結束觀測。模型的期限不會延長。封存要求起始、結束及封存時的觀測一致且完整；審查期間或封存前的變更會造成狀態不一致，無法取得、不一致或尚未完成的觀測則會使證據不完整。未完成、已過期、狀態不一致或不完整的已繫結證據，均不得核准。實際送交模型的輸入、觀測到的工作區狀態與封存範圍各自獨立；檔案包含在封存中，並不證明模型已審查該檔案。獨立封存為 `CAPTURED`，而非模型審查。
- `evidence=status` 將最新封存（或 `{"seal":"<run>"}`）與目前專案狀態對比，若提交、工作樹或被審查檔案發生變化，則將證據標記為 **過期（stale）**。可新增 `{"requirement":"..."}` 以檢查某項需求是否與已封存需求一致。
- `evidence=approve` 搭配 `{"decision":"approved"}` 或 `{"decision":"rejected"}`，會將本機操作人員的決定與主機結果分開記錄。回條繫結 UTC 時間、本機動作來源、確切的封存、已繫結的審查（若有）、證據指紋及目前的建議性檢查記錄。身分未經獨立驗證；舊記錄保留原有的歸屬資訊。已過期、狀態不一致、不完整或尚未完成的已繫結審查，以及最新且不完整的建議性檢查，均不得核准。從未執行的建議性檢查為選用項目。此決定不會授權 GitHub 合併。
- 使用 `evidence=acknowledge` 並附上來自 `evidence=status` 的確切 `seal`、`check` 回條及 `finding` ID，也可選擇加入 `note`。確認表示接受該項已記錄的發現，不代表問題已解決或核准交付。新的檢查或封存不會繼承該確認。確認為選用；不完整的檢查仍會阻止核准。
- `evidence=checkwash` 執行現有的實驗性本機測試完整性檢查，而非原生 CheckWash 引擎。`evidence=checkwashrun` 會明確呼叫內附的 CheckWash 0.13.2；請提供 `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}`，或在證據面板中選取執行 CheckWash。此功能要求目前有效且乾淨的 Git 封存、已提交內容的確切原始位元組、非空的祖先版本範圍，以及受支援的一般 Git for Windows 物件儲存。兩個提交 ID 均須為完整的小寫 ID。本機拋棄式副本不包含忽略及未追蹤的內容，採用經過清理的環境及固定的 Git 路徑，且絕不上傳發現事項。適用共用的 30 秒期限、6,000 個物件／路徑上限、32 MiB 物件／封裝上限、256 KiB 輸出上限及 200 項發現上限。淺層／替代／承諾物件儲存、連結工作樹、重新分析點、子模組、未經驗證的篩選器或編碼、無法讀取的輸入，以及不支援或空白的版本範圍，均會遭拒絕或明確標記為不完整／不適用。已受理但不完整的結果會阻止核准，直到重新執行並取得完整結果為止。原生檢查通過仍可能包含建議性發現；沒有發現並不證明符合要求或已檢查目標。
- `evidence=offscript` 匯入操作人員提供且繫結至確切封存的記錄。仍支援舊版 `commit` 和 `result`（`PASS` 或 `FAIL`）格式。較完整的 `record` 包含 `base`、`head`、`exit_code`、選用的 `contract_sha256` 及 `adapter`（schema_version、gate、version、verdict 和 findings）。實際記錄及介接器的摘要會與聲稱的外部雜湊值區分。與任務無關的來源介接器 `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` 輸出 OffScript 通訊協定 v1（allow/0、flag/1、error/2）；不支援任務契約。關卡結果不是核准；匯入的來源資訊由操作人員提供，並未經過獨立驗證。不包含盲測語料庫或評分。
- 證據面板提供相同的本機動作，包括原生 CheckWash 和發現確認。開啟面板、一般聊天、重播或匯入證據，皆不會啟動引擎。可以取消執行中的檢查，而不中斷無關的對話工作。
- `evidence=export` 將繫結至已封存提交的 **本機 PR 就緒報告**（Markdown）寫入聊天的 `delivery-guard-evidence/` 資料夾。新增 `{"preview": true}` 可在不寫入檔案的情況下預覽。儲存時必須提供 `"expected_digest"`（即預覽報告的 SHA-256）；若預覽後證據發生變化，儲存會被拒絕且不寫入檔案，需重新預覽，以確保儲存的檔案與你審查的內容完全一致。新增 `{"pull_request":12}` 可為指定 pull request 打標簽；省略則產生繫結至提交的本機檔案。系統會盡力移除權杖、金鑰和本機絕對路徑，但脫敏屬於盡力而為（best-effort）：分享前請務必檢查預覽內容。絕不會向 GitHub 上傳或寫入任何內容。

**交付證據（Delivery evidence）面板。** 點選聊天標題欄中的 **Evidence**，或點選 Delivery Guard 回條上的 **View evidence** 即可開啟。它顯示在可見聊天旁，支援全部二十種語言和四種主題。面板展示證據目前是最新、過期還是不完整，將宿主結果（Captured 或繫結審查的結果）與你的決定（待定、已核准或已拒絕）分開顯示，並在 **Fingerprints & scope details** 下展示已封存的輸入、指紋與范圍。**Advisory checks**（標有 **Not approval**）可用於執行測試完整性檢查和附加 OffScript 記錄。**Check current state**、**New seal...**、**Record approval...**、**Reject...** 和 **Export...** 執行與手動輸入指令相同的本機操作；**Export...** 會在儲存或複製前展示本機 PR 就緒報告的預覽。核准和拒絕僅在你確認後才會記錄。點選回條上的 **View evidence** 會開啟該回條對應的封存；點選審查回條上的該按鈕則會開啟繫結到該審查的最新封存。面板請求與確認均繫結至所屬聊天及所選封存或審查，切換聊天或選取絕不會展示或改動其他聊天/選取的證據。對於尚無封存的審查回條，**View evidence** 會顯示 **No seal for this review** 並在封存表單中預選該審查，而不會誤顯示更晚的無關封存。在首次封存之前，面板會列出可供繫結的審查回條。

證據保留在其封存所在的聊天中。指紋僅證明內容未被篡改，並不構成核准。

### 版本與發行歷史

版本命名格式為 `<upstream version>-win.<n>`，標簽為 `v<version>`。例如 `0.1.3-win.3` 表示基於 FreeHand v0.1.3 的第三個 Windows 建置版。

| 版本 | 日期 | 主要變更 |
|---|---|---|
| 0.1.3-win.1 | 2026年12月9日 | 首個原生 Windows 建置版（基於 FreeHand v0.1.3），更新來自本存放庫 |
| 0.1.3-win.2 | 2026年12月9日 | 關閉時最小化到系統匣、“關於 Freehand DG”、設定 → GitHub、MCP 安裝程式、技能安裝程式。修復：啟動閃爍 cmd 視窗、模型分組重複、下拉框不可讀、技能刪除問題 |
| 0.1.3-win.3 | 2026年12月9日 | 匯入… 將 `.zip` 轉入技能安裝程式並拒絕二進位檔案。CI 增加技能頁面測試 |
| 0.1.3-win.4 | 2026年12月9日 | **說明 → Freehand DG 手冊**（`F1`）及 設定 → **Freehand DG 手冊**：支援圖表的離線手冊查看器。設定 → 外觀 → 語言新增希伯來語（עברית） |
| 0.1.4-win.1 | 2026年12月9日 | 基於 FreeHand v0.1.4：權杖 Cookie 安全修復、數學公式與圖片預覽、復原時保留你的編輯。Windows 修補程式移植至內建 CLI 的 MCP worker；`freehand acp` 暫無法使用 |
| 0.1.4-win.2 | 2026年12月9日 | `freehand acp`（ACP 工作階段）支援 Windows。希伯來語覆蓋選單、系統匣、對話方塊與“關於”，另含 138 條介面文案及希伯來語手冊（查看器支援 RTL） |
| 0.1.4-win.3 | 2026年12月9日 | ACP：修復 Windows 阻塞寫入逾時及程序、路徑和鎖測試；Windows CI 必須執行兩套上游 ACP 測試。 |
| 0.1.5-win.1 | 2026年12月10日 | 基於 FreeHand v0.1.5：退回內容脈絡壓縮、終端機轉義序列防護與優化滑鼠複製、私密 `~/.freehand` 以及 MCP 與復原修復。移植 Windows 修補程式；主目錄權限檢查不再在 Windows 上報錯；新增壓縮提示的希伯來語翻譯 |
| 0.1.5-win.2 | 2026年12月11日 | 介面打磨版本：手冊深色開啟無白屏閃爍、全部介面文案支援希伯來語、希伯來語 RTL 版面配置、CAB Parchment 與 Omarchy (Tokyo Night) 主題，以及全新樣式的“關於”視窗 |
| 0.1.5-win.3 | 2026年12月11日 | 靜默自動更新（檢查、背景下載、“重新啟動以更新”、結束時安裝），設定中新增兩個開關，並以獨立更新視窗替代 Windows 系統彈窗。修復希伯來語模型選取器圖示間距；加寬“關於”視窗並移除“關閉”按鈕 |
| 0.1.5-win.4 | 2026年12月11日 | **設定 → 一般 → 啟動**（最大化、全螢幕）與更完善的視窗位置記憶；更新後及 **說明 → 更新內容** 開啟的 **更新內容** 視窗，分別展示原版 FreeHand 與本建置版變更；更新手冊 |
| 0.1.5-win.5 | 2026年12月12日 | 應用執行期間改為每小時檢查一次更新（原為每 4 小時）並在休眠喚醒後檢查。內部改進：overlay 原始碼準備、原始碼一致性校驗、鎖定建置工具、草稿發行流程。無應用行為變更 |
| 0.1.5-win.6 | 2026年12月12日 | 安全加固：遠端 MCP 伺服器不會向其他地址或明文 HTTP 傳送認證資訊、新增 MCP 伺服器嚴格按確認內容安裝、更嚴格的技能匯入、Windows 金鑰僅存認證資訊管理器、嚴格校驗更新元資料以及未簽章安裝程式明確提示。無新功能 |
| 0.1.5-win.7 | 2026年12月15日 | 存放庫遷移至 **adadp/freehand-windows**（連結、“關於”與更新地址同步更新；已安裝副本繼續正常更新）。更新後彈出的 **更新內容** 現與 **說明 → 更新內容** 完全一致，左側列出所有版本。全局統一細滾動條 |
| 0.1.5-win.8 | 2026年12月15日 | 全應用採用無箭頭細滾動條。**更新內容** 詳情面板滾動條緊貼視窗邊緣，版本清單增加內邊距。Windows 高對比度主題保留系統滾動條。 |
| 0.1.6-win.1 | 2026年12月20日 | 基於 FreeHand v0.1.6。新增 Delivery Guard 0.3.0、Windows 右鍵內容脈絡選單及可選 Anthropic 快取重新整理。修復 Windows 資料夾操作及已命名/置頂聊天的發現問題。 |
| 0.1.6-win.2 | 2026年12月22日 | Freehand DG 品牌識別、Ribbon 圖示、Delivery Guard 預覽與選定 Git diff 審查、改進的檔案選取與檢查點 Changes、已命名聊天草稿以及可選的 Git for Windows 安裝。 |
| 0.1.6-win.3 | 2026年12月24日 | 安裝程式歡迎頁、完成頁、頁眉以及 Setup 與解除安裝程序採用 Freehand DG Ribbon 視覺資源。Delivery Guard Review 在離線預覽中接受已儲存的可重新整理 ChatGPT 登入，並在顯式點選 Send 時重新整理過期權杖。審查保留預覽時的連線與帳戶；傳送前結束或切換連線會停止傳送而非改用其他認證資訊。安裝 ID、目錄、捷徑與 Setup 檔名保持不變。 |
| 0.1.6-win.4 | 2026年12月24日 | 歡迎頁展示雙行標語“Give your AI agents a free hand.” / “Keep the final say.”（希伯來語使用對應譯文）。Setup 檔名改為 `Freehand-DG-Windows-<version>-x64-Setup.exe`；更新器仍相容舊檔名。Delivery Guard 新增可選本機證據指令：SHA-256 回條指紋、宿主結果與人工決定分離、過期證據標記、帶預覽的本機 PR 就緒報告、本機測試完整性檢查（實驗性）及操作員提供的可選 OffScript 記錄。封存可繫結至 Delivery Guard 審查回條，否則為狀態快照（`CAPTURED`）。不完整證據預設拒絕通過（fail closed）。可折疊的 Delivery evidence 面板在聊天旁展示證據。 |
| [0.2.0-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.1) | 2026年12月27日 | 基於支援原生 ConPTY 的 Microsoft FreeHand v0.2.0 Preview。DG 使用獨立組態檔 `.freehand-dg`。舊聊天保留在原處且不自動匯入。 |
| [0.2.0-win.2](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2) | 2026年12月28日 | 介面、手冊和更新說明均支援九種語言。全新安裝時預設使用獨立的 DG 資料夾。安裝程式會檢查是否仍有 DG 程序在執行。 |
| [0.2.1-win.1](https://github.com/adadp/freehand-dg/releases/tag/v0.2.1-win.1) | 2026 年 12 月 30 日 | 復原安全性、13 種語言、具數位簽章的安裝程式及獨立驗收記錄。 |
| 0.2.2-win.1 | 2026 年 12 月 30 日 | 遷移至 Microsoft v0.2.2、支援 18 種語言及有上限的檢查點儲存；保留 DG 保護措施。 |
| 0.2.2-win.2 | 2026-12-31 | Delivery Guard 審查繫結與本機決定歸屬、發現確認、選用 CheckWash 及 OffScript 證據，以及更新說明修正。 |
| 0.2.2-win.3 | 2026-12-31 | 更清楚的 Delivery Guard 回執分別顯示結果、確切的本機決定來源及目前核准資格。技術詳細資料仍可使用，被動狀態讀取仍記錄於稽核紀錄中，但不會讓對話擁擠。 |
| 0.2.2-win.4 | 2027-01-01 | 新增阿拉伯語和印地語，桌面介面、手冊、版本歷史、無障礙功能及歡迎插圖現支援 20 種語言。 重新設計「試用 Delivery Guard」，提供清楚可辨的範例卡片、更好的間距、鍵盤焦點和適配主題的樣式。強制回應視窗開啟時無法使用的原生命令會停用，關閉後恢復。 |

### 資料與金鑰的儲存位置

| 位置 | 內容 |
|---|---|
| `%USERPROFILE%\.freehand-dg\`（或 `%FREEHAND_HOME%`） | 工作階段、`config.json`（設定與 MCP 伺服器）、`auth.json`（模型登入與金鑰）、`skills\`、`AGENTS.md`、快照 |
| Windows 認證資訊管理器，`Freehand/<NAME>` | 由 MCP 安裝程式儲存的金鑰。`config.json` 中僅儲存 `${secret:NAME}` |
| gh 自有認證資訊儲存 | GitHub 權杖。Freehand DG 在需要時通過 `gh auth token` 獲取 |
| `%APPDATA%\Freehand (Unofficial Windows)\state.json` | 桌面偏好設定：視窗位置、快速鍵、`minimizeToTray` |

### 已知限制

- 模型的 Shell 為 Git Bash，因此路徑格式為 `/c/...`。
- 持久化 MCP 伺服器在每次呼叫時都會重新啟動。
- Windows 上的 ACP 採用阻塞寫入用戶端的方式，若用戶端停止讀取可能會阻塞；Linux 與 macOS 上可偵測並結束。
- 在支援剪貼簿圖片的終端機中，未貼上文字時可使用 Ctrl+V 附加圖片。支援全彩的終端機會使用其支援的色彩。
- MCP 安裝程式會執行伺服器程式碼，因此請僅新增受信任的伺服器。僅支援 stdio 包與遠端伺服器，從存放庫推斷的啟動指令可能需要手動調整。
- 使用 winget 安裝可能會請求 Windows 權限，新安裝的工具可能需要重新啟動 Freehand DG 後才能被偵測到。
- 請在 GitHub 發行說明中核對你所用建置版本的數位簽章狀態。
- 系統還原對話方塊雖已翻譯，但仍以從左向右方向顯示（更新功能使用自有視窗）。日期採用英文格式，模型回覆語言取決於模型輸出本身。

---


**分發信任：** 請在 GitHub 發行說明中核對安裝程式的簽章狀態，切勿預設其已簽章。SHA-256 與 SHA-512 校驗僅驗證檔案與受信任發行元資料的一致性，不代表獨立的發行者身分驗證。Windows 認證資訊使用認證資訊管理器儲存；明文儲存僅用於顯式測試。攜帶認證資訊的遠端 MCP 連線必須使用 HTTPS（本機回環地址除外）。

## 3. 建議的工作流程

### 3.1 在 GitHub 存放庫中工作

1. 登入一次：設定 → **GitHub** → **使用 GitHub 登入**。輸入顯示的驗證碼並選取 **設定 Git 認證資訊**。
2. 在終端機中複製存放庫，例如 `git clone https://github.com/<owner>/<repo>`。
3. 在應用中選取 **檔案 → 開啟資料夾…**（`Ctrl+O`）並選取複製後的目錄。回答信任提示。
4. 在該專案中發起 **新建聊天** 並說明工作。在 **Changes** 中審查結果。
5. 使用工作區概覽中的 **Git 操作…** 提交並推送，或使用 **Commit, push & PR** 通過 `gh` 建立 pull request。

```mermaid
flowchart LR
    A["設定 → GitHub：<br/>登入、設定 Git 認證資訊"] --> B["git clone"]
    B --> C["檔案 → 開啟資料夾…"]
    C --> D["新建聊天：<br/>說明工作"]
    D --> E["審查 Changes"]
    E --> F["Git 操作…：<br/>Commit, push & PR"]
```

### 3.2 從登錄目錄新增 MCP 伺服器

1. 開啟 設定 → **MCP 伺服器** 並滾動到 **從登錄目錄 / 存放庫新增**。
2. 輸入名稱或貼上 GitHub 存放庫 URL，點選 **搜尋**，在匹配結果上點選 **選取**。
3. 在 **執行方式（Run with）** 中選取啟動方式，並填寫列出的設定項目。
4. 點選 **檢查並新增…**。核對精確指令與來源，然後點選 **新增並測試**。
5. 在新聊天中要求模型使用該伺服器，模型會自行列出其工具。

### 3.3 安裝並使用技能

1. 開啟 設定 → **技能** → **安裝…**。
2. 點選 **選取 .zip…** 選取技能 `.zip` 檔案，或貼上 GitHub URL 並點選 **讀取（Read）**。
3. 在預覽中勾選所需技能並點選 **安裝**。通過 **匯入…** 選取 `.zip` 時也會開啟相同預覽。
4. 在聊天中輸入 `/android-kotlin` 要求模型使用該技能，或者直接說明 Android 工作，模型會自行讀取合適的技能。
5. 日後如需移除，點選其旁的 **刪除…**，確認後將刪除整個技能資料夾。

```mermaid
flowchart TD
    A["設定 → 技能"] --> B{"來源"}
    B -- "zip" --> C["安裝… → 選取 .zip…"]
    B -- "GitHub URL" --> D["安裝… → 貼上 URL → 讀取"]
    C --> E["預覽：勾選技能"]
    D --> E
    E --> F["安裝"]
    F --> G["聊天：/android-kotlin<br/>或直接說明工作"]
```

### 3.4 審查與修正循環

Freehand DG 在執行指令前不會請求核准。你可以通過查看 diff 和復原出錯的輪次來保持掌控。

1. 提出修改需求，例如“為解析器新增測試”。
2. 本輪結束後，開啟 **Changes**（標題欄中的標簽）查看改動內容。
3. 在某個檔案上選取 **批注 / 意見回饋** 並說明需要調整之處。批注會進入草稿，可繼續補充後再傳送。
4. 如果本輪效果不理想，點選 **復原這些變更（Undo these）** 或 **還原此檔案…（Revert this file…）**。
5. 重複上述步驟直至 diff 符合預期，然後提交變更。

### 3.5 保持版本最新

1. 無需任何手動操作：應用在啟動 15 秒後及執行期間每小時靜默檢查更新，並在背景下載新版本（兩個開關位於 設定 → **一般** → **更新**）。如需立即檢查，請使用 **說明 → 檢查更新…**。
2. 下載完成後，側邊欄底部上方會顯示 **更新已就緒**。點選 **重新啟動以更新**，或在工作完成後結束 Freehand DG：只要背景服務可安全停止，更新就會自動安裝。請先儲存草稿與工作。若已關閉自動下載，提示會顯示 **有可用更新** 與 **下載**。
3. 更新完成後，**更新內容（What's new）** 會自動開啟一次，列出所有版本並選取最新版本。你可隨時通過 **說明 → 更新內容** 再次開啟。
4. 可在 **說明 → 關於 Freehand DG** 中查看目前版本。

---

## 4. 疑難排解

| 問題 | 可嘗試的解決方法 |
|---|---|
| SmartScreen 對安裝程式發出警告 | 核對發行頁的簽章狀態與 SHA-256。若不匹配或所在組織阻止該安裝程式，請停止安裝。 |
| “Git for Windows' bash.exe was not installed” | 安裝 Git for Windows，或將 `FREEHAND_BASH` 設為 `bash.exe` 的完整路徑 |
| 使用 winget 新安裝的工具無法找到 | 重新啟動 Freehand DG 以載入更新後的 PATH |
| 已新增的 MCP 伺服器無回應 | 在測試步驟檢查其設定，並確認已安裝 Node.js、uv 或 Docker。在 設定 → **MCP 伺服器** 中移除後重新新增 |
| GitHub MCP 伺服器無法啟用 | 請先在 設定 → **GitHub** 中登入。如果已有其他伺服器命名為 `github`，請先將其移除 |
| Freehand DG 以最大化或全螢幕開啟，但你不希望如此 | 在 設定 → **一般** → **啟動** 中關閉相應選項。按 `F11` 結束全螢幕，取消最大化可還原之前的一般視窗大小 |
| “更新內容”再次彈出，或想重新查看 | 它在更新後僅自動開啟一次，或在關閉前勾選 **下次啟動時再次顯示** 後再次出現。可隨時通過 **說明 → 更新內容** 開啟 |
| 關閉視窗後介面消失 | 視窗已最小化到系統匣（預設開啟）。點選系統匣圖示，或關閉 設定 → **一般** → **關閉時最小化到系統匣** |
| 模型修改了錯誤的檔案 | 使用 **復原這些變更（Undo these）**、**還原此檔案…（Revert this file…）**，或退回到你的某條訊息之前 |

---

*由 ADADP AI 維護的 Windows 社群建置版。與 Microsoft 無關。*
