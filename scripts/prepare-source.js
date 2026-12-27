#!/usr/bin/env node
// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// Prepares a clean microsoft/FreeHand checkout for the Windows build:
//   1. copies overlay/ (the files the port adds; upstream has none of them) into the checkout, refusing to overwrite
//      any path that already exists there, and rejecting symlinks, any path that would land outside it, names that
//      Windows or Git treat specially (reserved device names, 8.3 short names such as GIT~1), and paths that differ
//      from another path only in case (full Unicode case folding);
//   2. applies the integration patch (the port's edits to upstream's own files) strictly: git apply --check, then
//      git apply, with no --reject, no --3way and no whitespace relaxation.
// Every overlay check runs before any file is copied. Any failure stops it with a message that names the patch or
// overlay, the path and git's own error. It needs a clean, disposable upstream checkout: a failure after copying began
// may leave the checkout partly prepared, and it is never cleaned up or reused automatically.
//
//   node scripts/prepare-source.js --src <checkout> [--patch <file>] [--overlay <dir> | --no-overlay] [--tree-digest]
// The defaults are this repository's patches/freehand-windows-integration.patch and overlay/.
//
// --tree-digest prints the git tree ID of the prepared checkout (all files, upstream's modes kept) without touching its
// index, so two preparations can be compared. Built-in modules only.
"use strict";
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

class PrepError extends Error {}

// A relative overlay path, checked as text: no absolute paths, drive letters, empty, "." or ".." segments.
// Each segment must also be a name that Windows stores unchanged (see checkPortableName). The same rules apply on Linux
// and on Windows, so the Linux preflight rejects a bad overlay before a Windows runner starts.
function checkRelPath(rel) {
  if (typeof rel !== "string" || !rel) throw new PrepError("overlay: empty path");
  if (path.isAbsolute(rel) || path.win32.isAbsolute(rel) || /^[A-Za-z]:/.test(rel)) throw new PrepError("overlay: absolute path " + JSON.stringify(rel));
  const parts = rel.split(/[\\/]/);
  for (const part of parts) {
    if (part === "" || part === "." || part === "..") throw new PrepError("overlay: path traversal in " + JSON.stringify(rel));
    checkPortableName(part, rel);
  }
  return parts;
}

// Windows reserved device names, including the console handles (CONIN$, CONOUT$, CLOCK$) and COM/LPT with superscript
// digits. A name is reserved when its base (everything before the first period, with trailing spaces and periods
// removed, because Windows ignores them) is one of these, so NUL, NUL.txt, com1.log and "con .txt" are all refused.
const RESERVED_NAME = /^(?:con|prn|aux|nul|conin\$|conout\$|clock\$|com[1-9\u00b9\u00b2\u00b3]|lpt[1-9\u00b9\u00b2\u00b3])$/i;

// The case-insensitive identity of a path or name: Unicode normalization (NFC) plus full case folding, so characters
// whose upper-case forms match (for example s and U+017F, i and U+0131) collide as they do on Windows.
function fold(text) { return text.normalize("NFC").toUpperCase().toLowerCase(); }

