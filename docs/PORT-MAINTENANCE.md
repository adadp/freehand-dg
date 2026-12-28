# Port maintenance

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD -->

## Layout

- `overlay/`: the files the Windows port adds to FreeHand, at their upstream-relative paths. Edit them like ordinary files. `.gitattributes` marks them `-text`, so git never changes their line endings.
- `patches/freehand-windows-integration.patch`: the port's edits to upstream's own files (65 upstream files on v0.2.0). It is one patch, applied strictly.
- `scripts/prepare-source.js`: run on a clean, disposable upstream checkout. It copies the overlay, then runs `git apply --check` and `git apply`, with no `--reject`, `--3way` or whitespace relaxation. Any failure names the patch or file and quotes git. `--tree-digest` prints the prepared tree's git ID.

### Overlay restrictions

Before it copies anything, preparation checks every overlay file and stops at the first problem. The same rules apply on Linux and on Windows, so the Linux preflight catches a bad overlay before a Windows runner starts. It refuses:

- absolute paths, drive letters, and empty, `.` or `..` path segments;
- symlinks and anything that is not a regular file, in the overlay;
- a path that goes through a symlink in the checkout, or that already exists there (the overlay never overwrites upstream files);
- a `.git` path segment in any letter case;
- Windows reserved device names, also with an extension (`NUL`, `con.py`, `COM1.log`);
- characters Windows does not allow in file names (`< > : " | ? *` and control characters), which also covers alternate data stream syntax (`file.txt:stream`);
- path segments that end in a space or a period;
- paths that differ only in letter case, either from another overlay path or from a path already in the checkout.

### If preparation fails

Preparation needs a clean, disposable upstream checkout: a fresh clone of the upstream tag, used for one build. The overlay is copied before the patch is applied, so a failed preparation can leave the checkout partly prepared. Nothing is rolled back, and a checkout you supplied is never deleted. Do not build from or reuse such a checkout: discard it and start again from a fresh one.

The build pipeline stops when preparation fails. `Build-FreehandWindows.ps1` throws on a non-zero exit from `prepare-source.js`, and the workflow stops at that step. The build script also deletes and re-clones its own `FreeHand-<tag>` checkout on every run.

```sh
git -c core.autocrlf=false clone --depth 1 --branch v0.2.0 https://github.com/microsoft/FreeHand.git up
node scripts/prepare-source.js --src up --tree-digest   # overlay/ and the integration patch by default
node --test scripts/prepare-source.test.js
```

`Build-FreehandWindows.ps1` calls it. `-Patch` still picks the patch, and `-Overlay ""` applies a self-contained patch on its own.

## Changing the port

- **New file:** add it under `overlay/`.
- **Edit to an upstream file:** change it in a prepared checkout, then regenerate the patch from that checkout's tracked changes. The overlay files are untracked there, so `git diff` leaves them out:
  `git -c core.autocrlf=false -c core.abbrev=7 diff --no-color --no-ext-diff --binary > patches/freehand-windows-integration.patch`
- **New upstream tag:** if the patch no longer applies, the error names the file and hunk. If upstream adds a file with the same path as an overlay file, preparation stops with a collision.

## Build checks and pins

Since 0.1.6-win.4 the mandatory **Delivery Guard offline tests** step runs `tests/test_delivery_guard.py` and `tests/test_delivery_guard_evidence.py`. Before that step, the build sets `FREEHAND_CHROME` to Microsoft Edge when Edge is installed, because the Windows runner has no Chrome; the three Delivery Guard browser checks that used to skip for missing Chrome then run in Edge. The smoke test checks the packaged evidence commands and the Evidence drawer files (English and Hebrew strings, the Hebrew tagline) after a clean install of `Freehand-DG-Windows-<version>-x64-Setup.exe`. The upgrade test installs the published 0.1.6-win.3 Setup (earlier file name), installs the renamed Setup over it, and repeats those packaged checks. The evidence engine is `overlay/src/freehand/delivery_guard_evidence.py`; the drawer is `overlay/src/freehand/web/evidence-drawer.js` and `.css`, loaded from `index.html` through the integration patch, with its server route `/api/delivery-evidence` in `server.py` (also through the patch).

`build.yml` runs a quick Linux **preflight** before the Windows build. The Windows build needs it and does not start without it.

