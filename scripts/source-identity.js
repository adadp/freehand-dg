#!/usr/bin/env node
// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// Reports and enforces the identity of the upstream checkout, so the Linux preflight and the Windows build are known to
// have built from the same source:
//   node scripts/source-identity.js commit --src <checkout> [--expect <sha>]   the upstream commit (git rev-parse HEAD)
//   node scripts/source-identity.js tree   --src <checkout> [--expect <id>]    the prepared tree's git ID (prepare-source.js)
// It prints "upstream-commit <sha>" or "prepared-tree <id>". With --expect, an expected value that is empty, not 40
// lowercase hex digits, or different from the actual one fails (exit 1) before anything else runs. Without --expect it only
// reports, which is what a standalone local build does. Built-in modules only.
"use strict";
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const { treeDigest } = require("./prepare-source.js");

class IdentityError extends Error {}

const ID = /^[0-9a-f]{40}$/;

function commitOf(src) {
  const r = spawnSync("git", ["-C", src, "rev-parse", "--verify", "HEAD^{commit}"], { encoding: "utf8" });
  if (r.error) throw new IdentityError("git could not run: " + r.error.message);
  if (r.status !== 0) throw new IdentityError("could not read the commit of " + src + ": " + (r.stderr || "").trim());
  return r.stdout.trim();
}

// Returns the actual ID; throws unless it is valid and, when expected is given (even as ""), equal to it.
function verify(what, actual, expected) {
  if (!ID.test(actual)) throw new IdentityError(what + ": the actual ID is not 40 lowercase hex digits: " + JSON.stringify(actual));
  if (expected !== undefined) {
    if (!ID.test(expected)) throw new IdentityError(what + ": the expected ID is missing or invalid: " + JSON.stringify(expected));
    if (actual !== expected) throw new IdentityError(what + " differs from the preflight's: expected " + expected + ", got " + actual);
  }
  return actual;
}

function run(kind, src, expected) {
  if (kind === "commit") return { label: "upstream-commit", id: verify("upstream commit", commitOf(src), expected) };
  if (kind === "tree") return { label: "prepared-tree", id: verify("prepared tree", treeDigest(src), expected) };
  throw new IdentityError("usage: source-identity.js commit|tree --src <checkout> [--expect <id>]");
}

function parse(argv) {
  const [kind, ...rest] = argv;
  const o = { kind, src: undefined, expect: undefined };
  for (let i = 0; i < rest.length; i++) {
    const a = rest[i];
    if (a === "--src" || a === "--expect") {
      if (i + 1 >= rest.length) throw new IdentityError(a + " needs a value");
      o[a.slice(2)] = rest[++i];
    } else throw new IdentityError("unknown argument " + a);
  }
  if (!o.src) throw new IdentityError("usage: source-identity.js commit|tree --src <checkout> [--expect <id>]");
  return o;
}

if (require.main === module) {
  try {
    const o = parse(process.argv.slice(2));
    const r = run(o.kind, path.resolve(o.src), o.expect);
    console.log(r.label + " " + r.id + (o.expect !== undefined ? " (matches the preflight)" : ""));
  } catch (e) {
    console.error("source-identity: FAILED\n" + (e instanceof IdentityError ? e.message : e.stack || String(e)));
    process.exit(1);
  }
}

module.exports = { commitOf, verify, run, IdentityError };
