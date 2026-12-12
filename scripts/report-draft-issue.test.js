// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// Runs scripts/report-draft-issue.sh against the fake gh (tests/fake-gh/gh): no real issue is touched.
//   node --test scripts/report-draft-issue.test.js      (Linux; needs bash, jq and python3)
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { spawnSync } = require("node:child_process");

const ROOT = path.join(__dirname, "..");
const skip = process.platform === "win32" ? "bash, jq and python3 are expected on Linux" : false;
const INFO = "Unresolved draft release(s) for v0.1.5: v0.1.5-win.5 (id 8) https://github.com/o/r/releases/tag/v0.1.5-win.5";

function setup(t, state = {}) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "draft-issue-test-"));
  t.after(() => fs.rmSync(dir, { recursive: true, force: true }));
  fs.writeFileSync(path.join(dir, "state.json"), JSON.stringify({ releases: [], next: 100, ...state }));
  return dir;
}

function report(dir, env = {}) {
  const r = spawnSync("bash", [path.join(ROOT, "scripts", "report-draft-issue.sh")], {
    encoding: "utf8",
    env: { ...process.env, PATH: path.join(ROOT, "tests", "fake-gh") + path.delimiter + process.env.PATH, FAKE_GH_STATE: dir,
      GITHUB_REPOSITORY: "o/r", TAG: "v0.1.5", DRAFT_INFO: INFO, RUN_URL: "https://github.com/o/r/actions/runs/1", ...env },
  });
  const state = JSON.parse(fs.readFileSync(path.join(dir, "state.json"), "utf8"));
  return { ...r, state };
}

test("a draft opens one tracking issue and the job still fails", { skip }, (t) => {
  const r = report(setup(t));
  assert.strictEqual(r.status, 1, "the run stays red");
  assert.strictEqual(r.state.issues.length, 1);
  const issue = r.state.issues[0];
  assert.deepStrictEqual(issue.labels, ["release-draft-needs-attention"]);
  assert.match(issue.title, /unresolved draft release/i);
  assert.ok(issue.body.includes(INFO), "the issue names the draft");
  assert.match(issue.body, /actions\/runs\/1/);
  assert.match(r.stdout, /::error::Upstream v0\.1\.5 is blocked by an unresolved draft release/);
});

test("the next day's run updates the open issue instead of opening another", { skip }, (t) => {
  const dir = setup(t);
  assert.strictEqual(report(dir).status, 1);
  const second = report(dir, { DRAFT_INFO: INFO.replace("(id 8)", "(id 9)"), RUN_URL: "https://github.com/o/r/actions/runs/2" });
  assert.strictEqual(second.status, 1);
  assert.strictEqual(second.state.issues.length, 1, "still one issue");
  assert.strictEqual(second.state.issues[0].edits, 1);
  assert.match(second.state.issues[0].body, /\(id 9\)/);
  assert.match(second.state.issues[0].body, /actions\/runs\/2/);
  assert.ok(!/calls/.test(JSON.stringify(second.state.issues)), "no extra comment is created");
});

test("a closed issue does not count: a new one is opened; an unrelated open issue is left alone", { skip }, (t) => {
  const state = { issues: [
    { number: 5, state: "closed", title: "old", labels: ["release-draft-needs-attention"], body: "old", edits: 0 },
    { number: 6, state: "open", title: "Windows build failed for upstream v0.1.5", labels: ["upstream-build-failure"], body: "x", edits: 0 },
  ] };
  const r = report(setup(t, state));
  assert.strictEqual(r.status, 1);
  assert.strictEqual(r.state.issues.length, 3);
  assert.strictEqual(r.state.issues[0].edits, 0);
  assert.strictEqual(r.state.issues[1].edits, 0);
  assert.strictEqual(r.state.issues[2].state, "open");
});

test("if the issue cannot be written it warns, and the job still fails", { skip }, (t) => {
  const r = report(setup(t), { FAKE_GH_FAIL_ISSUES: "1" });
  assert.strictEqual(r.status, 1);
  assert.match(r.stdout, /::warning::The tracking issue could not be opened or updated/);
  assert.strictEqual(r.state.issues.length, 0);
});

test("it never touches releases or tags", { skip }, (t) => {
  const dir = setup(t, { releases: [{ id: 8, tag_name: "v0.1.5-win.5", draft: true, assets: [] }], tags: {} });
  const r = report(dir);
  assert.deepStrictEqual(r.state.releases.map((x) => [x.id, x.draft]), [[8, true]]);
  const calls = fs.readFileSync(path.join(dir, "calls.log"), "utf8");
  for (const line of calls.trim().split("\n")) assert.match(line, /^(label create|issue (list|create|edit)) /, line);   // no release, tag or API call
});
