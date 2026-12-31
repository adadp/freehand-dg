<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/freehand-dg-readme-dark.svg">
    <img src="docs/assets/freehand-dg-readme-light.svg" alt="Freehand DG. Give your AI agents a free hand. Keep the final say." width="640">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/adadp/freehand-dg/releases/latest"><img alt="Latest release" src="https://img.shields.io/github/v/release/adadp/freehand-dg?style=flat-square&label=Release&labelColor=0B0B0C&color=2EA043"></a>
  <a href="#install"><img alt="Platform: Windows x64" src="https://img.shields.io/badge/Platform-Windows_x64-D43DD0?style=flat-square&logo=windows&logoColor=white&labelColor=0B0B0C"></a>
  <a href="docs/DELIVERY-GUARD.md"><img alt="Delivery Guard" src="https://img.shields.io/badge/Delivery_Guard-ADADP-7C3AED?style=flat-square&labelColor=0B0B0C"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/License-MIT-3A78FF?style=flat-square&labelColor=0B0B0C"></a>
</p>

<p align="center">
  <a href="docs/FREEHAND-MANUAL.md">English</a> |
  <a href="docs/FREEHAND-MANUAL.he.md">עברית&nbsp;·&nbsp;Hebrew</a> |
  <a href="docs/FREEHAND-MANUAL.zh.md">简体中文&nbsp;·&nbsp;Simplified Chinese</a> |
  <a href="docs/FREEHAND-MANUAL.zh-TW.md">繁體中文&nbsp;·&nbsp;Traditional Chinese</a> |
  <a href="docs/FREEHAND-MANUAL.fr.md">Français&nbsp;·&nbsp;French</a> |
  <a href="docs/FREEHAND-MANUAL.de.md">Deutsch&nbsp;·&nbsp;German</a> |
  <a href="docs/FREEHAND-MANUAL.it.md">Italiano&nbsp;·&nbsp;Italian</a> |
  <a href="docs/FREEHAND-MANUAL.ja.md">日本語&nbsp;·&nbsp;Japanese</a> |
  <a href="docs/FREEHAND-MANUAL.ru.md">Русский&nbsp;·&nbsp;Russian</a> |
  <a href="docs/FREEHAND-MANUAL.es.md">Español&nbsp;·&nbsp;Spanish</a> |
  <a href="docs/FREEHAND-MANUAL.ko.md">한국어&nbsp;·&nbsp;Korean</a> |
  <a href="docs/FREEHAND-MANUAL.pt.md">Português&nbsp;·&nbsp;Portuguese</a> |
  <a href="docs/FREEHAND-MANUAL.pl.md">Polski&nbsp;·&nbsp;Polish</a> |
  <a href="docs/FREEHAND-MANUAL.nl.md">Nederlands&nbsp;·&nbsp;Dutch</a> |
  <a href="docs/FREEHAND-MANUAL.id.md">Bahasa Indonesia&nbsp;·&nbsp;Indonesian</a> |
  <a href="docs/FREEHAND-MANUAL.tr.md">Türkçe&nbsp;·&nbsp;Turkish</a> |
  <a href="docs/FREEHAND-MANUAL.uk.md">Українська&nbsp;·&nbsp;Ukrainian</a> |
  <a href="docs/FREEHAND-MANUAL.vi.md">Tiếng Việt&nbsp;·&nbsp;Vietnamese</a> |
  <a href="docs/FREEHAND-MANUAL.ar.md">العربية&nbsp;·&nbsp;Arabic</a> |
  <a href="docs/FREEHAND-MANUAL.hi.md">हिन्दी&nbsp;·&nbsp;Hindi</a>
</p>

<p align="center">
  <strong>Featuring Delivery Guard by ADADP</strong>
</p>

<p align="center">
  See exactly what you submitted for AI review. Know when the code has changed. Approve only when the evidence still matches.
</p>

<p align="center">
  <strong><a href="https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4">Download the signed Windows x64 installer</a></strong> ·
  <a href="#delivery-guard-demo">Watch the 40-second demo</a> ·
  <a href="#get-a-second-opinion-on-a-diff-without-giving-the-reviewer-a-shell">Try the example</a> ·
  <a href="#install">Installation and verification</a>
</p>