- **Release notes:** the preflight runs `node scripts/check-whatsnew.js "$VERSION"` for the version being built, so missing or inconsistent What's new or CHANGELOG notes stop the build before any Windows runner starts. (A local `-win.0` build skips the per-version check.)
- **Source identity:** the preflight clones the upstream tag, records the upstream commit and, after `prepare-source.js`, the prepared tree's git ID (`node scripts/source-identity.js commit|tree --src <checkout>`), and passes both to the build job as outputs. The Windows build clones the tag again and stops with an error if the commit differs, right after the clone, and again if the prepared tree differs, right after preparation. Both happen before `uv sync` and `npm ci`. In CI the IDs are required (`-RequireIdentity`): missing, empty, malformed or different IDs fail the build. A standalone local build can leave them out, and then only prints them; an ID that is given must still be valid and match.
- **If the two differ:** the tag moved (upstream force-pushed it), or preparation behaves differently on Windows. Do not re-run until you know which; compare the `patch-apply.log` of the preflight and of the build.
- **Pins** (the versions the 0.1.5-win.4 release build resolved to; change them on purpose, not by accident): runner `windows-2025`, Node.js 22.23.5, uv 0.13.14, Python 3.12.10, PyInstaller 6.22.3, pyinstaller-hooks-contrib 2026.11. The build log lists the tool versions it used (`tool-versions.log`).

## Parity proof (v0.1.5, December 2026)

Before the switch, the old monolith (`patches/freehand-windows-native.patch`, still in git history) and the new preparation ran on two separate fresh clones of `v0.1.5` (commit `50ffa8842478ff61982d1b2b543fe8486412566c`):

```sh
(cd old && git -c core.autocrlf=false apply --check ../monolith.patch && git -c core.autocrlf=false apply ../monolith.patch)
node scripts/prepare-source.js --src new --overlay overlay --patch patches/freehand-windows-integration.patch --tree-digest
# in each tree:
git -c core.autocrlf=false add -A && git write-tree
git ls-files -s | sha256sum
find . -path ./.git -prune -o -type f -printf '%m %p\n' | sort | sha256sum
find . -path ./.git -prune -o -type f -print0 | sort -z | xargs -0 sha256sum | sha256sum
```

| Check | old (monolith) | new (overlay + integration patch) |
|---|---|---|
| `git write-tree` | `888b1e1b2cf321c2d4785a171c6393a429a54b44` | `888b1e1b2cf321c2d4785a171c6393a429a54b44` |
| `git ls-files -s` (modes, blobs, paths) | `d75e249c…db7e4c56` | `d75e249c…db7e4c56` |
| File modes and paths (390 files) | `5e81f345…7aa729f5` | `5e81f345…7aa729f5` |
| File contents | `6cf2b2fb…6649a668` | `6cf2b2fb…6649a668` |

`--tree-digest` also printed `888b1e1b…a54b44`. That proof is of the switch itself and of v0.1.5 as of 0.1.5-win.4. 0.1.5-win.5 changes `overlay/desktop/windows/updater.js` (the hourly update check) and adds one hunk to `desktop/main.js` in the integration patch (sleep/wake), so its prepared tree is `224c7233e83fccd2e5c8cba729d4aeeca6dc6895`; the old monolith is no longer a comparison for it. The tree is not recorded anywhere that must be updated: the preflight computes it and the Windows build must reproduce it. The integration patch is byte for byte the monolith's 37 sections for existing files. The 60 overlay files were copied from a tree with the monolith applied.

## Releases: drafts, failures and tags

**Public GitHub release notes language policy (all releases):** Do not include Hebrew-language text, Hebrew headings, or quoted Hebrew-script labels in the public release description. Describe Hebrew localization in English; other localized release-note sections may remain. Hebrew remains supported in the application, localized manuals, changelogs, and What's New history. For every manual or automated publication, validate the complete public notes with `node scripts/check-public-release-notes.js <notes-file>` before creating the draft and verify the published body afterward. The normal publisher enforces this before it creates a release.

`scripts/publish-release.sh` creates the release as a draft, verifies every uploaded file, then publishes it. It never overwrites, deletes or moves a release or a Git tag.