// One path segment, refused if Windows would treat it specially or could not store it:
//   .git in any case (Git metadata; Windows also ignores case and trailing dots and spaces, which are refused below),
//   8.3 short names: any "~" followed by a digit (GIT~1 and .GIT~1 can alias .git on NTFS; the overlay never needs one),
//   reserved device names, characters Windows forbids (< > : " | ? * and control characters; ":" also starts an
//   alternate data stream), and names ending in a space or a period (Windows strips those).
function checkPortableName(part, rel) {
  const where = JSON.stringify(part) + " in " + JSON.stringify(rel);
  if (fold(part) === ".git") throw new PrepError("overlay: " + where + " is Git metadata (.git)");
  if (/~[0-9]/.test(part)) throw new PrepError("overlay: " + where + " looks like a Windows 8.3 short name (~ followed by a digit), which can alias another file or .git");
  if (RESERVED_NAME.test(part.split(".")[0].replace(/[ .]+$/, ""))) throw new PrepError("overlay: " + where + " is a Windows reserved device name");
  if (/[<>:"|?*\u0000-\u001f]/.test(part)) {
    throw new PrepError("overlay: " + where + (part.includes(":") ? " uses Windows alternate data stream syntax or another" : " has a") + " character Windows does not allow in file names");
  }
  if (/[ .]$/.test(part)) throw new PrepError("overlay: " + where + " ends in a space or a period, which Windows strips");
}

// Every path in the checkout (files, folders, symlinks), keyed by its case-folded form (see fold), so an overlay path
// that differs from an upstream path only in case is caught on Linux too. The checkout's own .git folder is not listed.
function indexCheckout(srcRoot) {
  const index = new Map();
  (function walk(dir, relParts) {
    for (const name of fs.readdirSync(dir)) {
      if (!relParts.length && name === ".git") continue;
      const parts = relParts.concat(name);
      const rel = parts.join("/");
      index.set(fold(rel), rel);
      if (fs.lstatSync(path.join(dir, name)).isDirectory()) walk(path.join(dir, name), parts);
    }
  })(srcRoot, []);
  return index;
}

// Case-insensitive collisions: two overlay paths (or folders) that differ only in case, and overlay paths that differ
// from an existing checkout path only in case. Exact collisions with the checkout are reported by destination().
function checkCaseCollisions(files, checkout) {
  const overlayPaths = new Map();   // case-folded overlay path or folder -> the spelling first seen
  for (const f of files) {
    const parts = f.rel.split("/");
    for (let i = 1; i <= parts.length; i++) {
      const p = parts.slice(0, i).join("/");
      const key = fold(p);
      const seen = overlayPaths.get(key);
      if (seen === undefined) overlayPaths.set(key, p);
      else if (seen !== p) throw new PrepError("overlay: " + p + " and " + seen + " differ only in case; Windows treats them as the same path");
      const up = checkout.get(key);
      if (up !== undefined && up !== p) throw new PrepError("overlay: " + p + " differs only in case from " + up + " in the checkout; Windows treats them as the same path");
    }
  }
}

// Every regular file under the overlay, as { rel, abs, mode }. Symlinks and other special files are refused.
function listOverlay(overlayDir) {
  const root = path.resolve(overlayDir);
  const st = fs.lstatSync(root, { throwIfNoEntry: false });
  if (!st || !st.isDirectory()) throw new PrepError("overlay: " + root + " is not a directory");
  const files = [];
  (function walk(dir, relParts) {
    for (const name of fs.readdirSync(dir).sort()) {
      const abs = path.join(dir, name);
      const rel = relParts.concat(name).join("/");
      const s = fs.lstatSync(abs);
      if (s.isSymbolicLink()) throw new PrepError("overlay: " + rel + " is a symlink; the overlay may only hold regular files");
      if (s.isDirectory()) walk(abs, relParts.concat(name));
      else if (s.isFile()) files.push({ rel, abs, mode: s.mode & 0o777 });
      else throw new PrepError("overlay: " + rel + " is not a regular file");
    }
  })(root, []);
  if (!files.length) throw new PrepError("overlay: " + root + " is empty");
  return files;
}

// Where an overlay file goes in the checkout. Fails if the path exists already (a collision with upstream), if it would
// leave the checkout, or if any folder on the way is a symlink (which could lead outside it).
function destination(srcRoot, rel) {
  const parts = checkRelPath(rel);
  const dest = path.resolve(srcRoot, ...parts);
  const back = path.relative(srcRoot, dest);
  if (!back || back.startsWith("..") || path.isAbsolute(back)) throw new PrepError("overlay: " + rel + " resolves outside " + srcRoot);
  let cur = srcRoot;
  for (let i = 0; i < parts.length; i++) {
    cur = path.join(cur, parts[i]);
    const s = fs.lstatSync(cur, { throwIfNoEntry: false });
    if (!s) break;
    if (s.isSymbolicLink()) throw new PrepError("overlay: " + rel + " goes through the symlink " + path.relative(srcRoot, cur) + " in the checkout");
    if (i === parts.length - 1) throw new PrepError("overlay: " + rel + " already exists in the checkout; the overlay never overwrites upstream files");
    if (!s.isDirectory()) throw new PrepError("overlay: " + rel + " needs " + path.relative(srcRoot, cur) + " to be a folder, but it is a file in the checkout");
  }
  return dest;
}

function copyOverlay(srcRoot, overlayDir, log) {
  const files = listOverlay(overlayDir);                                          // symlinks and special files refused
  for (const f of files) checkRelPath(f.rel);                                      // unsafe or Windows-incompatible names
  checkCaseCollisions(files, indexCheckout(srcRoot));                              // paths that differ only in case
  const plan = files.map((f) => ({ ...f, dest: destination(srcRoot, f.rel) }));   // check everything before writing
  for (const f of plan) {
    fs.mkdirSync(path.dirname(f.dest), { recursive: true });
    fs.copyFileSync(f.abs, f.dest, fs.constants.COPYFILE_EXCL);   // bytes as they are: line endings untouched
    if (process.platform !== "win32") fs.chmodSync(f.dest, f.mode);
  }
  log("overlay: copied " + plan.length + " files from " + path.resolve(overlayDir));
  return plan.length;
}

function git(cwd, args, env) {
  const r = spawnSync("git", ["-c", "core.autocrlf=false", "-c", "core.safecrlf=false", ...args], { cwd, encoding: "utf8", env: { ...process.env, ...env } });
  if (r.error) throw new PrepError("git " + args[0] + " could not run: " + r.error.message);
  return r;
}

// The upstream paths git names in its error output ("error: patch failed: a/b.py:12", "error: a/b.py: No such file ...").
function failedPaths(stderr) {
  const out = new Set();
  for (const m of stderr.matchAll(/^error: patch failed: (.+):\d+$/gm)) out.add(m[1].trim());
  for (const m of stderr.matchAll(/^error: (.+?): (?:patch does not apply|No such file|already exists|does not exist|does not match index)/gm)) out.add(m[1].trim());
  return [...out];
}

function applyPatch(srcRoot, patch, log) {
  const patchAbs = path.resolve(patch);
  if (!fs.existsSync(patchAbs) || !fs.statSync(patchAbs).isFile()) throw new PrepError("patch: " + patchAbs + " not found");
  for (const step of [["apply", "--check", "--verbose", patchAbs], ["apply", "--verbose", patchAbs]]) {
    const r = git(srcRoot, step);
    if (r.stdout) log(r.stdout.trimEnd());
    if (r.status !== 0) {
      const paths = failedPaths(r.stderr || "");
      throw new PrepError("patch: " + path.basename(patchAbs) + " does not apply cleanly (git " + step.slice(0, 2).join(" ") + ", exit " + r.status + ")" +
        (paths.length ? "\n  failed path(s): " + paths.join(", ") : "") + "\n  patch: " + patchAbs + "\n  git said:\n" + (r.stderr || "").trimEnd().replace(/^/gm, "    "));
    }
    if (r.stderr) log(r.stderr.trimEnd());
  }
  log("patch: applied " + path.basename(patchAbs));
}

// The tree ID of the checkout as it is now, through a throwaway index seeded from HEAD so upstream's file modes are kept
// on Windows too (core.filemode=false there). Files .gitignore excludes are not counted.
function treeDigest(srcRoot) {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), "prep-index-"));
  try {
    const env = { GIT_INDEX_FILE: path.join(tmp, "index") };
    for (const args of [["read-tree", "HEAD"], ["add", "-A"], ["write-tree"]]) {
      const r = git(srcRoot, args, env);
      if (r.status !== 0) throw new PrepError("tree digest: git " + args.join(" ") + " failed: " + (r.stderr || "").trim());
      if (args[0] === "write-tree") return r.stdout.trim();
    }
  } finally { fs.rmSync(tmp, { recursive: true, force: true }); }
}