Freehand DG is an independent Windows edition of [Microsoft FreeHand](https://github.com/microsoft/FreeHand). **Delivery Guard** lets you send a specific diff for review with no shell or tools, then check whether the code still matches that review before recording a local decision.

Both [Microsoft FreeHand v0.2.2 Preview](https://github.com/microsoft/FreeHand/releases/tag/v0.2.2) and [Freehand DG 0.2.2-win.4](https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4) run natively on Windows without WSL. DG also adds [GitHub sign-in, skill and MCP installers, and desktop features](#what-the-windows-build-adds). The 0.2.2-win.4 app supports 20 languages, including right-to-left Arabic and Hebrew, with localized desktop controls, manuals and release history. The language picker always displays each language’s native name and English name.

**Independent Windows edition maintained by ADADP AI LTD.** ADADP is not affiliated with Microsoft. Microsoft does not sponsor or endorse this edition.

> **Before installing** — ADADP AI LTD signed the [0.2.2-win.4 Windows installer](https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4) through Microsoft Artifact Signing (Public Trust). [Verify the publisher and checksum and back up your profile](#install).

[Billing example](#after-the-review) · [Try Delivery Guard](#try-delivery-guard) · [Architecture](#architecture) · [Screenshots](#screenshots) · [English manual](docs/FREEHAND-MANUAL.md) · [Hebrew manual](docs/FREEHAND-MANUAL.he.md) · [Website](https://freehand.adadp.com/) · [Report an issue](https://github.com/adadp/freehand-dg/issues)

## What’s new in 0.2.2-win.4

- **Arabic and Hindi** bring the desktop interface, manuals and release history to 20 languages. The welcome screens and accessibility labels are localized too.
- **[Try Delivery Guard](#try-delivery-guard)** has three guided examples. Explore a change after review, a weakened test or the exact text sent for review. Each example has a card with a description and a visible keyboard focus indicator in every theme.
- While a Delivery Guard dialog is open, unavailable desktop commands are disabled. They return when the dialog closes. **About** now identifies the independent Windows edition and its maintainer, ADADP AI LTD.

This release updates the interface and translations. The Delivery Guard and Undo runtime behavior is unchanged from win.3.

[Release notes](https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4) · [Acceptance record](docs/releases/0.2.2-win.4-acceptance.md)

## Architecture

Regular chat can use tools and project context. Delivery Guard Review runs with the text and limits you specify, plus fixed host instructions. A finished review leaves acceptance on hold. You can seal the evidence locally and check that it still matches the target before deciding whether to approve.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/freehand-architecture-en-dark.png">
  <img src="docs/assets/freehand-architecture-en-light.png" alt="Freehand DG architecture showing regular chat, optional review, the host receipt, local evidence checks and the final human decision." width="100%">
</picture>

Full-size diagram · [Light](docs/assets/freehand-architecture-en-light.png) · [Dark](docs/assets/freehand-architecture-en-dark.png)

## Delivery Guard demo

**Two tickets. One ID?**

Maya has ticket `0042`. Leo has `42`. Remove the leading zeros and both tickets have the same ID. Preview the diff, read the review and seal the evidence. The file matches the reviewed version, so the decision is yours. The duplicate is still there.

[![A review flags duplicate ticket IDs. The evidence matches and the decision is pending.](docs/assets/walkthrough-en-cf767c50a9a3.webp)](https://freehand.adadp.com/#demo)

**40 seconds · Silent** &nbsp; [Watch in English](https://freehand.adadp.com/#demo) · [צפייה בעברית](https://freehand.adadp.com/he/#demo) &nbsp; · &nbsp; [English MP4](docs/assets/walkthrough-en-f04dc4e1553f.mp4) · [MP4 בעברית](docs/assets/walkthrough-he-6ac984e912f3.mp4)

<details dir="rtl">
<summary>הצגת ההדגמה בעברית</summary>

<p dir="rtl">למאיה ולליאו יש עכשיו אותו מזהה. הקובץ תואם לגרסה שנבדקה, אבל הכפילות נשארה. ההחלטה בידיכם.</p>
<a href="https://freehand.adadp.com/he/#demo"><img src="docs/assets/walkthrough-he-b6ad0ba4f70f.webp" alt="הסקירה מזהה שני כרטיסים עם אותו מזהה. הראיות תואמות וההחלטה בידיכם."></a>

</details>

This walkthrough uses a scripted model reply and a local evidence check. No approval or rejection was recorded.

## After the review

**Your AI reviewed the code. But is it still the same code?**

The agent adds tax to a bill. The review finishes. Before you seal the evidence, someone removes `+ tax` from `billing.py`.

[![Removing tax after review makes approval unavailable until a new review and seal.](docs/assets/billing-en-cb35e4704c49.webp)](https://freehand.adadp.com/#evidence)

**45 seconds · Silent** &nbsp; [Watch in English](https://freehand.adadp.com/#evidence) · [צפייה בעברית](https://freehand.adadp.com/he/#evidence) &nbsp; · &nbsp; [English MP4](docs/assets/billing-en-e54a61e67bad.mp4) · [MP4 בעברית](docs/assets/billing-he-1d5b3ae8a921.mp4)

<details dir="rtl">
<summary>הצגת ההדגמה בעברית</summary>

<p dir="rtl">מישהו הסיר את המס אחרי הסקירה. אישור השינוי חסום. אחרי סקירה וחתימה מחדש, ההחלטה חוזרת לידיכם.</p>
<a href="https://freehand.adadp.com/he/#evidence"><img src="docs/assets/billing-he-8f86ed3cf8e7.webp" alt="המס הוסר לאחר הסקירה. אי אפשר לאשר את השינוי עד לסקירה ולחתימה מחדש."></a>

</details>

When you seal the evidence, Delivery Guard compares the project with its state at review time. Here the code changed, so **approval is unavailable**. Review the current diff and seal the new receipt before deciding. GitHub branch rules still govern merges.

The demo uses a scripted model reply. Delivery Guard ran the [evidence checks](docs/DELIVERY-GUARD.md#verifiable-delivery-evidence) in an isolated local Git project.

## Try Delivery Guard

**The test passed. What changed?**

Choose **Did the test change too?** in **Try Delivery Guard**. The test now expects `42` instead of `0042`. CheckWash flags the change even though the simulated test passes. Acknowledging the warning leaves it open. Whether the application preserves the leading zeros remains an open question.

[![Try Delivery Guard shows a simulated PASS alongside a warning about the changed test expectation.](docs/assets/try-en-e5914cd2df16.webp)](https://freehand.adadp.com/#try-delivery-guard)

**26 seconds · Silent** &nbsp; [Watch in English](https://freehand.adadp.com/#try-delivery-guard) · [צפייה בעברית](https://freehand.adadp.com/he/#try-delivery-guard) &nbsp; · &nbsp; [English MP4](docs/assets/try-en-55983b0d9859.mp4) · [MP4 בעברית](docs/assets/try-he-51c922f9050e.mp4)

<details dir="rtl">
<summary>הצגת ההדגמה בעברית</summary>

<p dir="rtl">בחרו באפשרות ״האם גם הבדיקה השתנתה?״. הבדיקה עברה, אבל הערך הצפוי השתנה. האזהרה נשארת פתוחה גם אחרי אישור קבלתה. זוהי הדמיה בלבד.</p>
<a href="https://freehand.adadp.com/he/#try-delivery-guard"><img src="docs/assets/try-he-52d7d77e5127.webp" alt="הבדיקה עברה בהדמיה, אבל הערך הצפוי השתנה והאזהרה נשארה פתוחה."></a>

</details>

This built-in simulation uses sample data. It makes no model calls, changes no project files and saves no decisions.

## Get a second opinion on a diff without giving the reviewer a shell

Delivery Guard is off by default. [Install Freehand DG](#install) and configure a supported model connection first. In an empty desktop chat, open the shield beside **Attach**. **Probe** checks capabilities locally without calling a model. For a text-only review, choose **Review** or paste this entire example into the empty message box. Keep the command on the first line.

```text
/adadp-delivery-guard DG/1 mode=review wall=30s calls=1 tools=0 agents=0 require=timer,calls,tools,agents
Ticket IDs are exact strings. Keep Maya and Leo distinct. Does this diff preserve the requirement?
-Maya=0042
+Maya=42
 Leo=42
```

**What to look for.** Removing the leading zeros gives Maya and Leo the same ID. The requirement says their IDs must stay distinct.

Before sending, check that the route beside **Send** says **Review**. Read the outgoing text and check the connection and limits. The app checks them again when you send. In Git, **Review selected diff** opens a preview where you can add your requirement and check the selected lines.

- **Review** sends the submitted text and fixed host instructions over a supported Responses HTTP connection. This example allows up to one model attempt in 30 seconds, with no tools, subagents, project files or chat history. Provider usage or charges may apply.
- **Regular chat**, Feedback and messages starting with `Review:` or `/review` do not apply these limits. They can allow tools.
- **Work** and **Verify** perform deterministic checks on text in the message. They cannot run a project.

The receipt separates the review result, the local decision and whether you can approve the change now. A finished review alone grants no approval. You can inspect the technical details, including which limits applied and what ran.

- **Awaiting your decision** means the evidence checks allow you to decide. The receipt distinguishes a decision tied to a review from a manual decision or a past one.
- **Approval unavailable** means a check is blocking approval. Read the reason shown. If the workspace changed since the review, review the new diff and seal its receipt. If the evidence may be stale, check it again before deciding.

Evidence refreshes when the window regains focus and when DG detects a change. **Last checked** shows the most recent observation. DG disables approval while it cannot establish freshness.

[User manual](docs/FREEHAND-MANUAL.md#delivery-guard-030) · [Delivery Guard guide](docs/DELIVERY-GUARD.md)

**What you can approve.** Delivery Guard captures the workspace before sending the review, checks it again when the review ends and compares both observations when you seal the evidence. The model sees the submitted text. The workspace checks run locally. If the observations are incomplete or disagree, you can’t record approval. A seal without a review receipt records a snapshot (`CAPTURED`).

**Optional local checks.** In **Delivery evidence**, choose **Run CheckWash** to run the bundled CheckWash 0.13.2 on a commit range you select in a clean Git working tree. You can also import an OffScript record. These results are advisory. An incomplete check blocks approval, and a pass can still include findings. Acknowledgment applies only to that finding. Resolution and delivery approval remain separate decisions.

**Before you commit.** The Git advisory shows recorded evidence and what remains unverified. It runs no new scan in the confirmation dialog, cannot establish coverage of every changed line and never blocks a commit.

**Decision record.** Each local decision links the exact seal, review, evidence fingerprint and advisory records to a UTC timestamp and the local action that recorded it. Freehand DG does not independently verify the operator’s identity. Use **Export…** to preview a Markdown report before saving it. Check the redactions before sharing. Exporting doesn’t upload anything to GitHub.

**Contents** · [Delivery Guard review](#get-a-second-opinion-on-a-diff-without-giving-the-reviewer-a-shell) · [Install](#install) · [What the Windows build adds](#what-the-windows-build-adds) · [Screenshots](#screenshots) · [Updates](#updates) · [Versions](#versions) · [How it's built](#how-its-built-github-actions) · [Build locally](#build-locally) · [What the patch changes](#what-the-patch-changes) · [Known limits](#known-limits) · [Uninstall](#uninstall) · [Security](#security) · [License and trademarks](#license-and-trademarks)

## Install

**Undo limits.** Keep a separate backup. Undo skips files over 10 MiB and common partial downloads. Each turn has a shared 100 MiB limit for changed content. A session keeps up to 100 checkpoints. File history expires after 30 days without a new checkpoint.

Before Undo or rewind restores files, DG checks ignored paths, verifies that the checkpoint covers the requested changes and prepares the saved content. If coverage or content is missing, DG stops before changing files or conversation history. Git cleanup can remove objects that older checkpoints need. DG does not keep independent copies of those objects.

If you deleted a file recorded in a checkpoint and a replacement now occupies its path, DG checks whether it can protect the replacement. If snapshot rules exclude it, **Undo and file-restoring Rewind stop the entire operation**. The replacement, other files, conversation and checkpoints stay intact. Move the replacement to a safe location and retry.

**Before upgrading**, export any conversations you want to keep as HTML. Use **Evidence → Export** separately for sealed evidence reports. These files are reference copies. Close both editions and back up the old profile and DG desktop preferences. Keep your verified previous installer.

DG 0.2.2-win.4 uses `%USERPROFILE%\.freehand-dg`. An upgrade from 0.2.2-win.3 keeps your DG profile. Microsoft FreeHand and earlier DG builds that shared its profile use `%USERPROFILE%\.freehand` by default. When switching from that shared profile, you may see an empty conversation list. Only the saved desktop language and theme carry over to a new default DG profile. Existing profiles stay intact. If you set `FREEHAND_HOME`, use separate folders for the two editions. See the [upgrade and recovery instructions](docs/FREEHAND-MANUAL.md#2-freehand-dg-for-windows-adadpfreehand-dg).

If you use 0.1.6-win.2 or earlier, back up first and follow the [legacy upgrade exception in the release notes](https://github.com/adadp/freehand-dg/releases/tag/v0.2.0-win.2). Setup will refuse an in-place upgrade in the reserved Microsoft `freehand-desktop` folder; if the installation is mixed or uncertain, stop and do not run its old uninstaller. The installer filename changed in 0.1.6-win.4.

> **Security** — The [0.2.2-win.4 installer](https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4) is digitally signed by ADADP AI LTD and timestamped. Independently check Authenticode and the SHA-256; a matching checksum alone does not establish publisher identity. Regular agent commands can run with your Windows account's permissions outside a sandbox. Use trusted repositories, MCP servers and skills. Isolate untrusted work in a virtual machine.

1. **Git for Windows and Git Bash are required.** Use the optional interactive choice at the end of a new installation if Git is missing, or install it from the [official download](https://git-scm.com/download/win). See our [recommended Git Setup choices](docs/FREEHAND-MANUAL.md#set-up-git-for-windows-required). Finish Git setup before starting Freehand DG.
2. **Download the installer.** Get `Freehand-DG-Windows-0.2.2-win.4-x64-Setup.exe` from the [signed release](https://github.com/adadp/freehand-dg/releases/tag/v0.2.2-win.4). Download `SHA256SUMS.txt` from the same release, and check the installer before you run it (see below).
3. **Verify the publisher, signature and SHA-256.** Put both files in a new folder and open PowerShell there. Run this check and confirm that it prints `True`.

   ```powershell
   $files = @(Get-ChildItem -File -Filter 'Freehand-DG-Windows-0.2.2-win.4-x64-Setup.exe')
   if ($files.Count -ne 1) { throw 'Expected one installer' }
   $exe = $files[0]
   $lines = @(Get-Content -LiteralPath .\SHA256SUMS.txt -ErrorAction Stop |
     Where-Object { $_.EndsWith("  " + $exe.Name) })
   if ($lines.Count -ne 1) { throw 'Expected one matching checksum' }
   $expected = '02f2c84b03e4aef3cbcfcf15a103c2dcf39da466c76acfe5d5783ff603d17fcf'
   $actual = (Get-FileHash -LiteralPath $exe.FullName -Algorithm SHA256).Hash
   $sig = Get-AuthenticodeSignature -LiteralPath $exe.FullName -ErrorAction Stop
   $publisher = $sig.SignerCertificate.GetNameInfo(
     [System.Security.Cryptography.X509Certificates.X509NameType]::SimpleName, $false)
   ($sig.Status -eq 'Valid') -and ($publisher -ceq 'ADADP AI LTD') -and
     ($actual -ieq $expected) -and (($lines[0] -split ' ')[0] -ieq $expected)
   ```

   If it prints `False` or reports an error, stop. Compare the installer digest with the one on the release page before running Setup.
4. **Run it after verification.** A signed installer can still trigger SmartScreen. Setup offers a per-user install and lets you choose the folder. In 0.2.2-win.4 a fresh per-user install defaults to `%LOCALAPPDATA%\Programs\freehand-dg`, separate from Microsoft’s `freehand-desktop`. An upgrade preserves a valid dedicated DG folder. Finish active work and exit DG before installing or uninstalling; Setup refuses to proceed while its own backend is running. If Setup reports mixed files or unresolved registration, stop and seek recovery guidance; preserve both profiles.
5. **Open it.** When Git is ready, start **Freehand DG** from Start (an existing shortcut may retain its old name on an upgrade), then sign in from the app or with `freehand login`.

In the current DG edition, sessions, settings and model sign-in data are kept in `%USERPROFILE%\.freehand-dg` (unless `FREEHAND_HOME` is explicitly set). The shared `~/.agents/skills` catalog and external Git/GitHub credentials are not migrated or isolated by this directory change. The app's own state lives in `%APPDATA%\Freehand (Unofficial Windows)`.

## What the Windows build adds

These are DG additions to the Microsoft FreeHand foundation; official Windows FreeHand now has its own native installer and terminal.

### Minimize to tray on close (Settings → General)
**On by default.** Closing the window hides Freehand DG to an icon in the notification area instead of quitting, so running tasks carry on.
- **Click the icon** to bring the window back. Its menu has **Show Freehand DG**, **Check for Updates…** and **Quit**.
- **The first time** the window is hidden, a notification says Freehand DG is still running in the tray. It's shown once.
- **Real quits still quit:** Quit in the tray menu, **File → Quit**, **Ctrl+Q**, Windows shutting down or signing out, and *Restart and install* for an update.
- **Starting Freehand DG again** while it's in the tray shows the hidden window.
- To quit on close instead, turn off **Settings → General → Minimize to tray on close**. The setting is kept with the app's other desktop preferences in `%APPDATA%\Freehand (Unofficial Windows)\state.json` (`minimizeToTray`).

### Help → About Freehand DG
Shows:
- the build's version (`<upstream>-win.<n>`) and the upstream tag and commit it was built from
- the "Unofficial Windows build, not affiliated with Microsoft" notice
- this repository's link
- buttons for the license and notices (`NOTICE-UNOFFICIAL.txt`) and the third-party notices (`THIRD_PARTY_NOTICES.txt`, `LICENSES.chromium.html`), all installed next to the app

### Help → Freehand DG Manual (F1)
- A short manual, in its own window: what Freehand is, what this build adds, and a few recommended workflows. The [English manual](docs/FREEHAND-MANUAL.md) and twelve localized manuals are bundled with the app and linked in the language selector above.
- Also under **Settings → Freehand DG Manual → Open the manual** (the Freehand group, after About).
- The viewer works offline. [marked](https://github.com/markedjs/marked), [DOMPurify](https://github.com/cure53/DOMPurify) and [Mermaid](https://github.com/mermaid-js/mermaid) are bundled from [`vendor/manual/`](vendor/manual) (checked against `SHA256SUMS` by the build, licenses installed next to the app as `THIRD_PARTY_MANUAL_VIEWER.txt`), and nothing is loaded from the internet. HTML in the Markdown is sanitized, web links open in your default browser, `#` links and the Contents list scroll inside the page, and it follows the app's light or dark theme.
- The Markdown pipeline follows the viewer of `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).

### Settings → Appearance → Language
- All 20 languages are available in the application UI, Windows menus, tray, dialogs, updater, Delivery Guard messages, manuals and What's New history. The language picker uses fixed native and English names so you can switch back even if you do not read the active language.
- The welcome tagline is bundled as script-appropriate handwritten or calligraphic artwork, with no remote font requests. The manual opens in the selected language; missing documents are identified as an English fallback.
- The main page uses RTL in Hebrew; code, paths, commands, terminals, identifiers and evidence fingerprints remain literal. Changing the language does not change the selected model or grant approval.
- **ACP** (`freehand acp`, new in FreeHand v0.1.4) works on Windows since 0.1.4-win.2: a thread reads stdin and writes block, because Windows pipes cannot be polled with `select()`.

### Settings → GitHub
- **Tools:** whether the GitHub CLI (`gh`) and Git for Windows are installed, with their versions. When one is missing, **Install with winget…** shows the exact `winget install` command, asks you to confirm, then runs it hidden and shows its progress.
- **Sign in:** **Sign in with GitHub** runs `gh auth login --web --git-protocol https`. The one-time code appears in Settings (with **Copy code**), and github.com/login/device opens in your browser. Once you're signed in, Settings shows the account and offers **Set up Git credentials** (`gh auth setup-git`) and **Sign out…**.
- **GitHub's MCP server:** the **Add GitHub MCP server** switch adds `https://api.githubcopilot.com/mcp/` as the MCP server `github`. Its token is **never stored by Freehand**: the config says `"Authorization": "Bearer ${gh:token}"`, and Freehand asks `gh auth token` for it each time the server is called. gh keeps the token in Windows Credential Manager.

### Settings → MCP servers → Add from registry / repo
1. **Find the server.** Search the official [MCP Registry](https://registry.modelcontextprotocol.io) (its `v0` API), or paste a GitHub repository URL. A repository is looked up in the registry first. If it isn't listed, Freehand guesses a command from its `package.json` `bin`, its `pyproject.toml` scripts or a hint in its README, and labels the result *guessed*.
2. **Pick how to run it**, from the server's `server.json`:

   | Source | Runs as |
   |---|---|
   | npm | `npx -y <package>@<version>` |
   | PyPI | `uvx <package>==<version>` |
   | OCI image | `docker run -i --rm <image>` |
   | Remote | `streamable-http` or `sse`, with its headers |

   Other kinds (NuGet, MCPB, packages that are HTTP servers themselves) are listed but can't be picked.
3. **Fill in its settings.** Each environment variable, argument and header shows its description. Missing runtimes (Node.js, uv, Docker) are named, with an **Install with winget…** button.
4. **Review and add.** Nothing runs until you confirm the exact command, the source repository and where secrets go. Freehand then adds the server to `mcp_servers` in `%USERPROFILE%\.freehand-dg\config.json` and test-connects it by listing its tools.

**Where secrets go:** values marked secret are saved in **Windows Credential Manager** as generic credentials named `Freehand/<NAME>`. You can see them under *Control Panel → Credential Manager → Windows Credentials*. `config.json` only holds a reference, `${secret:<NAME>}`, which is read when the server starts. Removing the server removes its secrets. On Windows the plaintext file store is for explicit tests only; normal operation uses Credential Manager and does not silently fall back. On POSIX the file store uses owner-only permissions.

**Config references** you can also write by hand in `config.json`:

| Reference | Value |
|---|---|
| `${NAME}` | the environment variable, as before |
| `${secret:NAME}` | a secret saved by the installer |
| `${gh:token}` | `gh auth token`, asked for each time |

An `sse` remote is written with `"transport": "sse"`. The Windows build's MCP client speaks the older HTTP+SSE transport as well as stdio and streamable HTTP.

### Settings → Skills → Install…
- **Sources:** a GitHub repository (`https://github.com/<owner>/<repo>`), a folder in one (`…/tree/<branch>/<path>`), or a local `.zip`.
- **Preview:** every folder with a `SKILL.md` is a skill. Its front matter needs a `name` (lowercase letters, digits, `-` and `_`, at most 40 characters) and a `description` of at most 500 characters. The preview shows each skill, its file count and size, and anything wrong with it.
- **Install:** each skill is installed **whole**, with its references and scripts, into `%USERPROFILE%\.freehand-dg\skills\<name>` (or `%FREEHAND_HOME%\skills\<name>`). Replacing an installed skill needs confirmation.
- **Refused archives:** ones with absolute paths, `..`, reserved Windows names or links, and ones too large to unpack (40 MB archive, 200 MB or 5,000 files unpacked).
- **Remove:** removing a skill deletes its whole folder, after confirmation.
- **Import…** is for one `SKILL.md`. Its picker offers Markdown files. If you pick a .zip anyway (it is recognized by its name or its `PK` start), it opens the **Install…** preview instead of the editor. Other files that aren't UTF-8 text are refused with a message. The skill's name comes from the front matter, or from the file name without its extensions.

### Fixes
- **No cmd window flashes at start:**
  - The desktop app starts the server launcher with no console at all (`DETACHED_PROCESS`).
  - The background server hides any console it's given.
  - The CI smoke test watches two ordinary starts of the installed app and fails if any console window appears.
- **The model picker no longer lists the same models twice.** Upstream shows each saved connection as a group. A legacy "OpenAI" connection with no API key falls back to the ChatGPT sign-in, so it listed the same models as the "ChatGPT" connection. A connection that reaches the same service with the same credentials and models as the default one is no longer shown as a group.
- **Dropdown lists in Settings are readable in dark and light themes.** The options get the theme's opaque colours. Windows painted the open list white, behind the dark theme's light text.

## Screenshots

[![Freehand DG for Windows in Light, Dark, Omarchy (Tokyo Night) and CAB Parchment](docs/assets/freehand-social-preview.jpg)](docs/assets/freehand-social-preview.jpg)

Choose a theme in **Settings → Appearance → Theme**. Select **System** to follow the Windows light or dark setting.

<details>
<summary>View individual screenshots</summary>

Select a screenshot to open it at full size.

<table>
  <tr>
    <td align="center" width="50%">
      <a href="docs/assets/freehand-dark.png"><img src="docs/assets/freehand-dark.png" alt="Freehand DG new conversation with Delivery Guard in the Dark theme"></a><br>
      <sub>Dark</sub>
    </td>
    <td align="center" width="50%">
      <a href="docs/assets/freehand-light.png"><img src="docs/assets/freehand-light.png" alt="Freehand DG new conversation with Delivery Guard in the Light theme"></a><br>
      <sub>Light</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <a href="docs/assets/freehand-cab-parchment.png"><img src="docs/assets/freehand-cab-parchment.png" alt="Freehand DG new conversation with Delivery Guard in the CAB Parchment theme"></a><br>
      <sub>CAB Parchment</sub>
    </td>
    <td align="center" width="50%">
      <a href="docs/assets/freehand-omarchy.png"><img src="docs/assets/freehand-omarchy.png" alt="Freehand DG new conversation with Delivery Guard in the Omarchy (Tokyo Night) theme"></a><br>
      <sub>Omarchy (Tokyo Night)</sub>
    </td>
  </tr>
</table>

</details>

## Updates

**Release notes.** The updater shows the installed and downloaded versions separately. It displays the notes for the target version in your selected language, along with details shared across languages.

**Where updates come from:** only this repository's releases. The app never reads Microsoft's release feeds (`latest-mac.yml`, `latest-linux.yml`). On Windows it reads `latest.yml`, and only from the release it picked here.

**When it checks:** 15 seconds after the app starts, then every hour while it stays open (and when the computer wakes from sleep, if the last check is an hour old), and whenever you choose **Help → Check for Updates…**. The quiet checks follow the **automatic checks** switch in Settings → General, never overlap a check or a download, stop once an update is downloaded and waiting, and stay silent when nothing is newer or the computer is offline.

**Automatic updates:** checks and downloads are enabled by default. Disable either in Settings → General → Updates. With automatic downloads off, choose Download when offered. Downloaded updates are installed on Restart to update or when quitting, provided the service is idle; busy tasks postpone installation.

**How the download is verified:** the updater checks the SHA-512 recorded in the release's latest.yml. The 0.2.2-win.4 signed build also checks the configured publisher ADADP AI LTD. Older unsigned builds have no publisherName configured and do not check Authenticode. Check the release notes for the signing status of your installer.

**SmartScreen:** it can warn again when an updated installer runs, even for a validly signed installer; code signing does not guarantee SmartScreen reputation.

**Channels:** this follows upstream's update channel, set in upstream's `package.json`.
- On the `preview` channel (FreeHand 0.1.x), every release here is offered.
- On the `stable` channel, only `<version>-win.<n>` builds of stable upstream versions are offered.

### Versions

Each release is `<upstream version>-win.<n>`. For example, `0.1.3-win.1` is the first Windows build of FreeHand v0.1.3, and `0.1.3-win.2` is a rebuild with a fixed patch. An upstream prerelease becomes `<upstream prerelease>.win.<n>`, for example `0.2.0-beta.1.win.1`. Releases are tagged `v<version>`.

Why this scheme:
- It's ordinary SemVer precedence, which is how both the app and electron-updater compare versions (`semver.gt`).
- Rebuilds order by `n`, compared numerically.
- A newer upstream version always wins: `0.1.4-win.1` > `0.1.3-win.9`.
- `win` sorts after `alpha`, `beta`, `preview` and `rc`, so `0.2.0-win.1` > `0.2.0-rc.1.win.3`.

Build metadata (`+win.1`) would be ignored by SemVer precedence, and an invented 4th number isn't SemVer, so neither was used. Local builds default to `<upstream>-win.0`, which every published build of the same upstream version replaces.

## How it's built (GitHub Actions)

**0.2.2-win.4 signing and release.** The published installer is the same signed build that passed qualification. The [acceptance record](docs/releases/0.2.2-win.4-acceptance.md) identifies the source tree and covers the signed differential upgrade from win.3, all 20 manuals, the redesigned examples and installed Arabic and Hindi UI checks. [BUILD-INFO.txt](https://github.com/adadp/freehand-dg/releases/download/v0.2.2-win.4/BUILD-INFO.txt) lists the upstream revision. The automated Release workflow remains separate from signed production releases. Watch upstream remains disabled.

This repository builds and publishes the independent Freehand DG Windows x64 installer based on [FreeHand](https://github.com/microsoft/FreeHand). It holds a source overlay, an integration patch against upstream, build scripts and GitHub Actions workflows. The installers are on the [Releases](https://github.com/adadp/freehand-dg/releases) page.

| Workflow | Trigger | What it does |
|---|---|---|
| [`build.yml`](.github/workflows/build.yml) | Manual (upstream tag, default `v0.2.0`); called by `release.yml` | First a quick Linux preflight checks that the overlay and the integration patch apply to the exact tag, that the port's Python and JavaScript parse, and that our script tests pass. Then, on `windows-2025` (pinned, with Node.js, uv, Python and PyInstaller at exact versions), it does the following, but never publishes: <ol><li>Clones `microsoft/FreeHand` at the tag and prepares it with `scripts/prepare-source.js`: copies `overlay/` (the files the port adds) and applies `patches/freehand-windows-integration.patch` (its edits to upstream's files).</li><li>Runs the required tests (the Windows port tests, including `freehand acp` over real pipes, and the updater, language and manual tests), and upstream's mandatory ACP tests; the remaining full Python suite is informational.</li><li>Freezes the CLI (PyInstaller) and builds the NSIS installer with `--publish never`.</li><li>Verifies `latest.yml` against the installer.</li><li>Smoke-tests a silent install: `freehand.exe --version`, the background server (`/api/ping`, `/api/shutdown`), the desktop app's own smoke check, two ordinary starts watched for console windows (`scripts/Watch-ConsoleWindows.ps1`), Settings → Skills driven through the DevTools protocol (`scripts/smoke-skills-ui.js`: Import… and Install… with a .zip), `freehand acp` over pipes (`scripts/smoke-acp.js`), Hebrew in the page and the manual viewer (`scripts/smoke-hebrew-ui.js`, plus pictures of the menu bar and About window), closing the window (it must hide to the tray) and starting again (it must show), then a silent uninstall.</li><li>Uploads the files and logs.</li></ol> |
| [`release.yml`](.github/workflows/release.yml) | Manual or called by `watch-upstream.yml` when enabled | Runs `build.yml` and verifies again. It then creates the release `v<version>` as a draft and uploads the installer, its `.blockmap`, `latest.yml` and `SHA256SUMS.txt`. It reads the draft back and checks each file's name, size and SHA-256 (re-downloaded). Only then does it publish the release (not a prerelease, marked latest). If anything fails, the job fails and reports the release's confirmed state (draft, published, or unknown) instead of assuming. It refuses an existing release or Git tag and never overwrites, deletes or moves one (`scripts/publish-release.sh`). |
| [`watch-upstream.yml`](.github/workflows/watch-upstream.yml) | Currently disabled. When enabled, daily at 04:17 UTC or manually | Looks up FreeHand's newest release. If no release here was built from it, it runs `release.yml`. If the patch no longer applies, or a test or the build fails, nothing is released, and one issue (label `upstream-build-failure`) is opened or updated with the log tails. If an unresolved draft release is in the way, nothing is built, one issue (label `release-draft-needs-attention`) is opened or updated in place (never one per day), and the run fails until the draft is resolved. |

Permissions are set per job: `contents: read` almost everywhere. `contents: write` is held by the publishing job, and also by the resolve job of `build.yml` and the check job of `watch-upstream.yml`. Those two hold it only because GitHub lists draft releases solely to tokens that can push, and they write nothing: they read the release list to find an unresolved draft. `issues: write` is held only by the jobs that file a report (a failed build, or a leftover draft). Third-party actions are pinned to commit SHAs. Publishing uses the workflow's own `GITHUB_TOKEN`, with no other secrets.

## Build locally

Prerequisites: Windows 10 or 11 x64, Git for Windows, Node.js 22.12 or later, and [uv](https://docs.astral.sh/uv/). `-InstallMissing` installs them with winget.

```powershell
git clone https://github.com/adadp/freehand-dg.git
cd freehand-dg
powershell -ExecutionPolicy Bypass -File scripts\Build-FreehandWindows.ps1 -Ref v0.2.2 -Version 0.2.2-win.4 -InstallMissing
# -> %USERPROFILE%\freehand-win-build\release-artifacts\Freehand-DG-Windows-0.2.2-win.4-x64-Setup.exe
```

Options:
- `-Version 0.1.3-win.5` sets the version.
- `-SkipTests` skips the tests.
- `-FullSuite` also runs upstream's whole suite.
- `-OutDir` / `-WorkDir` choose the folders.

To smoke-test the result on a throwaway machine, run `scripts\Test-Installer.ps1 -Installer <setup.exe>`.

## What the patch changes

The port is two parts, applied by `scripts/prepare-source.js` (see [docs/PORT-MAINTENANCE.md](docs/PORT-MAINTENANCE.md)):
- `overlay/`: the files the port adds, at their upstream-relative paths. They are copied in and never overwrite an upstream file.
- `patches/freehand-windows-integration.patch`: the edits to upstream's own files, applied strictly with `git apply`.

In summary:
- **Platform layer:** a new `src/freehand/runtime/oscompat.py`. The bash tool, `!commands` and hooks use Git for Windows' `bash.exe`, found via `FREEHAND_BASH`, the registry, PATH or the standard install folders, and never WSL's `bash.exe`.
- **Process control:** upstream native Windows job objects manage commands and their children; hidden helper launch protections are retained.
- **No console windows:** every background child process (git, bash, hooks, MCP servers, the Codex usage lookup, `npm`) starts with `CREATE_NO_WINDOW` and a hidden start-up window, so nothing flashes. The background server has a hidden console of its own, which its children inherit. Only what you work in, such as `$EDITOR` in the terminal, keeps its console.
- **Locks:** upstream native Windows range locks use `LockFileEx`; session locks live outside the session directory.
- **Background server:** starts detached.
- **Encoding:** Python's UTF-8 mode is on.
- **Terminal:** upstream native Windows ConPTY (`src/freehand/winpty.py`), with DG shell selection (explicit override, supported `SHELL`, Git Bash, PowerShell, then cmd). No external pywinpty package.
- **Desktop:**
  - `freehand.exe` and `electron-builder.win.js` (its own appId and product name; NSIS x64; `publish` → this repository).
  - The updater reads this repository's releases.
  - `bundle-cli.py` freezes the CLI on Windows.
- **Settings additions:** `github.py`, `mcp_install.py`, `skill_install.py`, `secretstore.py` and `jobs.py` (background installs and sign-ins), panels in `web/workbench.js`, and `desktop/windows/about.js` and `desktop/windows/tray.js`.
- **Tests:**
  - Python: `tests/test_windows_port.py`, `tests/test_windows_no_console.py` and `tests/test_windows_extras.py`.
  - Node: `tests/desktop_updates_windows.js`, `tests/desktop_about_windows.js` and `tests/desktop_tray_windows.js`.

This is a Windows-targeted port. Source tests do not establish full Linux or macOS compatibility.

## Known limits

- After you switch languages in regular chat, the route badge can briefly keep its previous label. Editing the draft refreshes it. This affects the label only. The route and permissions stay the same.

- The model's shell is MSYS2 bash. Windows paths look like `/c/...` inside it.
- Windows ACP sessions use an authenticated loopback MCP broker instead of Unix sockets.
- Persistent MCP servers restart on every call, because Windows Python has no `AF_UNIX`.
- The terminal colour theme can't detect the background colour.
- **The MCP installer runs servers locally:**
  - It shows the exact command and asks before it runs. Still, `npx`, `uvx` and `docker` download and run the server's code: add only servers you trust.
  - Only stdio packages and remotes are supported.
  - A command guessed from a repository may need editing.
- **winget installs may need you:** Windows can ask for permission, and a tool installed meanwhile may need Freehand restarted before its new PATH is seen.
- SmartScreen and antivirus tools can warn even about signed files. See the release notes and verify the expected publisher and SHA-256.

## Uninstall

1. Quit the app. Open **Settings → Apps → Installed apps**, find **Freehand DG** and choose **Uninstall**. Older installations may appear as **Freehand (Unofficial Windows)**.
2. Uninstalling leaves your data in place. Back up anything you want to keep. **Do not delete either data directory as routine cleanup.** The new DG default is `%USERPROFILE%\.freehand-dg`. Preserve `%USERPROFILE%\.freehand`: Freehand DG 0.1.6-win.4 and Microsoft FreeHand 0.2.0 can both use this directory, including sessions, settings and sign-in data. If you explicitly want to erase data, first confirm the effective `FREEHAND_HOME` and that no other edition uses it. Preserve the legacy folder if you are unsure. `%APPDATA%\Freehand (Unofficial Windows)` is the legacy Freehand DG desktop state folder; only remove it if you no longer need those preferences.

## Security

Problems in the Windows port (the installer, the updater, the MCP and skill installers, the secret store) are reported **privately** through GitHub: *Security → Report a vulnerability* on this repository. Problems in FreeHand itself go to Microsoft. See [SECURITY.md](SECURITY.md). Every installer is published with its SHA-256 (see *Install*), and the build workflows use pinned actions and read-only tokens by default (see *How it's built*).

## License and trademarks

[MIT](LICENSE). FreeHand is Copyright (c) Microsoft Corporation. Original Freehand DG contributions, including Delivery Guard, Windows enhancements, localization and documentation, are Copyright (c) 2026 ADADP AI LTD to the extent it owns those rights. Recommended visible credit: “Includes Delivery Guard and/or other components developed by ADADP AI LTD.” This is voluntary; the MIT copyright and permission notices must be retained. See also [NOTICE](NOTICE) and [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

"Microsoft" and Microsoft's product and project names, including FreeHand, are trademarks or names of Microsoft Corporation. They are used here only to identify the upstream project. Authorized use of Microsoft trademarks or logos is subject to [Microsoft's Trademark & Brand Guidelines](https://www.microsoft.com/legal/intellectualproperty/trademarks/usage/general). ADADP AI LTD maintains this Windows edition independently. Microsoft does not sponsor or endorse it.
