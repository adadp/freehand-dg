// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// Runs scripts/publish-release.sh against a fake gh (tests/fake-gh/gh): nothing real is published.
//   node --test scripts/publish-release.test.js      (Linux; needs bash, jq and python3)
"use strict";
const test = require("node:test");
const assert = require("node:assert");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const crypto = require("node:crypto");
const { spawnSync } = require("node:child_process");

const ROOT = path.join(__dirname, "..");
const VERSION = "0.1.5-win.9";
const EXE = "Freehand-Unofficial-Windows-" + VERSION + "-x64-Setup.exe";
const skip = process.platform === "win32" ? "bash, jq and python3 are expected on Linux" : false;

// One temporary directory per test (the release files, the fake gh's state and the script's working folder), removed when
// that test ends, pass or fail. Only the directory this call created is removed.
function setup(t, existing, tags = {}) {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "publish-test-"));
  t.after(() => fs.rmSync(root, { recursive: true, force: true }));
  const files = path.join(root, "release-files");
  const state = path.join(root, "gh-state");
  const work = path.join(root, "work");
  fs.mkdirSync(files); fs.mkdirSync(state); fs.mkdirSync(work);
  fs.writeFileSync(path.join(files, EXE), crypto.randomBytes(4096));
  fs.writeFileSync(path.join(files, EXE + ".blockmap"), crypto.randomBytes(512));
  fs.writeFileSync(path.join(files, "latest.yml"), "version: " + VERSION + "\npath: " + EXE + "\n");
  const sums = [EXE, EXE + ".blockmap", "latest.yml"].map((n) =>
    crypto.createHash("sha256").update(fs.readFileSync(path.join(files, n))).digest("hex") + "  " + n).join("\n") + "\n";
  fs.writeFileSync(path.join(files, "SHA256SUMS.txt"), sums);
  fs.writeFileSync(path.join(files, "BUILD-INFO.txt"), "upstream=v0.1.5\nversion=" + VERSION + "\nupstream_commit=50ffa88\n");
  const releases = [{ id: 1, tag_name: "v0.1.5-win.4", draft: false, latest: true, assets: [] }];
  if (existing) releases.push({ id: 2, tag_name: "v" + VERSION, draft: existing === "draft", assets: [] });
  fs.writeFileSync(path.join(state, "state.json"), JSON.stringify({ releases, next: 100, tags }));
  return { root, files, state, work };
}

function publish(t, env = {}) {
  const work = t.work;
  fs.copyFileSync(path.join(ROOT, "CHANGELOG.md"), path.join(work, "CHANGELOG.md"));
  const r = spawnSync("bash", [path.join(ROOT, "scripts", "publish-release.sh"), t.files], {
    cwd: work, encoding: "utf8",
    env: { ...process.env, PATH: path.join(ROOT, "tests", "fake-gh") + path.delimiter + process.env.PATH, FAKE_GH_STATE: t.state,
      PUBLISH_RETRY_DELAYS: "0 0 0 0", VERSION, UPSTREAM_TAG: "v0.1.5", GITHUB_REPOSITORY: "o/r", GITHUB_SHA: "abc123", GITHUB_STEP_SUMMARY: "", ...env },
  });
  const state = JSON.parse(fs.readFileSync(path.join(t.state, "state.json"), "utf8"));
  const calls = fs.existsSync(path.join(t.state, "calls.log")) ? fs.readFileSync(path.join(t.state, "calls.log"), "utf8") : "";
  return { ...r, state, calls, rel: state.releases.find((x) => x.tag_name === "v" + VERSION), notes: path.join(work, "notes.md") };
}

test("publishes only after every asset is verified, then marks it Latest", { skip }, (t) => {
  const r = publish(setup(t));
  assert.strictEqual(r.status, 0, r.stderr + r.stdout);
  assert.strictEqual(r.rel.draft, false);
  assert.strictEqual(r.rel.latest, true);
  assert.deepStrictEqual(r.rel.assets.map((a) => a.name).sort(), [EXE, EXE + ".blockmap", "SHA256SUMS.txt", "latest.yml"].sort());
  assert.ok(r.calls.includes("api -X POST repos/o/r/releases --input create.json"), r.calls);
  const created = JSON.parse(fs.readFileSync(path.join(path.dirname(r.notes), "create.json"), "utf8"));
  assert.deepStrictEqual([created.tag_name, created.draft, created.target_commitish], ["v" + VERSION, true, "abc123"]);
  assert.ok(r.calls.indexOf("-X PATCH") > r.calls.lastIndexOf("releases/assets/"), "published after the downloads");
  assert.strictEqual((r.stdout.match(/^verified /gm) || []).length, 4);
  const notes = fs.readFileSync(r.notes, "utf8");
  assert.match(notes, /\(upstream commit `50ffa88`\)/);
  assert.match(notes, new RegExp("- Installer: `" + EXE.replace(/\./g, "\\.")));
});

