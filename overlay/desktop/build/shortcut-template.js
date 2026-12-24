// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { createHash } = require("node:crypto");

// The exact pinned electron-builder 26.18.0 templates invoke the old uninstaller
// before customInstall and process shortcuts before customInstall. Disable its
// shortcut writes via the supported config; insert a preflight before the old
// uninstaller, preserve shortcut opt-outs on assisted upgrades, and perform
// ownership-aware uninstall cleanup only after successful file removal.
const edits = [
  ["assistedInstaller.nsh", "8aa1230e9717b428664d613fcc5c6a060883410b34cb7853b517fe11b4ee0a76",
    "    Function instFilesPre\n      ${StrContains} $0 \"${APP_FILENAME}\" $INSTDIR\n      ${If} $0 == \"\"\n        StrCpy $INSTDIR \"$INSTDIR\\${APP_FILENAME}\"\n      ${endIf}\n    FunctionEnd",
    "    Function instFilesPre\n      ${StrContains} $0 \"${APP_FILENAME}\" $INSTDIR\n      ${If} $0 == \"\"\n        # A fresh install defaults to ...\\Adadp\\Freehand-DG (installer-dg.nsh customInit); keep that folder as chosen.\n        Push $1\n        Push $2\n        StrLen $1 \"\\Adadp\\Freehand-DG\"\n        StrCpy $2 \"$INSTDIR\" \"\" -$1\n        ${If} $2 != \"\\Adadp\\Freehand-DG\"\n          StrCpy $INSTDIR \"$INSTDIR\\${APP_FILENAME}\"\n        ${endIf}\n        Pop $2\n        Pop $1\n      ${endIf}\n    FunctionEnd", "079106345b399dcfc181350ae95d0a9ad46ec1923eeadd51044034839af87701"],
  ["installSection.nsh", "74c4dbb4163cdd90ca4850b75d304e916235c882d6af7b5cdad63bffbc977072",
    "!insertmacro setLinkVars", "!insertmacro setLinkVars\n!insertmacro DGShortcutPreflight", "81284849bc8561334c1bbbeb4fca895606be0a404b1863acc176b993dd108657"],
  ["include/installUtil.nsh", "97bd546b5cd2aaf16b77bc9e2be8a18962dd74ab5c4d23b35b163ca89bf4dd2a",
    "  !ifdef allowToChangeInstallationDirectory\n    ${ifNot} ${isUpdated}\n      StrCpy $isTryToKeepShortcuts \"false\"\n    ${endIf}\n  !endif\n", "", "26e67c4bec940a61a579d069fd67988af68716b369956947858c365cfee85bb4"],
  ["uninstaller.nsh", "9ee2dac4593478083e8aa6f8487287ce9401006ccd50ecc538871d133ea4a42c",
    "  ${ifNot} ${isKeepShortcuts}\n    WinShell::UninstAppUserModelId", "  ${ifNot} ${isKeepShortcuts}\n    !insertmacro DGRemoveShortcuts\n    WinShell::UninstAppUserModelId", "93020b33e7fdea5946ba3702f7ee44171fb5a002cbbbdd9fe373e159cceb6227"],
];
const hash = b => createHash("sha256").update(b).digest("hex");
function transform(bytes, edit) {
  const [name, expected, from, to, patched] = edit;
  if (hash(bytes) === patched) return bytes;
  if (hash(bytes) !== expected) throw new Error("Pinned NSIS template changed: " + name);
  const s = bytes.toString("utf8");
  if (s.split(from).length !== 2) throw new Error("Unexpected NSIS template shape: " + name);
  const result = Buffer.from(s.replace(from, to), "utf8");
  if (hash(result) !== patched) throw new Error("NSIS patch identity mismatch: " + name);
  return result;
}
function prepare() {
  const dep = path.resolve(__dirname, "..", "node_modules", "app-builder-lib");
  // Do not edit a shared cache, symlink or junction.
  if (fs.realpathSync(dep).toLowerCase() !== dep.toLowerCase())
    throw new Error("Use a private npm ci directory for the NSIS shortcut build");
  if (JSON.parse(fs.readFileSync(path.join(dep, "package.json"), "utf8")).version !== "26.18.0")
    throw new Error("Requalify the NSIS shortcut edits for this app-builder-lib version");
  const root = path.join(dep, "templates", "nsis");
  const changes = edits.map(edit => {
    const file = path.join(root, edit[0]);
    if (fs.realpathSync(file).toLowerCase() !== file.toLowerCase()) throw new Error("Refusing linked NSIS template");
    return { file, bytes: transform(fs.readFileSync(file), edit) };
  });
  for (const {file, bytes} of changes) fs.writeFileSync(file, bytes);
}
module.exports = { prepare, transform, edits };
