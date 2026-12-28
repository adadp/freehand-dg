// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
// GitHub release descriptions must not contain Hebrew script. This does not
// apply to the in-app What's New history, manuals, changelogs or UI.
"use strict";
const fs = require("node:fs");
const hebrew = /[\u0590-\u05ff\ufb1d-\ufb4f]/u;
function checkPublicReleaseNotes(text) {
  const lines = text.split(/\r?\n/);
  const found = [];
  for (const [i, line] of lines.entries()) {
    if (hebrew.test(line)) found.push(i + 1);
  }
  if (found.length) throw new Error("Hebrew script in public GitHub release notes on line(s): " + found.join(", "));
}
if (require.main === module) {
  try {
    const file = process.argv[2];
    if (!file) throw new Error("usage: node scripts/check-public-release-notes.js <file>");
    checkPublicReleaseNotes(fs.readFileSync(file, "utf8"));
    console.log("Public release notes language policy passed.");
  } catch (err) {
    console.error(err.message);
    process.exitCode = 1;
  }
}
module.exports = { checkPublicReleaseNotes };