for (const [what, env, message] of [
  ["a corrupted upload", { FAKE_GH_CORRUPT: "latest.yml" }, /latest\.yml: GitHub's digest|latest\.yml: downloaded SHA-256/],
  ["a missing upload", { FAKE_GH_DROP: EXE + ".blockmap" }, /assets are not exactly/],
]) {
  test(what + " leaves a confirmed draft and fails", { skip }, (t) => {
    const r = publish(setup(t), env);
    assert.notStrictEqual(r.status, 0);
    assert.match(r.stderr, message);
    assert.match(r.stderr, /confirmed to be an unpublished draft; nothing is public/);
    assert.doesNotMatch(r.stderr, /delete/i, "never tells the maintainer to delete");
    assert.strictEqual(r.rel.draft, true);
    assert.ok(!r.calls.includes("-X PATCH"), "never published");
    assert.strictEqual(r.state.releases.find((x) => x.id === 1).latest, true, "Latest unchanged");
  });
}

for (const kind of ["published", "draft"]) {
  test("an existing " + kind + " release is never touched", { skip }, (t) => {
    const r = publish(setup(t, kind));
    assert.notStrictEqual(r.status, 0);
    assert.match(r.stderr, /already exists/);
    assert.ok(!/(-X POST|release create)|PATCH/.test(r.calls), r.calls);
  });
}

test("a failed release lookup stops before anything is created", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_FAIL_LIST: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /could not list the releases/);
  assert.ok(!/release create/.test(r.calls));
});

test("an existing Git tag without a release stops publication, and the tag is left alone", { skip }, (t) => {
  const f = setup(t, null, { ["v" + VERSION]: "0ld5ha" });
  const r = publish(f);
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /Git tag v0\.1\.5-win\.9 already exists without a release/);
  assert.ok(!/(-X POST|release create)|PATCH/.test(r.calls), r.calls);
  assert.deepStrictEqual(r.state.tags, { ["v" + VERSION]: "0ld5ha" });
  assert.strictEqual(r.state.releases.length, 1);
});

test("a tag whose name only starts the same way is not a conflict", { skip }, (t) => {
  const r = publish(setup(t, null, { ["v" + VERSION + "0"]: "other" }));
  assert.strictEqual(r.status, 0, r.stderr);
});

test("a failed Git tag lookup is not read as 'no tag'", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_FAIL_TAGS: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /could not look up the Git tag/);
  assert.ok(!/(-X POST|release create)|PATCH/.test(r.calls), r.calls);
});

test("publication that GitHub accepted but whose reply was lost is reported as published", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_PATCH_LOST: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.strictEqual(r.rel.draft, false, "the fake really published it");
  assert.match(r.stderr, /is PUBLISHED and is Latest; the failure came after publication/);
  assert.doesNotMatch(r.stderr, /unpublished draft|nothing is public|nothing was published/);
});

test("an unreachable remote after an ambiguous failure is reported as unknown", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_PATCH_LOST: "1", FAKE_GH_STATE_LOST: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /remote state of v0\.1\.5-win\.9 is UNKNOWN/);
  assert.match(r.stderr, /Verify it by hand/);
  assert.doesNotMatch(r.stderr, /unpublished draft|nothing is public|nothing was published/);
});

test("a draft whose creation reply was lost is found by its tag", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_CREATE_LOST: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /\(id 101\) is confirmed to be an unpublished draft/);
  assert.ok(!r.calls.includes("-X PATCH"));
});

test("published but Latest cannot be verified is reported as such", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_LATEST_FAIL: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.strictEqual(r.rel.draft, false);
  assert.match(r.stderr, /could not verify which release is Latest/);
  assert.match(r.stderr, /is PUBLISHED, but whether it is Latest could not be verified/);
});

test("a published release whose tag is not the expected commit fails loudly, without touching the tag", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_TAG_SHA: "deadbeef" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /tag points at deadbeef, not the expected commit abc123/);
  assert.strictEqual(r.state.tags["v" + VERSION], "deadbeef");
});

test("the tag of a successful publication is the expected commit", { skip }, (t) => {
  const r = publish(setup(t));
  assert.strictEqual(r.state.tags["v" + VERSION], "abc123");
});

