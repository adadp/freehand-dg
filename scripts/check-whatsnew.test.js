// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
"use strict";
const assert = require("node:assert/strict");
const path = require("node:path");
const { test } = require("node:test");
const { problems, changelogReleases, check } = require("./check-whatsnew");

const LOG = "# Changelog\n\n## [0.1.5-win.2] - 2026-12-11\n\nx\n\n## [0.1.5-win.1] - 2026-12-10\n\ny\n";
const item = { kind: "added", en: "One.", he: "אחד." };
const good = { upstream: { "0.1.5": { date: "2026-12-10", items: [item] } }, releases: [
  { version: "0.1.5-win.2", date: "2026-12-11", base: "0.1.5", baseIsNew: false, items: [item] },
  { version: "0.1.5-win.1", date: "2026-12-10", base: "0.1.5", baseIsNew: true, items: [item] }] };

test("the notes of the changelog's releases pass, in both languages", () => {
  assert.deepEqual(changelogReleases(LOG).map((r) => r.version), ["0.1.5-win.2", "0.1.5-win.1"]);
  assert.deepEqual(problems(LOG, good, "0.1.5-win.2"), []);
});

test("a missing release, a wrong date, a missing language and a missing upstream note are found", () => {
  const broken = JSON.parse(JSON.stringify(good));
  broken.releases.shift();
  assert.match(problems(LOG, broken, "0.1.5-win.2").join("\n"), /0\.1\.5-win\.2 is in CHANGELOG\.md but not/);
  const dated = JSON.parse(JSON.stringify(good)); dated.releases[1].date = "2026-12-09";
  assert.match(problems(LOG, dated).join("\n"), /the date is 2026-12-09/);
  const english = JSON.parse(JSON.stringify(good)); english.releases[0].items[0].he = "one";
  assert.match(problems(LOG, english).join("\n"), /no Hebrew/);
  const none = JSON.parse(JSON.stringify(good)); delete none.upstream["0.1.5"];
  assert.match(problems(LOG, none).join("\n"), /no notes of the original Freehand 0\.1\.5/);
  assert.match(problems(LOG, good, "0.1.5-win.9").join("\n"), /has no notes/);
});

test("this repository's notes match its changelog", () => {
  assert.deepEqual(check(path.join(__dirname, "..")), []);
});

test("all-locale gate requires historical DG and upstream translations as well as current notes", () => {
  const translated = JSON.parse(JSON.stringify(good));
  for (const x of [...translated.releases, ...Object.values(translated.upstream)]) {
    for (const i of x.items) for (const id of ["zh","fr","de","it","ja","ru","es","ko","pt","pl","nl","zh-TW","id","tr","uk","vi"]) i[id] = "Localized " + id;
  }
  assert.deepEqual(problems(LOG, translated, "0.1.5-win.2", true), []);
  delete translated.releases[0].items[0].de;
  delete translated.releases[1].items[0].fr;
  delete translated.upstream["0.1.5"].items[0].ja;
  delete translated.upstream["0.1.5"].items[0]["zh-TW"];
  assert.deepEqual(problems(LOG, translated, "0.1.5-win.2", true).sort(), [
    "0.1.5-win.2 #1: no de", "0.1.5-win.1 #1: no fr", "upstream 0.1.5 #1: no ja", "upstream 0.1.5 #1: no zh-TW"
  ].sort());
});
