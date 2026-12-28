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
    "    !include StrContains.nsh\n\n    !insertmacro skipPageIfUpdated\n    !insertmacro MUI_PAGE_DIRECTORY\n\n    # pageDirectory leave doesn't work (it seems because $INSTDIR is set after custom leave function)\n    # so, we use instfiles pre\n    !define MUI_PAGE_CUSTOMFUNCTION_PRE instFilesPre\n\n    # sanitize the MUI_PAGE_DIRECTORY result to make sure it has a application name sub-folder\n    Function instFilesPre\n      ${StrContains} $0 \"${APP_FILENAME}\" $INSTDIR\n      ${If} $0 == \"\"\n        StrCpy $INSTDIR \"$INSTDIR\\${APP_FILENAME}\"\n      ${endIf}\n    FunctionEnd",
    "    !insertmacro skipPageIfUpdated\n    !insertmacro MUI_PAGE_DIRECTORY\n\n    # pageDirectory leave doesn't work (it seems because $INSTDIR is set after custom leave function)\n    # so, we use instfiles pre\n    !define MUI_PAGE_CUSTOMFUNCTION_PRE instFilesPre\n\n    # sanitize the MUI_PAGE_DIRECTORY result to make sure it has a application name sub-folder\n    Function instFilesPre\n      # Respect the precise destination shown to the user. DGShortcutPreflight validates ownership.\n    FunctionEnd", "3246681dce41d0bb5d1b1b25d85c92b5b038580d5c3facec371f017a3d273674"],
  ["installSection.nsh", "74c4dbb4163cdd90ca4850b75d304e916235c882d6af7b5cdad63bffbc977072",
    ["!insertmacro setLinkVars", "!insertmacro uninstallOldVersion SHELL_CONTEXT\n!insertmacro handleUninstallResult SHELL_CONTEXT"],
    ["!insertmacro setLinkVars\n!insertmacro DGShortcutPreflight", "${If} $DGStaleRegistration == 0\n  !insertmacro uninstallOldVersion SHELL_CONTEXT\n  !insertmacro handleUninstallResult SHELL_CONTEXT\n${EndIf}"], "ec70751d79581a8783d8b8f7ce271a46c15d5802ce57b6316c4bee647a958097"],
  ["multiUser.nsh", "9aca256695c289ec8a875143101fae8c6236bc8c6a7cf369bbe8b4986e09c9cb",
    "    ReadRegStr $perUserInstallationFolder HKCU \"${INSTALL_REGISTRY_KEY}\" InstallLocation",
    "    ReadRegStr $perUserInstallationFolder HKCU \"${INSTALL_REGISTRY_KEY}\" InstallLocation\n    !ifndef BUILD_UNINSTALLER\n      !insertmacro DGCheckKnownOrphan $DGStaleRegistration\n      ${If} $DGStaleRegistration == 1\n        StrCpy $perUserInstallationFolder \"\"\n      ${EndIf}\n    !endif", "d65abb0daced157acfc2ee0b14251c397c4e99e403bc5850140e0ac3856d80f8"],
  ["include/installUtil.nsh", "97bd546b5cd2aaf16b77bc9e2be8a18962dd74ab5c4d23b35b163ca89bf4dd2a",
    "  !ifdef allowToChangeInstallationDirectory\n    ${ifNot} ${isUpdated}\n      StrCpy $isTryToKeepShortcuts \"false\"\n    ${endIf}\n  !endif\n", "", "26e67c4bec940a61a579d069fd67988af68716b369956947858c365cfee85bb4"],
  ["uninstaller.nsh", "9ee2dac4593478083e8aa6f8487287ce9401006ccd50ecc538871d133ea4a42c",
    ["    call un.checkAppRunning\n  ${else}", "    ${IfNot} ${Silent}\n      call un.checkAppRunning\n    ${endIf}", "    RMDir /r $INSTDIR\n  !endif", "  ${ifNot} ${isKeepShortcuts}\n    WinShell::UninstAppUserModelId"],
    ["    !ifdef ONE_CLICK\n      call un.checkAppRunning\n    !endif\n  ${else}", "    # Check after initMultiUser has selected the actual registered location, including silent uninstall.\n    call un.checkAppRunning", "    ClearErrors\n    RMDir /r $INSTDIR\n    ${If} ${Errors}\n      DetailPrint \"Freehand DG could not remove all installation files; registration retained.\"\n      SetErrorLevel 2\n      Quit\n    ${EndIf}\n  !endif", "  ${ifNot} ${isKeepShortcuts}\n    !insertmacro DGRemoveShortcuts\n    WinShell::UninstAppUserModelId"], "703743c8da8cf3eec1bd477a3e99a81bb4183ca75ab0761be3b22f65d1d05465"],
];
const hash = b => createHash("sha256").update(b).digest("hex");
function transform(bytes, edit) {
  const [name, expected, from, to, patched] = edit;
  if (hash(bytes) === patched) return bytes;
  if (hash(bytes) !== expected) throw new Error("Pinned NSIS template changed: " + name);
  let s = bytes.toString("utf8");
  const pairs = Array.isArray(from) ? from.map((part, i) => [part, to[i]]) : [[from, to]];
  for (const [before, after] of pairs) {
    if (s.split(before).length !== 2) throw new Error("Unexpected NSIS template shape: " + name);
    s = s.replace(before, after);
  }
  const result = Buffer.from(s, "utf8");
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
