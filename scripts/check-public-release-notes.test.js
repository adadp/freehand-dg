// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { checkPublicReleaseNotes } = require("./check-public-release-notes.js");
test("accept English descriptions of Hebrew features and other localized notes", () => {
  assert.doesNotThrow(() => checkPublicReleaseNotes("## English\nHebrew UI support\n## Français\n日本語 · Español"));
});
test("refuse Hebrew sections, individual characters and presentation forms", () => {
  for (const s of ["## \u05e2\u05d1\u05e8\u05d9\u05ea", "Hebrew (\u05d0)", "\ufb2a"]) {
    assert.throws(() => checkPublicReleaseNotes("English\n" + s), /line\(s\): 2/);
  }
});
