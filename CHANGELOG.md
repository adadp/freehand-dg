# Changelog

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original copyrightable documentation and translations; upstream and third-party rights retained) -->
<!-- SPDX-License-Identifier: MIT -->

Changes in the unofficial Windows build. Upstream's own changes are in [FreeHand's changelog](https://github.com/microsoft/FreeHand/blob/main/CHANGELOG.md). Versions are `<upstream>-win.<n>` (see the README).

## [0.2.2-win.4] - 2027-01-01

- Adds Arabic and Hindi, bringing the desktop interface, manuals, release history, accessibility and welcome artwork to 20 languages.
- Redesigned Try Delivery Guard with clearly identifiable example cards, better spacing, keyboard focus and theme-aware styling. Native commands that cannot operate during a Delivery Guard modal are disabled and restored when it closes.
- About identifies Freehand DG as an independent Windows edition maintained by ADADP AI LTD, preserving Microsoft attribution and non-affiliation.

## [0.2.2-win.3] - 2026-12-31

- Clearer Delivery Guard receipts separate the result, exact local decision provenance and current approval eligibility. Technical details remain available, and passive status reads remain audited without flooding the conversation.
- Preserves the exact selected review and form inputs after errors. Evidence refreshes on focus and detected changes, shows when it was last checked, and disables approval while freshness is unknown. Existing review-bound refusal and restoration safeguards remain unchanged.
- Git and Evidence share a single visible side-panel slot. Review my changes opens the existing explicit diff-review route. A non-blocking Commit advisory reports recorded facts and unverified coverage; it does not perform a new scan in the confirmation, prove per-hunk coverage, or enforce delivery policy.
- Adds optional, clearly labeled guided simulations for changed code and changed test expectations, without model calls, project modifications or saved decisions. All eighteen languages, four themes and existing local evidence commands remain supported.
- Undo and file-restoring Rewind now refuse the entire operation when a previously captured deletion must be restored but a replacement is excluded by the current snapshot rules. The replacement, other files, conversation and checkpoint history remain intact; moving the obstruction aside permits recovery.

## [0.2.2-win.2] - 2026-12-31

- Review-bound approval now waits for the initial bounded workspace capture and requires complete, consistent start, end and sealing observations. Model input, observed workspace and sealed scope remain distinct; missing or changed evidence refuses approval.
- Local decisions bind the exact seal, review, evidence fingerprint, UTC time, local action origin and advisory records. Operator identity is not independently authenticated. Acknowledging a finding is neither resolution nor approval.
- Adds optional native CheckWash 0.13.2 for an explicitly selected clean committed Git range and a task-agnostic OffScript adapter/import. Results remain advisory and local; incomplete checks block approval, and silence does not establish target examination.
- The Windows updater associates release notes with the actual target version, renders the complete relevant language and shared details as inert readable text, and clearly distinguishes the installed and downloaded versions. Existing signing, Undo and coexistence safeguards remain.

## [0.2.2-win.1] - 2026-12-30

- Rebased on Microsoft FreeHand 0.2.2 Preview. Includes saved tool results, improved connection and sign-in handling, terminal improvements and upstream security fixes. The independent DG profile, identity and optional Delivery Guard behavior are preserved.
- Adds Traditional Chinese, Indonesian, Turkish, Ukrainian and Vietnamese. The interface, native Windows controls, manuals, release history, accessibility and handwritten welcome artwork support eighteen languages, retaining Hebrew and Dutch.
- Snapshots skip common partial downloads and individual files over 10 MiB. The 100 MiB changed-content budget applies across a turn, and low disk space can prevent checkpoint admission. History is bounded to 100 checkpoints per session and expires after 30 days without a new recorded boundary.
- DG retains verified-handle admission, ignored-path protection and disclosure prevention, historical restoration checks and prepared-content restoration. A discarded or expired checkpoint is not a successfully consumed checkpoint; insufficient coverage must refuse file-restoring rewind before changing files or conversation history.
- Conversation-only rewind does not wait for a file scan. Explicit full quit preserves drafts and stops an idle service; ongoing work or terminals prevent it. The existing DG native tray, updater and separate installation identity remain.
- Delivery Guard approval integrity, review binding, first-attempt reliability, advisory acknowledgment and experimental integrations remain separate workstreams; this release does not claim they are fixed.

## [0.2.1-win.1] - 2026-12-30

- Rebased on Microsoft FreeHand 0.2.1 Preview. Freehand DG retains its separate Windows data home, native menus, update feed, nine languages and existing Delivery Guard limits.
- Adds Korean, Brazilian Portuguese, Polish and Dutch to the existing nine languages. The interface, native Windows menus and dialogs, accessibility labels, manuals, release history and handwritten welcome taglines now support thirteen languages. The language selector always displays the native name followed by the English name.
- Undo and file-restoring rewind protect pre-existing ignored files when Git ignore rules or branches change. Default Changes output does not expose their contents. Historical checkpoints without enough evidence preserve ambiguous files or refuse restoration; a missing turn end refuses restoration. Back up your files and inspect proposed changes before restoring.
- File restoration is refused before changing files or conversation history if required checkpoints or saved content are unavailable. Checkpoints may depend on Git objects in your project that can disappear during repository cleanup; they are not a backup.
- A workspace capture that detects inconsistent Git state or file inventory stays unverified. Incomplete, stale or divergent review evidence still cannot be approved. This safety release does not promise improved first-attempt approval rates or independently authenticated operator identity.
- The Windows checkpoint wait is bounded at ten seconds. Completed checkpoints that were legitimately consumed by a successful restore no longer prevent a subsequent healthy Undo. If restoration history cannot be finalized, further file restoration is refused; files or conversation history may already have changed. Inspect the workspace and history before further Undo; do not repeat the restore.
- A push normally targets the current branch name on the selected remote, even when the branch tracks a differently named branch. Explicit upstream or tracking settings are honored. Push and pull request confirmations show the precise push destination, and Pull shows the tracked branch.

## [0.2.0-win.2] - 2026-12-28

- Adds French, German, Italian, Japanese, Russian and Spanish alongside English, Hebrew and Simplified Chinese. Choose your language in Settings → Appearance. Hebrew retains right-to-left layout; the other languages use left-to-right layout. The language selector always uses each language’s native name followed by its English name, regardless of the active language.
- Localizes the application interface, Windows menus, tray, dialogs, updater and Delivery Guard messages in all nine languages, including dynamic messages with counts and file names. Literal commands, project data, identifiers and evidence fingerprints remain unchanged; language selection does not change the selected model or authorize any work.
- The welcome tagline uses script-appropriate handwritten or calligraphic SVG artwork matched to the website wording in all nine languages and four themes. The artwork is bundled locally and needs no font installation or remote font request.
- Includes complete localized manuals and What's New release history in all nine languages. Help → Freehand DG Manual (F1) opens the guide for the selected language; if a guide is missing, the application identifies an English fallback rather than pretending it is translated. Localized Markdown changelogs complement the canonical English changelog.
- Remains based on Microsoft FreeHand v0.2.0 Preview. Git for Windows is required; the independent Freehand DG data home (%USERPROFILE%\.freehand-dg), application identity, production updater and Delivery Guard 0.3.0 policies remain unchanged. Delivery Guard is optional and off by default. The installer remains unsigned until Azure Artifact Signing is validated and operational.
- Fresh per-user installations use %LOCALAPPDATA%\Programs\freehand-dg, separate from Microsoft FreeHand. Setup preserves valid dedicated upgrade paths, refuses occupied or mixed destinations and active DG processes, and can replace the verified missing win.1 registration without removing either data profile.
- The Ribbon F with shield is enlarged to match the original FreeHand F height in the sidebar, welcome and startup animation, with the smooth handoff preserved.
- Strengthens ADADP AI LTD attribution for its original Delivery Guard, Windows enhancements, localization and documentation contributions. Source and installed distributions retain both Microsoft and ADADP MIT notices; the recommended visible credit is voluntary. The MIT license terms and third-party rights are unchanged.

## [0.2.0-win.1] - 2026-12-27

Based on [Microsoft FreeHand v0.2.0 Preview](https://github.com/microsoft/FreeHand/blob/v0.2.0/CHANGELOG.md).

- Important for upgrades: Freehand DG 0.2.0-win.1 uses `%USERPROFILE%\.freehand-dg`, separate from Microsoft FreeHand's `%USERPROFILE%\.freehand`. Upgrading from older DG releases starts a fresh data profile unless the new home already exists. Old conversations, drafts, skills, settings and sign-in data are not moved or deleted. Only your saved desktop language and theme are carried into an absent default DG home; existing new-home settings and explicit override profiles are not overwritten. An empty conversation list does not mean data was lost. Keep your legacy folder and backup. An explicit `FREEHAND_HOME` overrides the default; do not point the two editions at the same data folder. Before upgrading, export HTML conversations and sealed evidence reports separately for reference, and back up the old profile. There is no automatic import. See the manual for safe rollback guidance.
- Rebased on Microsoft FreeHand v0.2.0 Preview. Retains the independent DG desktop identity, updater, English/Hebrew interface and four themes. Git for Windows remains required; the terminal uses upstream native ConPTY instead of pywinpty.
- Delivery Guard 0.3.0 remains optional and off by default, with bounded Review, deterministic inline Work/Verify, and local evidence. Persistent reasoning is not supported for bounded Review. Paid Anthropic cache refresh remains disabled by default and is excluded from Delivery Guard.
- Reconciles Windows conversation discovery, workspace Changes and Undo, Git, attachments, welcome readiness, localization, desktop helpers and upstream security changes. Corrects two always-true evidence-test assertions. The Hebrew welcome artwork uses Gveret Levin with AI in left-to-right order.
- Unsigned until Azure Artifact Signing is validated and operational. OffScript remains a separate pilot; wider localization is a separate workstream.

## [0.1.6-win.4] - 2026-12-24

Based on Microsoft FreeHand v0.1.6.

- The welcome page of a new conversation shows the two-line tagline "Give your AI agents a free hand." / "Keep the final say." in the existing gradient lettering. In Hebrew it shows "תנו לסוכני ה־AI שלכם יד חופשית." / "המילה האחרונה היא שלכם.", and switching the language switches the lettering.
- The Windows Setup file is now `Freehand-DG-Windows-<version>-x64-Setup.exe`, with the matching `.blockmap`. The 0.1.6-win.3 updater accepts both this name and the earlier `Freehand-Unofficial-Windows-<version>-x64-Setup.exe`. Upgrading to 0.1.6-win.4: 0.1.6-win.3 updates automatically to 0.1.6-win.4. 0.1.6-win.2 and earlier cannot update automatically across the Setup file rename: run `Freehand-DG-Windows-0.1.6-win.4-x64-Setup.exe` manually (the in-place upgrade keeps the existing install folder and settings), or update to 0.1.6-win.3 first and then let it update automatically. The Windows build tests both manual in-place upgrades, 0.1.6-win.3 to 0.1.6-win.4 and 0.1.6-win.2 to 0.1.6-win.4, with a draft and desktop preferences seeded before Setup and checked afterwards. The application identifier, profile folders, executable and uninstaller names, install folder and Publisher are unchanged.
- Delivery Guard adds optional, explicitly invoked evidence commands (`/adadp-delivery-guard DG/1 evidence=...`). They are local and deterministic, never call a model, and leave acceptance on HOLD.
- `evidence=seal` records SHA-256 fingerprints of the requirement, the reviewed revision (Git commit, working tree changes and listed files), the scope and the exclusions. With `"review": "<run>"` it binds to a Delivery Guard review receipt and records that receipt's ID, the exact review input and the host review outcome (bound review evidence). Without a review receipt it is a standalone state capture, and its host outcome is `CAPTURED`, never `FINISHED`. The host outcome and the human decision are recorded separately; `evidence=approve` records your decision, and refuses to approve stale evidence.
- `evidence=status` and later evidence receipts mark evidence as stale when the commit, the working tree changes, a reviewed file or the requirement differs from what was sealed.
- `evidence=export` writes a **local PR-ready report** (Markdown) bound to the sealed commit, labelled for a pull request when you give its number. It is not a GitHub PR Artifacts integration: nothing is uploaded or written to GitHub. Redaction of secrets and local paths is best-effort, so preview the report (`{"preview": true}`, or **Export...** in the drawer) and check it before sharing.
- `evidence=checkwash` runs the optional **local test-integrity checks (experimental)**: skipped tests, tautological or always-true assertions, removed or weakened assertions, changed expected values in assertions (for example `0042` changed to `42`) and tests without assertions. Results are `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` or `INCOMPLETE`; zero findings does not prove tests are correct, and the real CheckWash integration is not yet evaluated.
- `evidence=offscript` attaches an optional operator-supplied OffScript record with its SHA-256, commit binding and pass/fail result, and marks it stale when it belongs to another commit. It is an optional operator-supplied record; provenance is not independently verified. OffScript itself is not run; an adapter is deferred to win.5. No external corpus is bundled.
- The host observes the workspace state (Git `HEAD`, the working-tree change digest and a digest of the project files) around the start of a Delivery Guard review and again when it ends. These captures run in the background, outside the Delivery Guard deadline: they never delay arming the timer, cancelling the review or showing the timeout receipt. They are the workspace state observed by the host, kept separate from the text actually reviewed (the exact review input submitted to the model, recorded on the review receipt). When `evidence=seal` binds to that receipt, it compares the seal-time project state with that review-time snapshot. If the project changed between the review and the seal (for example revision A was reviewed and the file was changed to B before sealing), the seal is marked **diverged from the review**: it stays stale, is not shown as current for that review, and cannot be approved as a completed review of it. If the host-observed workspace state from the start or the end of the review is missing, unavailable or was not finished when the evidence is sealed, the binding is unverified and the evidence is incomplete. A start-of-review capture counts as review-time state only if it had finished before the review was dispatched to the model: the host records the capture timing relative to dispatch and completion, and a capture that finished later (for example, after the review had already completed) is a delayed observation, never verified review-time state, so the binding is unverified and approval as a completed review of that revision is refused. The exact submitted text stays independently bound. The drawer and the report separate the **text actually reviewed** (submitted to the model), the **workspace state observed by the host** around the review, and the **seal-time project state** (captured later, when the evidence was sealed).
- Approval policy (fail closed): approval is refused while the seal is stale, diverged from its review or incomplete, and while the latest recorded advisory check (the local test-integrity checks) is incomplete, until that check is re-run without being incomplete. An advisory check that was never run does not block approval. An incomplete advisory check stays marked incomplete across status refreshes. Approval is always a human decision.
- Saving a report requires `expected_digest`, the SHA-256 of the previewed report. If the evidence changed since the preview, saving is refused, nothing is written, and the report must be previewed again; the saved file is exactly the previewed bytes.
- **View evidence** on a receipt opens that receipt's own seal; on a review receipt it opens the latest seal bound to that review. Each drawer request and confirmation is tied to its conversation and to the selected seal or review, so a delayed response or a confirmation after switching conversations, seals or reviews never shows or changes another conversation's or selection's evidence. On a review receipt that has no seal yet, **View evidence** shows **No seal for this review** and preselects that review in the seal form, instead of showing a later unrelated seal. Before the first seal, the drawer lists the review receipts that a first seal can bind.
- Evidence fails closed: a failed Git read, or a missing, unreadable or non-UTF-8 test file, is recorded as **incomplete** instead of an empty diff or a skipped file, and incomplete evidence cannot be approved. Staleness of a test-integrity result compares the recorded working-tree digest as well as the commit.
- A collapsible **Delivery evidence** drawer opens from the **Evidence** button in the conversation header or from **View evidence** on a Delivery Guard receipt. It keeps the conversation visible beside it, in English and Hebrew and in all four themes. It shows whether the evidence is current, stale or incomplete, shows the host outcome apart from your decision (pending, approved or rejected), keeps fingerprints and scope under **Fingerprints & scope details**, and offers the advisory checks, **Check current state**, **New seal...**, **Record approval...**, **Reject...** and **Export...**. Ordinary chat and the typed evidence commands work as before; approval is always a human decision.

## [0.1.6-win.3] - 2026-12-24

Based on Microsoft FreeHand v0.1.6.

- Setup now shows the Freehand DG Ribbon artwork: the welcome and finish pages use a Freehand DG sidebar, the other wizard pages use a Freehand DG header, and the Setup and uninstaller programs carry the Ribbon icon. Wizard titles, pages and the installed display name say Freehand DG.
- A fresh per-user install now defaults to `%LOCALAPPDATA%\Programs\Adadp\Freehand-DG`. An existing installation keeps its recorded folder (for example `%LOCALAPPDATA%\Programs\Freehand (Unofficial Windows)` from 0.1.6-win.2) and upgrades in place.
- The application identifier, profile folders, executable name, uninstaller file name, Setup file name and update feed are unchanged, so an existing installation keeps its data and shortcuts.
- The updater accepts the installer under both the published name `Freehand-Unofficial-Windows-<version>-x64-Setup.exe` and `Freehand-DG-Windows-<version>-x64-Setup.exe`, and rejects any other file name. This release still publishes the existing name.
- Delivery Guard Review accepts a saved, refreshable ChatGPT sign-in in its offline preview, matching Settings. An explicit Send renews an expired or missing access token; if renewal fails, the review stops with HOLD and asks you to retry or sign in again.
- A review keeps the connection and account shown in its preview. Signing out, switching accounts or changing the connection settings between preview and Send stops with HOLD instead of falling back to another credential.
- ChatGPT sign-in changes and token renewals from ordinary chat and from Delivery Guard are serialized, so a renewal never restores a signed-out account or spends the same refresh token twice.
- The Windows installer remains unsigned until Microsoft Azure Artifact Signing is validated and verified.

## [0.1.6-win.2] - 2026-12-22

Based on Microsoft FreeHand v0.1.6. Freehand DG is the independently maintained Windows edition.

- The repository and production updater move to `adadp/freehand-dg`. The installation identity, profile paths and Setup asset naming remain unchanged for upgrades.
- New installations offer an optional, unchecked Git for Windows setup action. Git and Git Bash are required; updates and silent installs never initiate Git downloads.
- English and Hebrew manuals explain recommended Git Setup choices.
- Restores the original Microsoft FreeHand lettering and pen-stroke animation, with a transition to the Ribbon artwork and the Freehand DG wordmark.
- Typing the Delivery Guard slash command opens command help without sending; a new conversation can be named and saved before sending.
- The Delivery Guard shield opens on the no-inference Probe. The composer shows the actual route and an explicit review of what will be sent.
- Structured host receipts and an explicit Review selected diff action distinguish local evidence from model output.
- Git keeps selected files across refreshes; checkpoint Changes are distinguished from Git changes, including unavailable and empty states.
- Clearer copy and move labels, with the same project and file semantics.
- Freehand DG has a new Ribbon icon and display identity, retains the existing installation identity, and migrates eligible managed shortcuts without overwriting unrelated links.

## [0.1.6-win.1] - 2026-12-20

Based on [Microsoft FreeHand v0.1.6](https://github.com/microsoft/FreeHand/releases/tag/v0.1.6). This is the unofficial Windows port; no separate v0.1.5-win.9 release was published.

- Keeps upstream v0.1.6 credential, redirect, Git and dependency hardening while preserving Windows snapshot isolation.
- Delivery Guard 0.3.0 remains off by default, with explicit Probe, bounded Review and deterministic inline Work and Verify.
- Paid Anthropic cache refresh is off by default on Windows. Ordinary sessions can opt in through configuration; guarded turns never use it.
- Changes, individual file Revert and Undo preserve the active conversation and distinguish refresh errors from an empty list.
- Connection readiness and background refresh preserve pending project navigation; Appearance updates when switching between English and Hebrew.
- Includes Windows context menus, consistent slim scrollbars and updated English and Hebrew guides.

### Fixed
- **Software update.** The release-notes pane uses the shared slim scrollbar, clear of the rounded card edge. It keeps its scroll position while the download progresses.
- The Delivery Guard shield next to Attach opens a panel with examples, limits and draft-safe Copy or Insert. It never sends a message.
- Fixed Guard receipt placement across history pages and mirrored image and Git controls in Hebrew.
- Open working folder shows the current conversation’s working folder in Windows File Explorer.
- Conversations you name or pin are kept in history and can be found without sending a message. This also applies to existing saved names.
- Git Changes displays untracked text inline and keeps the most recent file and diff selection.
- Save a Copy, project Copy and confirmed Move accept absolute Windows drive paths, including spaces and Hebrew.

## [0.1.5-win.8] - 2026-12-15

Still based on FreeHand v0.1.5. This release fixes scrollbar styling and layout.

### Fixed
- **Scrollbars.** Slim, arrow-free scrollbars now render throughout the app and its own windows, not just Settings. Windows contrast themes keep their native scrollbars.
- **What's new.** The details scrollbar sits against the window edge, with more space between the release list and its scrollbar.

## [0.1.5-win.7] - 2026-12-15

Still based on FreeHand v0.1.5. A small alignment release: the repository now lives in the `adadp` organization, the What's new window opened by an update is the full one, and scrollbars look the same everywhere.

### Changed
- **New home.** The repository moved from `saharben/freehand-windows` to [`adadp/freehand-windows`](https://github.com/adadp/freehand-windows). The README, the manuals, About, the installer notice and the update address point there; installed copies keep finding updates, because GitHub redirects the old address and the app's id (`io.github.saharben.freehand-windows`) is unchanged on purpose, so Windows still sees the update as the same app.
- **What's new after an update.** It is now the same window as **Help → What's new**: every release listed on the left, the newest selected, the same look. Before, it showed only the releases since your old version and no list.
- **Scrollbars.** Every scrollbar in the app and in its own windows (What's new, the manual, About, the update window) is now the thin, subtle one of the Settings navigation, with no arrow buttons, in every theme.
- Tests: the About, manual, updates, language and What's new window tests follow the new owner and the single window.

## [0.1.5-win.6] - 2026-12-12

Still based on FreeHand v0.1.5. A security hardening release: it makes the places where Freehand handles untrusted input stricter, and it corrects the security and update documentation. It adds no features.

### Security
- **MCP servers (remote).** A remote MCP server can no longer send your credentials somewhere else. Its message address and any redirect must stay on the origin (scheme, host and port) you configured, addresses with embedded user names or passwords are refused, and a connection that carries credentials must use HTTPS (plain HTTP is accepted only for a local address such as `localhost`). This applies to both the streamable HTTP and the older SSE transports. Error messages and the install log no longer repeat addresses, headers or secret values.
- **Adding an MCP server asks once and means it.** What is installed is exactly what the confirmation showed: if the details change after you reviewed them, the installation is refused and you review again. The registry entry that is used is the version that was shown.
- **Skill archives.** Importing a skill is stricter: names Windows treats specially (reserved device names, trailing dots or spaces, alternate data streams, short `~1` names, `.git`), entries that differ only in case or Unicode form, file and folder name conflicts, links and special entries, and an installed skill's folder that is a link or reparse point are all refused before anything is extracted. A preview expires, and if replacing an installed skill fails the original skill is kept.
- **Windows secrets.** Secrets stay in Windows Credential Manager. The plaintext file store on Windows now works only when a test explicitly asks for it (`FREEHAND_SECRET_STORE=file` together with `FREEHAND_TEST_FILE_SECRETS=1`); otherwise Freehand says so and tells you how to switch, and it never changes or deletes an existing `secrets.json`.
- **Updates.** The update metadata must describe exactly one installer with the expected name, a valid size and SHA-512; anything else is not offered. If a later check fails, an update that was offered earlier is no longer downloadable from the unchecked data.

### Changed
- **Release checks.** The build rejects a `latest.yml` or `SHA256SUMS.txt` that is not exactly what we publish, and a production release can only run from the default branch (the daily upstream watcher still works).
- **Documentation.** The README, the Freehand Guide (English and Hebrew), SECURITY.md, the installer's unofficial-build notice and the release notes now say plainly that installers and updates are unsigned (checksums prove integrity, not who published), that agent commands run with your account's rights and are not sandboxed, how automatic updates behave, and that private vulnerability reporting is open.
- Tests: MCP origin, redirect and credential tests against local servers, the MCP preview binding and redaction, skill archive and replacement tests, the updater metadata and state tests, and `scripts/verify-release.test.js` (now part of the build's script tests).

## [0.1.5-win.5] - 2026-12-12

Still based on FreeHand v0.1.5. One small change to the app (the update check now runs every hour), and otherwise a behind-the-scenes release about how the Windows build is prepared, checked and published.

### Changed
- **Updates are looked for every hour while Freehand is open** (it was every four hours), so a new version shows up without restarting the app. The first quiet check is still 15 seconds after the start, and the computer waking from sleep also checks if the last check is an hour old. The checks follow the **automatic checks** switch, never overlap a check or a download, stop for good once an update is downloaded and waiting (the **Restart to update** notice is shown once, not repeatedly), say nothing when offline and try again at the next hour, and their timers do not keep the app running. An update that is already offered (with automatic downloads off) stays on screen through later checks. The interval is a constant in `overlay/desktop/windows/updater.js` (`EVERY_MS`) that tests override.
- **Source preparation.** The files the port adds now live in `overlay/` and a single, smaller integration patch changes upstream's own files. `scripts/prepare-source.js` applies both strictly, and refuses unsafe overlay paths before copying anything: paths outside the checkout, symlinks, `.git` and 8.3 short names such as `GIT~1`, Windows device names (`CON`, `NUL`, `CONIN$`, `COM¹` and the rest, also with spaces before the extension), and names that differ from another only in case. Apart from the update check above, the prepared source is identical to the previous build's (win.4's tree was `888b1e1b2cf321c2d4785a171c6393a429a54b44` for upstream v0.1.5; this release's is `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`).
- **Checks before and during the build.** A quick Linux preflight runs first (release notes, source preparation, syntax checks, our own script tests). The Windows build then stops unless its own clone of the upstream tag and its prepared tree are exactly what the preflight saw.
- **Pinned build tools.** The Windows runner image, Node.js, uv, Python and PyInstaller are pinned to exact versions, and their versions are printed in the log.
- **Publishing.** A release is created as a draft, every uploaded file's name, size and SHA-256 are checked against the built files, and only then is it published and marked Latest. A failed run reports what GitHub confirms about the release instead of guessing, and an existing release or Git tag is never overwritten.
- **Upstream watcher.** A failed release lookup now stops the run instead of reading as "no releases"; a leftover draft release stops the daily check and opens (or updates) one tracking issue instead of failing silently.
- Tests: the hourly check in `tests/desktop_update_window_windows.js` (fake timers: the interval, the switch, no overlap, a downloaded update stopping the checks, silent failures, sleep), `scripts/prepare-source.test.js`, `source-identity.test.js`, `publish-release.test.js` and `report-draft-issue.test.js` (with a fake `gh`), and more cases in `next-version.test.js`.

## [0.1.5-win.4] - 2026-12-11

Still based on FreeHand v0.1.5.

### Added
- **Startup options.** **Settings → General → Startup** has two switches, both off by default and kept for the next start: **Start Freehand maximized** and **Start Freehand in full screen**. They cannot both apply: turning one on turns the other off, and if a hand-edited `state.json` has both, full screen wins. The window is still created hidden in the theme's colour and shown once its page has drawn, already maximized or in full screen, so nothing flashes. F11 leaves full screen.
- **What's new window**, modelled on the What's new dialog of ADADP CAB. It opens by itself on the first launch after an update (a moment after the window is up) and from **Help → What's new** (and Settings → About → What's new). It is designed like About and the update window: themed, right to left in Hebrew, no flash, with no Close button (Esc and the title bar close it).
  - For every release since the version you came from it lists two sections: **the original Freehand's changes** (microsoft/FreeHand's release notes, shown with the first release based on each upstream version) and **this Windows build's changes**: added, changed, fixed. From the menu it lists every release. The versions are in a column beside the notes, as in CAB.
  - The notes are `whatsnew/releases.json` in this repository, in English and Hebrew, copied into the app by the build; `scripts/check-whatsnew.js` fails the build if it does not match this changelog.
  - The footer checkbox **Show again on next launch** is off every time the window opens, as in CAB. Closing the window in any way records that this version's notes were seen, so they come up once; ticking the box first makes them come up again at the next launch.
  - An install that has no record of the version it came from (0.1.5-win.3 kept none) is taken to come from 0.1.5-win.3; a new install shows nothing.

### Changed
- **The window's place is kept better.** The saved place is checked against the screens that are connected (a window left on an unplugged screen opens on the main one, and a size larger than the screen is cut down), and what is remembered when you close the window is where it was as an ordinary window, so un-maximizing or leaving full screen brings it back where you had it.
- **The Freehand Guide** (English and Hebrew) now covers the update settings, window and notice, the model picker, About, the startup options and What's new.
- Tests: `tests/desktop_startup_windows.js` and `tests/desktop_whatsnew_windows.js` (the two options and their exclusion, the saved place, when What's new shows and what the box does, the window, the notes in both languages) and `scripts/check-whatsnew.test.js`. The installer smoke test pictures the two new switches, What's new in Hebrew and English, and starts the app maximized and in full screen (with a recorded earlier version, so What's new opens on its own).

## [0.1.5-win.3] - 2026-12-11

Still based on FreeHand v0.1.5.

### Added
- **Updates the way desktop apps do them.** Freehand checks for a new release quietly when it starts and every four hours, downloads it in the background, and then shows a small notice above the sidebar's footer: **Update ready** with **Restart to update**. The update is installed (silently) when you click it, or when you quit Freehand. Nothing interrupts you with a message box.
  - **Settings → General → Updates** has two switches, both on by default and kept for the next start: **Automatically check for updates** and **Automatically download updates in the background**. With downloads off, the notice says **Update available** and offers **Download**.
  - **The update window.** **Help → Check for Updates…**, the tray's **Check for Updates…** and Settings' **Check for updates…** open a window designed like About, in the theme and in Hebrew right to left, with no flash. It shows checking, up to date, an update with its version and notes (**Download**, **Later**, **Release notes**), the download's progress, **Restart to update**, or what went wrong with **Try again** and **Open download page**. It replaces the system message boxes of the old flow, including the "install it manually" fallback.
  - The installer runs only when the local service is idle: it is stopped first (drafts are saved), because the installer has to replace it. If tasks are running, **Restart to update** says so and the update is kept; quitting then leaves it for next time.
  - Releases are found exactly as before (this repository's GitHub releases, `latest.yml`, the installer's SHA-512), so 0.1.5-win.2 and older builds get this release through their old flow.
- Tests: `tests/desktop_update_window_windows.js` (the switches and their defaults, the schedule, every state, install on restart or quit only when the service is idle, the update window, and that a win.2 build finds this release). The Hebrew smoke test pictures the update window in each state in English and Hebrew, the page's notice and the switches, and checks that turning a switch off is kept in `state.json`.

### Fixed
- **Hebrew: the model selector had no space between a model's icon and its name** (in the model list and in the composer's chip). The icon was caught by a left-to-right rule meant for code, so its margin fell on the wrong side. It now keeps its space in both directions; English is unchanged.

### Changed
- **About is wider (740 px) and has no Close button.** Every line fits without a word or two wrapping (the disclaimer is one sentence per line), in English and Hebrew; the window takes the height of what it shows. `Esc` and the title bar's close button close it.
- Hebrew disclaimer reworded so the two Latin names no longer run into each other across the line.

## [0.1.5-win.2] - 2026-12-11

Still based on FreeHand v0.1.5. This release is about the interface.

### Fixed
- **The Freehand Guide no longer flashes white in dark mode.** The manual window used to open white and turn dark a second later. It now opens hidden, with the theme's background colour, gets the theme, palette, language and direction in its address so they are set in `<head>` before the first paint (`desktop/windows/shared/boot.js`), and is shown on `ready-to-show`. The main window and the new About window open the same way, with the theme's background colour.

### Added
- **Right-to-left layout in Hebrew.** With Hebrew chosen, the whole page is laid out right to left (`<html dir="rtl" lang="he">`), and it changes at once when you switch language, without a reload. English is unchanged.
  - The stylesheets use logical properties (`margin-inline-start`, `inset-inline-end`, `border-inline-start`, `text-align: start`, …) instead of left and right, so one stylesheet serves both directions. A small `rtl.css` handles the rest: it mirrors the sidebar and the directional icons (chevrons, back, panel), the switches, the dropdown arrows and the narrow-screen sidebar.
  - Code, paths, terminals, diffs, Mermaid diagrams, keys and model names stay left to right. Chat messages and inputs follow their own text (`unicode-bidi: plaintext`), so an English reply is still laid out left to right.
  - `direction.js` sets the language and direction before the first paint, so the page does not jump.
- **Hebrew everywhere.** Every visible string of the web interface and the desktop shell now has Hebrew, including the long explanations. That is 60 new dictionary entries (8 more revised), 102 Hebrew patterns for messages built from parts (counts, names, paths), and 32 new desktop-shell strings (the About window, updater errors, sound names). Names such as Freehand, MCP, GitHub, Git, gh, `SKILL.md` and model names stay in English, and paths and names inside a Hebrew sentence are isolated so they are not reversed. New test: `tests/web_hebrew_complete.js` fails if any string of the interface or the shell has no Hebrew.
- **Two themes: CAB Parchment and Omarchy (Tokyo Night)**, with the colours of the ADADP CAB application. They are in Settings → **Appearance** → **Theme** (in Hebrew: קלף CAB, Omarchy (לילה בטוקיו)) and colour the page, the dropdowns and their options, Settings, the Guide with its Mermaid diagrams, and About. Each window opens with the theme's own background colour.
- **About Freehand is a window of its own**, designed like the Guide instead of a native message box: the version, the upstream version and commit, the unofficial-build note, the copyright (ADADP AI LTD) and links to the repository, the licence and the third-party notices. It follows the theme, opens with no flash, is in Hebrew and right to left when the language is Hebrew, and closes with `Esc` or **Close**.

### Changed
- Settings → **Appearance** → **Theme** is a dropdown (System, Light, Dark, CAB Parchment, Omarchy).
- CI: the Hebrew smoke test also checks that the page is right to left with code left to right, that the Guide opens dark, and that About opens in Hebrew and closes with Esc and Close, and it pictures Settings, both new themes and About in Hebrew and English. `tests/desktop_themes_windows.js` checks the themes, the no-flash window options and that no physical left/right is left in the stylesheets.

## [0.1.5-win.1] - 2026-12-10

### Changed
- **Based on FreeHand v0.1.5** (microsoft/FreeHand, a pre-release): a last-resort context compaction when automatic summaries are off, terminal control sequences removed from what the terminal interface shows, mouse copy in the terminal keeps the text as written, `~/.freehand` (`FREEHAND_HOME`) kept private (0700), persistent MCP servers restarted after a crash and reporting socket errors as messages, undo of a case-only rename and a stale snapshot `index.lock` fixed.
- The Windows patch is ported to it. Two conflicts, both resolved by hand:
  - `mcp.py`: the TCP loopback broker address (`tcp:127.0.0.1:<port>:<secret>`) is kept in upstream's rewritten `_sock_call`, with upstream's timeout check and its wrapping of timeouts and socket errors as `McpError`. The hidden launch, the `npx.cmd` lookup and `${secret:}`/`${gh:token}` handling are unchanged; the restarted persistent server is started by the same hidden launch. (The persistent proxy itself stays POSIX-only: it needs a Unix socket.)
  - `snapshots.py`: the lock shim (`fcntl` on POSIX, `msvcrt` on Windows) and the hidden `git` launch are kept in the new `_git`/`_locked`, which now also clear a stale `index.lock` when the lock is held.
- `~/.freehand` 0700 (#412): upstream asks `os.getuid()`, which Windows does not have, so every start would have failed. On Windows the check is skipped (the folder is private by its ACL).
- Hebrew: the new compaction note ("Context compacted: … → ~… tokens", and "Context nearly full, compacted as a fallback: …") has Hebrew (and Chinese) patterns.

## [0.1.4-win.3] - 2026-12-09

### Fixed
- **ACP, the rest of it.** Running upstream's own ACP tests on Windows found three real bugs, now fixed, and four assumptions in the tests:
  - A client that stops reading stdout held the agent open: the blocking write could not time out. A helper thread now does the write and the writer gives up after `STALL_S`, as on POSIX, so the agent ends and nothing waits for room.
  - The tests' process checks used `os.kill(pid, 0)`, which on Windows ends the process (or fails with WinError 87), and Git Bash's `$$` is not a Windows pid. They use `tests/pidutil.py` and `/proc/$$/winpid`.
  - The tests compared `pwd` (an MSYS path, `/c/Users/...`) with a Windows path; they use `pwd -W`. The "prompt taken first" test imported `fcntl` directly; it uses the same lock shim as the product. The broker has no private socket folder on Windows (it listens on 127.0.0.1 with a secret), and the marker-path check used `/` where Windows has `\`.
- CI runs upstream's `test_acp.py` and `test_acp_mcp.py` as required tests on the Windows runner.

## [0.1.4-win.2] - 2026-12-09

### Added
- **ACP on Windows.** `freehand acp` runs: a daemon thread reads stdin (Windows pipes cannot be polled with `select()`), writes are blocking, and the POSIX path is unchanged. The session MCP broker (`acp_mcp.py`) uses a loopback port with a per-session secret instead of a Unix socket, because Python on Windows has no `AF_UNIX`. The "not available" message of 0.1.4-win.1 is gone.
  - Tests: `tests/test_windows_acp.py` starts `freehand acp` through real pipes with no console window, does initialize, a new session and one prompt; CI also runs `scripts/smoke-acp.js` against the installed `freehand.exe`, and upstream's `test_acp.py` and `test_acp_mcp.py` for information.
- **Hebrew, more complete.**
  - The application menu (File, Edit, View, Window, Help, with Freehand Manual, Check for Updates… and About Freehand), the tray menu, the update and recovery dialogs and the About window follow the page's language and are rebuilt when it changes (`desktop/windows/language.js`; the page reports its language with `freehandDesktop.setLanguage`).
  - 138 more interface strings that had no Hebrew entry (messages, git and project dialogs, settings hints), and the desktop shell's own words.
  - **Hebrew manual:** `docs/FREEHAND-MANUAL.he.md`. The viewer opens it when the language is Hebrew (English otherwise or if the file is missing) and lays it out right to left in its own window only, with code blocks and diagrams left to right.
  - The About window is translated; it is a native dialog, so it is not laid out right to left.
- The manual (English and Hebrew) and this changelog cover ACP and the Hebrew additions.

## [0.1.4-win.1] - 2026-12-09

### Changed
- **Based on FreeHand v0.1.4** (microsoft/FreeHand). Upstream's changes: the browser interface no longer keeps its token in a cookie (#289), ACP sessions (#228), MCP workers started from the desktop app's bundled CLI (#348), better math in chat, stepping between images in the preview, undo and rewind that keep your own edits, and model fixes.
- The Windows patch is ported to v0.1.4: the MCP stdio launcher still resolves `npx` and starts hidden, `${secret:...}` and `${gh:token}` still work in arguments, and the session MCP workers (`acp_mcp.py`) start hidden in their own process group and are stopped with `taskkill /T`.
- `freehand acp` did not run on Windows in this release (it waits on the stdin pipe with `select()`); it said so and exited. Fixed in 0.1.4-win.2.
- The new undo/rewind merge and blob reads start `git` without a console window; the hidden-console test caught both.
- Hebrew strings for the new image preview buttons. The manual now describes v0.1.4.

## [0.1.3-win.4] - 2026-12-09

### Added
- **Help → Freehand Manual** (`F1`) and **Settings → Freehand Manual** (after About): the manual, [`docs/FREEHAND-MANUAL.md`](docs/FREEHAND-MANUAL.md), in a window of its own.
  - Works offline: marked, DOMPurify and Mermaid are bundled (`vendor/manual/`, checked by the build against `SHA256SUMS`, licenses included). Nothing is loaded from the network.
  - Sanitizes HTML, opens web links in the default browser, scrolls `#` links and the Contents list, draws tables, code and Mermaid diagrams, and follows the app's light or dark theme.
  - The Markdown pipeline follows the viewer of `saharben/adadp-kanban-roadmap` (Copyright (c) 2026 ADADP AI LTD).
- **Hebrew (עברית)** in Settings → Appearance → Language, through a table keyed by the English text (`i18n-he.js`), like the Chinese one. No right-to-left layout, and the desktop menu bar stays in English.
- Tests: `tests/desktop_manual_windows.js` (menu item, Settings entry, links, offline viewer, and the manual drawn in Electron with all its diagrams) and `tests/web_hebrew.js` (coverage of the table, names kept in English, switching language). CI: the installer smoke test opens the manual through Settings.

## [0.1.3-win.3] - 2026-12-09

### Fixed
- **Settings → Skills → Import… loaded a .zip as text.**
  - Cause: Import… read whatever file was picked with `file.text()` and put it in the "Write a skill" editor. Its name came from the file name with only `.md` removed, so a .zip showed up as `PK…` garbage named `android-kotlin-skill.zip`.
  - A .zip, detected by its name or by its `PK` start, now goes to the skill installer, which shows the preview before anything is installed.
  - Any other file that is not UTF-8 text is refused with a message.
  - The name comes from the SKILL.md front matter; otherwise it is a slug of the file name without its extensions.
  - The picker offers Markdown files only.
- The empty-state text now mentions **Install…** for a .zip or a GitHub repository.

### Added
- **CI:** the installer smoke test drives Settings → Skills in the installed app through the DevTools protocol. It clicks **Import…** and **Install… → Choose a .zip…**, answers the file chooser with `tests/fixtures/android-kotlin-skill.zip`, and checks that the skill is installed whole.

## [0.1.3-win.2] - 2026-12-09

### Added
- **Minimize to tray on close**, on by default (Settings → General):
  - Closing the window hides Freehand to a notification-area icon, with the tooltip "Freehand (Unofficial Windows)".
  - Click the icon to show the window. Its menu has Show Freehand, Check for Updates… and Quit.
  - The first time the window is hidden, a one-time notification says Freehand is still running in the tray.
  - These still quit: Quit, File → Quit, Ctrl+Q, Windows shutting down, and an update's restart and install.
  - Starting Freehand again shows the hidden window.
- **Help → About Freehand:**
  - the build's version and the upstream version, tag and commit
  - the unofficial-build notice
  - the repository link
  - the license and third-party notices
- **Settings → GitHub:**
  - detects gh and Git for Windows, with their versions, and installs either with winget after confirmation
  - signs in with `gh auth login --web` (the one-time code is shown and the browser opens)
  - shows the account, and offers `gh auth setup-git` and sign out
  - a switch adds GitHub's MCP server, whose token comes from `gh auth token` each time it's called and is never stored by Freehand
- **Settings → MCP servers → Add from registry / repo:**
  - searches the official MCP Registry, or takes a GitHub repository URL (a registry match first, otherwise a guess from its files)
  - adds npm (`npx`), PyPI (`uvx`), OCI (`docker`) and remote (`streamable-http`, `sse`) servers
  - shows the exact command and every setting before anything runs
  - saves secrets in Windows Credential Manager
  - test-connects the server by listing its tools
  - offers winget installs of Node.js, uv and Docker
- **Settings → Skills → Install…:**
  - installs skills from a GitHub repository, a folder in one, or a .zip
  - previews the skills and checks their front matter
  - installs each skill's whole folder
  - refuses archives with path traversal or links
- **MCP config references:**
  - `${secret:NAME}` (Credential Manager) and `${gh:token}` are resolved when a server starts, and never written to `config.json`
  - the MCP client speaks the older HTTP+SSE transport (`"transport": "sse"`)
- **CI:** the installer smoke test watches two ordinary app starts and fails if a console window appears.

### Fixed
- **A cmd window could flash when the app started.**
  - The server launcher now starts with no console at all (`DETACHED_PROCESS`).
  - The background server hides any console it's given.
- **The new-session model picker listed the same models twice** ("ChatGPT" and "OpenAI").
  - Cause: a keyless legacy OpenAI connection falls back to the ChatGPT sign-in.
  - A connection that matches the default one's service, credentials and models is no longer shown as a group.
- **Dropdown lists in Settings were unreadable in the dark theme** (light text on Windows' white list). Their options now get the theme's colours.
- **Removing a skill** now deletes its whole folder (after confirmation), not just `SKILL.md`.

## [0.1.3-win.1] - 2026-12-09

### Added
- First native Windows x64 build of FreeHand v0.1.3: the CLI, the background server and the desktop app, without WSL, updating from this repository's releases.