function prepare({ src, patch, overlay, log = console.log }) {
  const srcRoot = fs.realpathSync(path.resolve(src));
  if (!fs.statSync(srcRoot).isDirectory()) throw new PrepError("src: " + srcRoot + " is not a directory");
  if (!patch) throw new PrepError("patch: none given");
  let copied = 0;
  if (overlay) copied = copyOverlay(srcRoot, overlay, log);
  applyPatch(srcRoot, patch, log);
  return { srcRoot, copied };
}

function parseArgs(argv) {
  const opts = { overlay: null, noOverlay: false, digest: false };
  for (let i = 0; i < argv.length; i++) {
    const a = argv[i];
    if (a === "--src" || a === "--patch" || a === "--overlay") {
      if (i + 1 >= argv.length) throw new PrepError(a + " needs a value");
      opts[a.slice(2)] = argv[++i];
    } else if (a === "--no-overlay") opts.noOverlay = true;
    else if (a === "--tree-digest") opts.digest = true;
    else throw new PrepError("unknown argument " + a);
  }
  if (!opts.src) throw new PrepError("usage: prepare-source.js --src <checkout> [--patch <file>] [--overlay <dir> | --no-overlay] [--tree-digest]");
  if (!opts.patch) opts.patch = path.join(__dirname, "..", "patches", "freehand-windows-integration.patch");
  if (opts.noOverlay && opts.overlay) throw new PrepError("--overlay and --no-overlay together");
  if (!opts.noOverlay && !opts.overlay) opts.overlay = path.join(__dirname, "..", "overlay");
  if (opts.noOverlay) opts.overlay = null;
  return opts;
}

if (require.main === module) {
  try {
    const opts = parseArgs(process.argv.slice(2));
    const { srcRoot } = prepare(opts);
    if (opts.digest) console.log("prepared-tree " + treeDigest(srcRoot));
    console.log("prepare-source: OK");
  } catch (e) {
    console.error("prepare-source: FAILED\n" + (e instanceof PrepError ? e.message : e.stack || String(e)));
    console.error("The checkout may be partly prepared (for example, overlay files copied before the patch failed). " +
      "Do not build or reuse it: discard it and start again from a fresh, clean upstream checkout.");
    process.exit(1);
  }
}

module.exports = { fold, prepare, listOverlay, checkCaseCollisions, destination, checkRelPath, checkPortableName, applyPatch, treeDigest, failedPaths, PrepError };
