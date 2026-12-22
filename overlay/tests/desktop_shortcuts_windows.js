// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createHash } = require("node:crypto");
const source = path.join(__dirname,"../desktop");
const hook = require("../desktop/windows/shortcut-template.js");
test("shortcut migration is narrowly tied to the pinned installer and fails on drift", () => {
  const root=path.join(source,"node_modules/app-builder-lib/templates/nsis");
  for(const edit of hook.edits) {
    const bytes=fs.readFileSync(path.join(root,edit[0]));
    const adjusted=hook.transform(bytes,edit);
    assert.equal(createHash("sha256").update(adjusted).digest("hex"),edit[4]);
    assert.deepEqual(hook.transform(adjusted,edit), adjusted);
    assert.throws(()=>hook.transform(Buffer.concat([bytes, Buffer.from("drift")]),edit),/template changed/);
  }
});
test("installer uses safe points and direct launch, not the default shortcut writer", () => {
  const cfg=require("../desktop/electron-builder.win.js");
  assert.equal(cfg.nsis.shortcutName,"Freehand DG");
  assert.equal(cfg.nsis.createDesktopShortcut,false);
  assert.equal(cfg.nsis.createStartMenuShortcut,false);
  const include=fs.readFileSync(path.join(source,"build/installer-dg.nsh"),"utf8");
  const core=fs.readFileSync(path.join(source,"build/shortcut-core.nsh"),"utf8");
  assert.match(include,/StrCpy \$launchLink "\$appExe"/);
  assert.match(core,/MoveFileW/);
  assert.doesNotMatch(core,/WinShell::UninstShortcut/);
  assert.match(include,/isNoDesktopShortcut/);
});