test("a release list that lags behind the new draft does not stop publishing", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_LIST_LAG: "3" });
  assert.strictEqual(r.status, 0, r.stderr + r.stdout);
  assert.strictEqual(r.rel.draft, false);
  assert.strictEqual(r.rel.latest, true);
  assert.strictEqual((r.stdout.match(/^verified /gm) || []).length, 4);
  assert.ok(!/expected one draft/.test(r.stderr));
});

test("a draft whose creation reply was lost is found by its tag even when the list lags", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_CREATE_LOST: "1", FAKE_GH_LIST_LAG: "2" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /\(id 101\) is confirmed to be an unpublished draft/);
  assert.ok(!r.calls.includes("-X PATCH"));
});

test("a draft that never shows up in the list is reported as absent only after the retries", { skip }, (t) => {
  const f = setup(t);
  const r = publish(f, { FAKE_GH_CREATE_LOST: "1", FAKE_GH_LIST_LAG: "99" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /No release with the tag v0\.1\.5-win\.9 exists/);
  const lists = r.calls.split("\n").filter((l) => /^api .*releases\?per_page=100/.test(l)).length;
  assert.ok(lists >= 6, "1 list before creating plus 5 retries, got " + lists);
});

test("a create reply without a usable id stops before uploading, and reports the draft by its tag", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_CREATE_REPLY: "{}" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /did not name the new release's id/);
  assert.match(r.stderr, /\(id 101\) is confirmed to be an unpublished draft/);
  assert.ok(!/assets\?name=/.test(r.calls), "nothing uploaded");
  assert.ok(!r.calls.includes("-X PATCH"));
});

test("uploads go to the draft by its id", { skip }, (t) => {
  const r = publish(setup(t));
  assert.strictEqual(r.status, 0, r.stderr);
  const ups = r.calls.split("\n").filter((l) => l.includes("/assets?name="));
  assert.strictEqual(ups.length, 4);
  for (const l of ups) assert.match(l, /^api -X POST https:\/\/uploads\.github\.com\/repos\/o\/r\/releases\/101\/assets\?name=/);
  assert.ok(!r.calls.includes("--hostname"), "never asks gh for another host");
});

test("a state lookup whose listing keeps failing is unknown, not absent", { skip }, (t) => {
  const r = publish(setup(t), { FAKE_GH_CREATE_LOST: "1", FAKE_GH_FAIL_LIST_AFTER_CREATE: "1" });
  assert.notStrictEqual(r.status, 0);
  assert.match(r.stderr, /remote state of v0\.1\.5-win\.9 is UNKNOWN/);
  assert.doesNotMatch(r.stderr, /No release with the tag/);
});

test("the fake gh refuses a host that does not exist, so a wrong upload URL fails a test", { skip }, (t) => {
  const f = setup(t);
  const run = (...args) => spawnSync("gh", args, { encoding: "utf8", env: { ...process.env, PATH: path.join(ROOT, "tests", "fake-gh") + path.delimiter + process.env.PATH, FAKE_GH_STATE: f.state } });
  const body = path.join(f.root, "body");
  fs.writeFileSync(body, "x");
  const wrongHost = run("api", "--hostname", "uploads.github.com", "-X", "POST", "repos/o/r/releases/2/assets?name=a", "--input", body);
  assert.notStrictEqual(wrongHost.status, 0);
  assert.match(wrongHost.stderr, /api\.uploads\.github\.com/);
  assert.notStrictEqual(run("api", "-X", "POST", "repos/o/r/releases/2/assets?name=a", "--input", body).status, 0, "assets are not on api.github.com");
  assert.notStrictEqual(run("api", "-X", "POST", "https://api.uploads.github.com/repos/o/r/releases/2/assets?name=a", "--input", body).status, 0);
  assert.notStrictEqual(run("api", "-X", "POST", "https://example.com/repos/o/r/releases/2/assets?name=a", "--input", body).status, 0);
});

// The fixtures of a test (release files, fake gh state, working folder) are gone once that test has ended.
test("temporary directories are removed after the test, after each test", { skip }, async (t) => {
  const seen = [];
  await t.test("passes", (u) => { const f = setup(u); seen.push(f.root); assert.ok(fs.existsSync(f.files)); });
  await t.test("runs the script", (u) => { const f = setup(u, "draft"); seen.push(f.root); publish(f); });
  assert.strictEqual(seen.length, 2);
  for (const dir of seen) assert.ok(!fs.existsSync(dir), dir + " was left behind");
});
