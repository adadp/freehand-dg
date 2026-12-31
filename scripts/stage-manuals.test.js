// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const { test } = require("node:test");
const { stageManuals } = require("./stage-manuals");

test("all twenty exact manual files are required and copied byte-for-byte", () => {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "freehand-dg-manual-stage-"));
  try {
    const docs = path.join(root, "docs"), out = path.join(root, "out");
    fs.mkdirSync(docs);
    const names = ["FREEHAND-MANUAL.md", ...["zh","he","fr","de","it","ja","ru","es","ko","pt","pl","nl","zh-TW","id","tr","uk","vi","ar","hi"].map(id => "FREEHAND-MANUAL." + id + ".md")];
    for (const name of names.slice(0, -1)) fs.writeFileSync(path.join(docs, name), "# unique " + name);
    assert.throws(() => stageManuals(docs, out), /FREEHAND-MANUAL.hi.md/);
    assert.equal(fs.existsSync(out), false, "no partial stage");
    fs.writeFileSync(path.join(docs, names.at(-1)), "");
    assert.throws(() => stageManuals(docs, out), /Empty manual/);
    assert.equal(fs.existsSync(out), false);
    fs.writeFileSync(path.join(docs, names.at(-1)), "# unique " + names.at(-1));
    fs.writeFileSync(path.join(docs, "FREEHAND-MANUAL.unrelated.md"), "not a selected file");
    assert.deepEqual(stageManuals(docs, out), names);
    assert.deepEqual(fs.readdirSync(out).sort(), [...names].sort());
    for (const name of names) assert.deepEqual(fs.readFileSync(path.join(out, name)), fs.readFileSync(path.join(docs, name)));
  } finally { fs.rmSync(root, { recursive: true, force: true }); }
});
