// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// node --test scripts/source-identity.test.js
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const { verify, run, IdentityError } = require("./source-identity.js");

const SCRIPT = path.join(__dirname, "source-identity.js");
const A = "a".repeat(40), B = "b".repeat(40);

function git(cwd, ...args) {
  const r = spawnSync("git", ["-c", "core.autocrlf=false", ...args], { cwd, encoding: "utf8" });
  assert.strictEqual(r.status, 0, r.stderr);
  return r.stdout.trim();
}

// A tiny checkout with one commit; removed after the test that made it, even when the test fails
function checkout(t) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "ident-test-"));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  fs.writeFileSync(path.join(root, "a.txt"), "one\n");
  git(root, "init", "-q");
  git(root, "add", "-A");
  git(root, "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-qm", "base");
  return root;
}

function cli(...args) {
  return spawnSync(process.execPath, [SCRIPT, ...args], { encoding: "utf8" });
}

test("verify accepts a valid ID, with or without an expected one", () => {
  assert.strictEqual(verify("x", A), A);
  assert.strictEqual(verify("x", A, A), A);
});

test("verify rejects a different, empty or malformed expected ID", () => {
  assert.throws(() => verify("x", A, B), /differs/);
  for (const bad of ["", " ", "abc", A.toUpperCase(), A + "0", "g".repeat(40), A + "\n"]) {
    assert.throws(() => verify("x", A, bad), (e) => e instanceof IdentityError && /missing or invalid/.test(e.message), JSON.stringify(bad));
  }
});

test("verify rejects an actual ID that is not 40 hex digits", () => {
  for (const bad of ["", "abc", "HEAD", undefined]) assert.throws(() => verify("x", bad), /not 40 lowercase hex/);
});

test("commit and tree: report, match and mismatch on a real checkout", (t) => {
  const src = checkout(t);
  const commit = git(src, "rev-parse", "HEAD"), tree = git(src, "rev-parse", "HEAD^{tree}");
  assert.strictEqual(run("commit", src).id, commit);
  assert.strictEqual(run("commit", src, commit).id, commit);
  assert.throws(() => run("commit", src, B), /differs/);
  assert.strictEqual(run("tree", src).id, tree);
  assert.strictEqual(run("tree", src, tree).id, tree);
  assert.throws(() => run("tree", src, B), /differs/);
  assert.throws(() => run("branch", src), /usage/);
});

test("the tree ID follows the prepared files: a changed file no longer matches the preflight's", (t) => {
  const src = checkout(t);
  const before = run("tree", src).id;
  fs.writeFileSync(path.join(src, "added.txt"), "x\n");
  assert.throws(() => run("tree", src, before), /prepared tree differs/);
});

test("command line: exit 0 and the ID when equal; exit 1 when different, empty, invalid or not a checkout", (t) => {
  const src = checkout(t);
  const commit = git(src, "rev-parse", "HEAD"), tree = git(src, "rev-parse", "HEAD^{tree}");
  let r = cli("commit", "--src", src);
  assert.strictEqual(r.status, 0); assert.match(r.stdout, new RegExp("^upstream-commit " + commit));
  r = cli("commit", "--src", src, "--expect", commit);
  assert.strictEqual(r.status, 0); assert.match(r.stdout, /matches the preflight/);
  r = cli("tree", "--src", src, "--expect", tree);
  assert.strictEqual(r.status, 0); assert.match(r.stdout, new RegExp("^prepared-tree " + tree));
  for (const args of [
    ["commit", "--src", src, "--expect", B],
    ["commit", "--src", src, "--expect", ""],
    ["commit", "--src", src, "--expect", "v0.1.5"],
    ["commit", "--src", src, "--expect"],
    ["tree", "--src", src, "--expect", B],
    ["tree", "--src", src, "--expect", ""],
    ["tree", "--src", src, "--expect", commit.toUpperCase()],
    ["commit", "--src", path.join(src, "no-such-dir")],
    ["commit"],
    ["nothing", "--src", src],
  ]) {
    r = cli(...args);
    assert.strictEqual(r.status, 1, args.join(" ") + "\n" + r.stdout + r.stderr);
    assert.match(r.stderr, /source-identity: FAILED/);
  }
});
