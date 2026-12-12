# Port maintenance

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD -->

## Layout

- `overlay/`: the files the Windows port adds to FreeHand, at their upstream-relative paths. Edit them like ordinary files. `.gitattributes` marks them `-text`, so git never changes their line endings.
- `patches/freehand-windows-integration.patch`: the port's edits to upstream's own files (37 files on v0.1.5). It is one patch, applied strictly.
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
git -c core.autocrlf=false clone --depth 1 --branch v0.1.5 https://github.com/microsoft/FreeHand.git up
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

`--tree-digest` also printed `888b1e1b…a54b44`. The integration patch is byte for byte the monolith's 37 sections for existing files. The 60 overlay files were copied from a tree with the monolith applied.
