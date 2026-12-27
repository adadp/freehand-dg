// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// node --test scripts/prepare-source.test.js
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const { prepare, destination, checkRelPath, checkCaseCollisions, fold, PrepError } = require("./prepare-source.js");

const created = [];   // every temporary directory a fixture made, removed after its test

const SCRIPT = path.join(__dirname, "prepare-source.js");

function git(cwd, ...args) {
  const r = spawnSync("git", ["-c", "core.autocrlf=false", ...args], { cwd, encoding: "utf8" });
  assert.strictEqual(r.status, 0, r.stderr);
  return r.stdout;
}

// A tiny "upstream" checkout with one tracked file, an overlay and a patch made against it
function fixture(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "prep-test-"));
  created.push(root);
  // Runs after the test whether it passed, failed or was skipped; removes only this fixture's own directory.
  t.after(() => {
    fs.rmSync(root, { recursive: true, force: true });
    created.splice(created.indexOf(root), 1);
  });
  const src = path.join(root, "src");
  fs.mkdirSync(path.join(src, "pkg"), { recursive: true });
  fs.writeFileSync(path.join(src, "pkg", "main.py"), "print('upstream')\n");
  git(src, "init", "-q");
  git(src, "add", "-A");
  git(src, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base");
  fs.writeFileSync(path.join(src, "pkg", "main.py"), "print('patched')\n");
  const patch = path.join(root, "good.patch");
  fs.writeFileSync(patch, git(src, "diff"));
  git(src, "checkout", "--", ".");
  const overlay = path.join(root, "overlay");
  fs.mkdirSync(path.join(overlay, "pkg", "win"), { recursive: true });
  fs.writeFileSync(path.join(overlay, "pkg", "win", "extra.py"), "X = 1\r\nY = 2\n");   // mixed endings stay as they are
  return { root, src, patch, overlay };
}

function run(args) {
  return spawnSync(process.execPath, [SCRIPT, ...args], { encoding: "utf8" });
}

test("a clean overlay and patch apply, bytes kept", (t) => {
  const f = fixture(t);
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch, "--tree-digest"]);
  assert.strictEqual(r.status, 0, r.stderr);
  assert.match(r.stdout, /prepared-tree [0-9a-f]{40}/);
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('patched')\n");
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "win", "extra.py"), "utf8"), "X = 1\r\nY = 2\n");
});

test("an overlay file that collides with an upstream path fails and names it", (t) => {
  const f = fixture(t);
  fs.writeFileSync(path.join(f.overlay, "pkg", "main.py"), "print('overlay')\n");
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /pkg\/main\.py already exists in the checkout/);
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('upstream')\n");
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied when one file collides");
});

test("path traversal is refused", (t) => {
  const f = fixture(t);
  for (const rel of ["../escape.py", "pkg/../../escape.py", "/etc/passwd", "C:/x.py", "pkg\\..\\..\\x.py", ""]) {
    assert.throws(() => checkRelPath(rel), PrepError, rel);
    assert.throws(() => destination(f.src, rel), PrepError, rel);
  }
});

test("symlinks are refused, in the overlay and on the way in the checkout", (t) => {
  const f = fixture(t);
  const outside = path.join(f.root, "outside");
  fs.mkdirSync(outside);
  try { fs.symlinkSync(outside, path.join(f.overlay, "linked"), "dir"); } catch (e) { t.skip("cannot create symlinks here: " + e.code); return; }
  let r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /linked is a symlink/);
  fs.unlinkSync(path.join(f.overlay, "linked"));
  // a symlinked folder in the checkout must not carry an overlay file outside it
  fs.symlinkSync(outside, path.join(f.src, "via"), "dir");
  fs.mkdirSync(path.join(f.overlay, "via"));
  fs.writeFileSync(path.join(f.overlay, "via", "x.py"), "x\n");
  r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /goes through the symlink via/);
  assert.deepStrictEqual(fs.readdirSync(outside), []);
});

