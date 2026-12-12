// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
const assert = require("node:assert/strict");
const { test } = require("node:test");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const { nextVersion, upstreamOf, parseReleases, releasesOf } = require("./next-version");

const cli = (args, stdin) => spawnSync(process.execPath, [path.join(__dirname, "next-version.js"), ...args], { input: stdin, encoding: "utf8" });
const row = (tag, draft, id = "1") => `${tag}\t${draft}\t${id}\thttps://github.com/o/r/releases/tag/${tag}\n`;

test("first and later builds of one upstream version", () => {
  assert.equal(nextVersion("v0.1.3"), "0.1.3-win.1");
  assert.equal(nextVersion("v0.1.3", ["v0.1.3-win.1", "v0.1.3-win.9", "v0.1.30-win.4", "v0.1.2-win.5"]), "0.1.3-win.10");
  assert.equal(nextVersion("v0.2.0-beta.1", ["v0.2.0-beta.1.win.2"]), "0.2.0-beta.1.win.3");
  assert.throws(() => nextVersion("release-7"));
});

test("our tags name their upstream", () => {
  assert.equal(upstreamOf("v0.1.3-win.4"), "v0.1.3");
  assert.equal(upstreamOf("v0.2.0-beta.1.win.2"), "v0.2.0-beta.1");
  assert.equal(upstreamOf("v0.1.3"), null);
});

test("a draft is not a published release, for the watcher", () => {
  const draftOnly = row("v0.1.5-win.4", false, "7") + row("v0.1.5-win.5", true, "8") + row("v0.1.4-win.1", false, "5");
  assert.deepEqual(releasesOf("v0.1.5", parseReleases(draftOnly)).published.map((r) => r.tag), ["v0.1.5-win.4"]);
  assert.equal(cli(["--status", "v0.1.5"], draftOnly).stdout.trim(), "published");
  const onlyDraft = cli(["--status", "v0.1.6"], row("v0.1.6-win.1", true, "9") + row("v0.1.5-win.4", false));
  assert.equal(onlyDraft.stdout.trim(), "draft");
  assert.match(onlyDraft.stderr, /v0\.1\.6-win\.1 \(id 9\) https:\/\/github\.com\/o\/r\/releases\/tag\/v0\.1\.6-win\.1/);
  assert.equal(cli(["--status", "v0.1.7"], row("v0.1.5-win.4", false)).stdout.trim(), "new");
});

test("an unresolved draft blocks version advancement instead of being skipped", () => {
  const list = row("v0.1.5-win.4", false) + row("v0.1.5-win.5", true, "8");
  const blocked = cli(["--next", "v0.1.5"], list);
  assert.equal(blocked.status, 3);
  assert.equal(blocked.stdout, "");
  assert.match(blocked.stderr, /v0\.1\.5-win\.5 \(id 8\)/);
  assert.match(blocked.stderr, /Manual reconciliation is required/);
  // a draft of another upstream version does not block, and published releases still give the next number
  const other = cli(["--next", "v0.1.5"], row("v0.1.5-win.4", false) + row("v0.1.6-win.1", true));
  assert.equal(other.status, 0);
  assert.equal(other.stdout.trim(), "0.1.5-win.5");
  assert.equal(cli(["--next", "v0.1.9"], "").stdout.trim(), "0.1.9-win.1");
});

test("a draft with no tag or an odd tag blocks --next and shows in --status", () => {
  const published = row("v0.1.5-win.4", false);
  for (const draft of [row("", true, "11"), row("untagged-1f2e3d", true, "12"), row("v0.1.5-win.5-retry", true, "13"), row("foo-win.3", true, "14"), row("v0.1.5", true, "15")]) {
    const blocked = cli(["--next", "v0.1.5"], published + draft);
    assert.equal(blocked.status, 3, JSON.stringify(draft));
    assert.equal(blocked.stdout, "");
    assert.match(blocked.stderr, new RegExp("id " + draft.split("\t")[2] + "\\)"));
    assert.match(blocked.stderr, /Manual reconciliation is required/);
    // --status: the draft is listed, and with no published release of this upstream the status is "draft"
    const status = cli(["--status", "v0.1.6"], published + draft);
    assert.equal(status.stdout.trim(), "draft", JSON.stringify(draft));
    assert.match(status.stderr, /Unresolved draft release\(s\) for v0\.1\.6/);
    assert.match(status.stderr, new RegExp("id " + draft.split("\t")[2] + "\\)"));
    // a published release of the upstream still reads as published, with the draft only listed
    const alsoPublished = cli(["--status", "v0.1.5"], published + draft);
    assert.equal(alsoPublished.stdout.trim(), "published");
    assert.match(alsoPublished.stderr, new RegExp("id " + draft.split("\t")[2] + "\\)"));
  }
  assert.match(cli(["--next", "v0.1.5"], published + row("", true, "11")).stderr, /\(no tag\) \(id 11\)/);
  // a draft of another, well-formed upstream version still does not block
  assert.equal(cli(["--next", "v0.1.5"], published + row("v0.1.6-win.1", true, "16")).stdout.trim(), "0.1.5-win.5");
  // an unrelated published release with an odd tag is not a draft
  assert.equal(cli(["--next", "v0.1.5"], published + row("nightly", false, "17")).stdout.trim(), "0.1.5-win.5");
  assert.deepEqual(releasesOf("v0.1.5", parseReleases(row("", true, "11") + row("v0.1.6-win.1", true, "16"))).stray.map((r) => r.id), ["11"]);
});

test("a published release with no tag is a garbled list, not a draft", () => {
  assert.throws(() => parseReleases("\tfalse\t1\turl\n"), /Unreadable/);
  assert.equal(cli(["--next", "v0.1.5"], row("", false, "1")).status, 2);
});

test("an unreadable release list is an error, never an empty list", () => {
  assert.throws(() => parseReleases("v0.1.5-win.4\tmaybe\t1\turl\n"), /Unreadable/);
  assert.equal(cli(["--next", "v0.1.5"], "<html>502</html>\n").status, 2);
});
