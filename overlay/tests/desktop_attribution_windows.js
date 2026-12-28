// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
"use strict";
const {test} = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const root = path.join(__dirname, "..");
const read = rel => fs.readFileSync(path.join(root, rel), "utf8");
test("prepared distribution includes both copyright notices under the unchanged MIT terms", () => {
  const license = read("LICENSE");
  assert.match(license, /^MIT License/m);
  assert.match(license, /Copyright \(c\) Microsoft Corporation\./);
  assert.match(license, /Copyright \(c\) 2026 ADADP AI LTD \(its original copyrightable Freehand DG contributions/);
  assert.match(license, /Permission is hereby granted, free of charge/);
  assert.match(license, /shall be included in all\s+copies or substantial portions/);
  const config = require("../desktop/electron-builder.win.js");
  for (const file of [
    {from:"../LICENSE",to:"LICENSE.txt"},
    {from:"windows/NOTICE-UNOFFICIAL.txt",to:"NOTICE-UNOFFICIAL.txt"},
    {from:"../THIRD_PARTY_NOTICES.md",to:"THIRD_PARTY_NOTICES.txt"}
  ]) assert.ok(config.extraFiles.some(x=>x.from===file.from&&x.to===file.to), file.to);
});
test("standalone DG and localization source files identify ADADP without displacing upstream rights", () => {
  for (const file of ["src/freehand/delivery_guard.py","src/freehand/delivery_guard_evidence.py",
    "src/freehand/delivery_guard_local.py","src/freehand/delivery_guard_web.py",
    "src/freehand/web/i18n-he.js","src/freehand/web/i18n-pilot.js","src/freehand/web/locale-registry.js",
    "desktop/windows/locale-pilot.js","desktop/windows/locales.js","desktop/windows/language.js","desktop/windows/manual/words.js"]) {
    assert.match(read(file), /SPDX-FileCopyrightText: 2026 ADADP AI LTD/,file);
    assert.match(read(file), /SPDX-License-Identifier: MIT/,file);
  }
  assert.equal(read("src/freehand/web/locale-registry.js"),read("desktop/windows/locales.js"));
  const notice=read("desktop/windows/NOTICE-UNOFFICIAL.txt");
  assert.match(notice,/Copyright \(c\) Microsoft Corporation/);
  assert.match(notice,/Copyright \(c\) 2026 ADADP AI LTD/);
  assert.match(notice,/not an additional license condition/);
  assert.match(notice,/Includes Delivery Guard and\/or other components developed by ADADP AI LTD/);
  assert.match(notice,/https:\/\/github\.com\/adadp\/freehand-dg/);
  assert.match(notice,/third-party components retain their own copyrights and license terms/);
});