test("a patch that does not apply fails, naming the patch, the path and git's error", (t) => {
  const f = fixture(t);
  const bad = path.join(f.root, "bad.patch");
  fs.writeFileSync(bad, fs.readFileSync(f.patch, "utf8").replace("-print('upstream')", "-print('something else')"));
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", bad]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /bad\.patch does not apply cleanly \(git apply --check/);
  assert.match(r.stderr, /failed path\(s\): pkg\/main\.py/);
  assert.match(r.stderr, /git said:[\s\S]*error: patch failed: pkg\/main\.py:1/);
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('upstream')\n");
});

test("whitespace damage is not tolerated", (t) => {
  const f = fixture(t);
  fs.writeFileSync(path.join(f.src, "pkg", "main.py"), "print('upstream')  \n");   // trailing spaces upstream
  assert.throws(() => prepare({ src: f.src, patch: f.patch, overlay: null, log: () => {} }), /does not apply cleanly/);
});

test("overlay names that Windows or Git treat specially are refused", (t) => {
  const bad = [
    ".git/config", "pkg/.GIT/x.py", "pkg/.Git",                       // Git metadata, any case
    "NUL", "pkg/nul.txt", "CON.py", "aux", "COM1.log", "lpt9", "com\u00b9.txt",  // reserved device names
    "pkg/a<b.py", "pkg/a>b.py", 'pkg/a"b.py', "pkg/a|b.py", "pkg/a?b.py", "pkg/a*b.py", "pkg/a\tb.py",
    "pkg/file.txt:stream", "pkg/C:",                                 // invalid characters, alternate data streams
    "pkg/name.", "pkg/name ", "pkg/folder./x.py", "pkg/.git.",       // trailing period or space
    "GIT~1/config", ".GIT~1/x.py", "pkg/git~1", "pkg/.git~2/x", "pkg/PROGRA~1.py", "pkg/a~9b.py",   // 8.3 short names
    "CONIN$", "conout$", "pkg/CLOCK$", "pkg/clock$.txt", "pkg/ConIn$.log",   // console and clock devices
    "pkg/com\u00b2.txt", "pkg/LPT\u00b3", "lpt\u00b9.log",                    // COM/LPT with superscript digits
    "pkg/con .txt", "pkg/NUL  .log", "pkg/aux .", "prn .tar.gz", "pkg/con. .txt",   // spaces or periods before the extension
  ];
  for (const rel of bad) assert.throws(() => checkRelPath(rel), PrepError, JSON.stringify(rel));
  for (const rel of ["pkg/main.py", "pkg/console.py", "pkg/null.py", "pkg/com0.txt", "pkg/.gitignore", "pkg/.github/x.yml", "pkg/a b.py", "pkg/com.py",
    "pkg/conin.py", "pkg/clock.py", "pkg/clock$x.py", "pkg/a~b.py", "pkg/~x.py", "pkg/console .txt", "pkg/com\u2074.txt"]) {
    assert.doesNotThrow(() => checkRelPath(rel), rel);
  }
});

test("an 8.3 short name, a console device or a spaced reserved name stops preparation before anything is copied", (t) => {
  for (const [name, message] of [["GIT~1", /8\.3 short name/], ["CONIN$", /reserved device name/], ["con .txt", /reserved device name/]]) {
    const f = fixture(t);
    fs.writeFileSync(path.join(f.overlay, "pkg", "win", name), "x\n");
    const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
    assert.notStrictEqual(r.status, 0, name);
    assert.match(r.stderr, message, name);
    assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win", "extra.py")), name + ": nothing is copied");
  }
});

test("an unsafe overlay name stops preparation before anything is copied", (t) => {
  const f = fixture(t);
  fs.writeFileSync(path.join(f.overlay, "pkg", "win", "NUL.txt"), "x\n");
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /"NUL\.txt".*reserved device name/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied when one name is refused");
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('upstream')\n");
});

test("a .git folder in the overlay is refused", (t) => {
  const f = fixture(t);
  fs.mkdirSync(path.join(f.overlay, ".git"));
  fs.writeFileSync(path.join(f.overlay, ".git", "config"), "[core]\n");
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /Git metadata/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");
});