- **Unresolved draft.** A draft is not a published release. `watch-upstream.yml` does not count it: an upstream version whose only release here is a draft stops the daily job with an error (and a warning when a published release exists too), and the job `report-draft` opens or updates one issue labelled `release-draft-needs-attention` (`scripts/report-draft-issue.sh`; it edits the open issue instead of opening a new one each day, and it does not close it: close it yourself once the draft is resolved). A draft with no tag, or a tag that is not `<upstream>-win.<n>`, cannot be tied to an upstream version, so it blocks every automatic build and every watcher check that has no published release of its own until you resolve it; a draft of another well-formed upstream version does not block. An automatic build (`release.yml`, or Build without an explicit version) stops with the draft's tag and URL instead of taking the next `win.<n>`. Inspect the draft, then publish it by hand or remove it yourself. Until then the tag stays taken. Build with an explicit version still works. The jobs that list releases have `contents: write` only because GitHub shows drafts to tokens with push access; they write nothing.
- **A failed run does not prove what GitHub did.** GitHub can publish while the runner loses the reply. After any failure past the point of creating the draft, the script asks GitHub for the release and reports one of: *unpublished draft* (confirmed), *published and Latest*, *published, but Latest differs or could not be verified*, *no release with that tag*, or *UNKNOWN* when GitHub cannot be asked. For UNKNOWN, open the releases page and the tag list and look. Do not delete a release only because a workflow failed.
- **Existing tag.** A Git tag can exist without a release. The script refuses it, because the release would attach to an old commit. A failed tag lookup also stops it; it is never read as "no tag". Find out why the tag exists (`git ls-remote --tags origin 'v<version>'`) before choosing a new version. After publishing, the script checks that the tag is the commit the run was started for.
- **Draft left behind.** After inspecting it, either finish it by hand (check each asset against `SHA256SUMS.txt`, publish it, mark it Latest) or remove it yourself, then run again.
- **Not yet proven on the real GitHub API.** The tests use a fake `gh` (`tests/fake-gh/gh`). To check the real API, use a disposable private repository you create for it (never this one):
  1. Make it with one commit and a published release `v0.0.1-win.1` marked Latest. Create a token for that repository only (`contents: write`).
  2. In a scratch folder, make four small dummy files named as the script expects for `0.0.2-win.1`: `Freehand-DG-Windows-0.0.2-win.1-x64-Setup.exe`, the same name with `.blockmap`, `latest.yml` and `SHA256SUMS.txt` (with the three checksums), plus `BUILD-INFO.txt` containing `upstream_commit=<any sha>`. Copy `CHANGELOG.md` next to them.
  3. Run `VERSION=0.0.2-win.1 UPSTREAM_TAG=v0.0.2 GITHUB_REPOSITORY=<owner>/<sandbox> GITHUB_SHA=<the sandbox's HEAD sha> GH_TOKEN=<token> bash <this repo>/scripts/publish-release.sh <folder>`. Expect: four `verified …` lines, `Published v0.0.2-win.1`, exit 0, the release Latest, and `git ls-remote --tags` showing `v0.0.2-win.1` at that sha.
  4. Run it again: it must refuse (`already exists`). Create a tag `v0.0.3-win.1` with no release and run for that version: it must refuse (`Git tag … already exists without a release`).
  5. Before publishing, check what a draft looks like to the API: create a draft by hand, then list releases with the write token (the draft is listed) and with a read-only token (it is not). That confirms the `contents: write` the listing jobs need.
  6. While a draft exists, `git ls-remote --tags` must not show its tag yet (GitHub creates the tag at publication).
  7. Delete the sandbox repository.

### Freehand DG managed Windows shortcuts

The installer keeps the existing app ID, executable, desktop preference directory, installer scope, and installation path. Legacy backend data stays intact; 0.2.0 changes the default backend home to `%USERPROFILE%\.freehand-dg` without automatic migration. The native shortcut integration is tied to the exact three electron-builder 26.18.0 templates; the beforePack hook checks their original/adjusted SHA-256 values and rejects drift or shared linked dependencies. The built-in shortcut writer is disabled. An in-place upgrade preserves absent shortcuts, moves only canonical legacy links targeting the installed executable without extra arguments, and leaves any occupied destination and custom link untouched. Finish launches the executable, not an arbitrary link. Uninstall checks both canonical names after successful file removal. Scope or directory changes are not supported by the migration: use the existing scope and path for upgrades. A downgrade using the old installer requires deliberate collision-safe rollback (backup first, use the new ownership-aware uninstaller, inspect both shortcut names, then install the previous version). Do not assume a previous installer is ownership-aware. Pinned taskbar behavior requires real Explorer acceptance; do not infer it from a link name or bytes alone.

### 0.2.0 edition qualification

The mandatory port test selection now includes native ConPTY, edition-specific home and connection tests, Delivery Guard shared-renewal and review-port regressions, the composer and alias browser cases (a browser is required), and desktop profile identity tests. The existing explicit-home packaged smoke remains separate from the default-home/shortcut acceptance; see [edition coexistence and upgrade acceptance](EDITION-ACCEPTANCE.md). Source results are not installed-product qualification. No release gate is closed by the preparation of this checklist.