test("overlay paths that differ only in case collide, with each other or with the checkout", (t) => {
  // NTFS normally cannot represent both names in one directory. Exercise the actual collision
  // detector with a portable inventory, and perform the filesystem preflight where both exist.
  assert.throws(() => checkCaseCollisions([{ rel: "pkg/win/extra.py" }, { rel: "pkg/win/Extra.py" }], new Map()), /differ only in case/);
  let f = fixture(t);
  fs.writeFileSync(path.join(f.overlay, "pkg", "win", "Extra.py"), "Z = 3\n");
  let r;
  if (fs.readdirSync(path.join(f.overlay, "pkg", "win")).filter(n => n.toLowerCase() === "extra.py").length === 2) {
    r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
    assert.notStrictEqual(r.status, 0);
    assert.match(r.stderr, /differ only in case/);
    assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");
  }

  f = fixture(t);
  fs.writeFileSync(path.join(f.overlay, "pkg", "MAIN.py"), "print('overlay')\n");
  r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /pkg\/MAIN\.py differs only in case from pkg\/main\.py in the checkout/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('upstream')\n");

  f = fixture(t);
  // Use an intermediate name so this is a real differently-cased directory on NTFS too.
  fs.renameSync(path.join(f.overlay, "pkg"), path.join(f.overlay, "case-temp"));
  fs.renameSync(path.join(f.overlay, "case-temp"), path.join(f.overlay, "PKG"));
  fs.writeFileSync(path.join(f.overlay, "PKG", "other.py"), "Q = 1\n");
  r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /PKG differs only in case from pkg in the checkout/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");
});

test("case folding is full Unicode folding, in the overlay and against the checkout", (t) => {
  assert.strictEqual(fold("s"), fold("\u017f"));                  // LATIN SMALL LETTER LONG S upper-cases to S
  assert.strictEqual(fold("I"), fold("\u0131"));                  // dotless i upper-cases to I
  assert.strictEqual(fold("k"), fold("\u212a"));                  // KELVIN SIGN
  assert.strictEqual(fold("\u00e9"), fold("e\u0301"));            // composed and decomposed
  assert.notStrictEqual(fold("a"), fold("b"));

  let f = fixture(t);   // overlay against overlay
  fs.writeFileSync(path.join(f.overlay, "pkg", "win", "s.py"), "A = 1\n");
  fs.writeFileSync(path.join(f.overlay, "pkg", "win", "\u017f.py"), "B = 2\n");
  let r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /differ only in case/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");

  f = fixture(t);       // a folder in the overlay against a folder in the overlay
  fs.mkdirSync(path.join(f.overlay, "pkg", "\u00e9"));
  fs.mkdirSync(path.join(f.overlay, "pkg", "e\u0301"));
  fs.writeFileSync(path.join(f.overlay, "pkg", "\u00e9", "a.py"), "A = 1\n");
  fs.writeFileSync(path.join(f.overlay, "pkg", "e\u0301", "b.py"), "B = 2\n");
  r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /differ only in case/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");

  f = fixture(t);       // overlay against the checkout
  fs.writeFileSync(path.join(f.overlay, "pkg", "ma\u0131n.py"), "print('overlay')\n");   // dotless i: MAIN.py on Windows
  r = run(["--src", f.src, "--overlay", f.overlay, "--patch", f.patch]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /pkg\/ma\u0131n\.py differs only in case from pkg\/main\.py in the checkout/);
  assert.ok(!fs.existsSync(path.join(f.src, "pkg", "win")), "nothing is copied");
  assert.strictEqual(fs.readFileSync(path.join(f.src, "pkg", "main.py"), "utf8"), "print('upstream')\n");
});

test("a failed preparation says the checkout may be partly prepared and must be discarded", (t) => {
  const f = fixture(t);
  const bad = path.join(f.root, "bad.patch");
  fs.writeFileSync(bad, fs.readFileSync(f.patch, "utf8").replace("-print('upstream')", "-print('something else')"));
  const r = run(["--src", f.src, "--overlay", f.overlay, "--patch", bad]);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /may be partly prepared/);
  assert.match(r.stderr, /discard it and start again from a fresh, clean upstream checkout/);
  assert.ok(fs.existsSync(path.join(f.src, "pkg", "win", "extra.py")), "the overlay was copied before the patch failed; the checkout is left as it is");
  assert.ok(fs.existsSync(f.src), "a user-supplied checkout is never deleted");
});

test("temporary fixture directories are removed after each test", (t) => {
  assert.deepStrictEqual(created, [], "no fixture directory from an earlier test is left");
});
