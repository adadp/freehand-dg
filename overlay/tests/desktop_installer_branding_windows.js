// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
// Setup branding: Freehand DG Ribbon artwork on the wizard pages, with the installation and update identity unchanged.
const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const desktop = path.join(__dirname, "..", "desktop");
const config = require("../desktop/electron-builder.win.js");

function bmp(name) {
  const b = fs.readFileSync(path.join(desktop, "build", name));
  assert.equal(b.toString("latin1", 0, 2), "BM", `${name}: not a BMP`);
  return { size: b.length, offset: b.readUInt32LE(10), header: b.readUInt32LE(14), width: b.readInt32LE(18),
    height: b.readInt32LE(22), planes: b.readUInt16LE(26), bpp: b.readUInt16LE(28), compression: b.readUInt32LE(30) };
}

test("Setup and uninstall wizards use the Freehand DG Ribbon icon and artwork", () => {
  assert.equal(config.win.icon, "build/freehand-dg.ico");
  assert.equal(config.nsis.uninstallerIcon, undefined, "Installed apps DisplayIcon stays the app executable");
  assert.equal(config.nsis.installerSidebar, "build/installerSidebar.bmp");
  assert.equal(config.nsis.uninstallerSidebar, "build/installerSidebar.bmp");
  assert.equal(config.nsis.installerHeader, "build/installerHeader.bmp");
  assert.equal(config.nsis.oneClick, false, "sidebar and header images are used by the assisted installer");
  for (const name of ["freehand-dg.ico", "installerSidebar.bmp", "installerHeader.bmp"]) {
    assert.ok(fs.statSync(path.join(desktop, "build", name)).size > 0, name);
  }
});

test("wizard images are uncompressed 24-bit Windows BMPs of the sizes NSIS expects", () => {
  for (const [name, width, height] of [["installerSidebar.bmp", 164, 314], ["installerHeader.bmp", 150, 57]]) {
    const b = bmp(name);
    assert.equal(b.header, 40, `${name}: BITMAPINFOHEADER`);
    assert.equal(b.width, width, name);
    assert.equal(b.height, height, `${name}: bottom-up`);
    assert.equal(b.planes, 1, name);
    assert.equal(b.bpp, 24, name);
    assert.equal(b.compression, 0, `${name}: BI_RGB`);
    const stride = Math.ceil((width * 3) / 4) * 4;
    assert.equal(b.size, b.offset + stride * height, `${name}: pixel data size`);
  }
});

test("branding keeps the installation, shortcut and update identity of earlier releases", () => {
  assert.equal(config.appId, "io.github.saharben.freehand-windows");
  assert.equal(config.nsis.guid, undefined, "the NSIS uninstall GUID stays derived from appId");
  assert.equal(config.productName, "Freehand DG");
  assert.equal(config.extraMetadata.productName, "Freehand (Unofficial Windows)", "userData folder");
  assert.equal(config.win.executableName, "Freehand (Unofficial Windows)");
  assert.equal(config.win.artifactName, "Freehand-Unofficial-Windows-${version}-x64-Setup.${ext}");
  assert.equal(config.win.detectUpdateChannel, false);
  assert.equal(config.nsis.shortcutName, "Freehand DG");
  assert.equal(config.nsis.uninstallDisplayName, "Freehand DG");
  assert.equal(config.nsis.perMachine, false);
  assert.equal(config.publish[0].owner, "adadp");
  assert.equal(config.publish[0].repo, "freehand-dg");
  const include = fs.readFileSync(path.join(desktop, "build", "installer-dg.nsh"), "utf8");
  assert.match(include, /\$SMPROGRAMS\\Freehand \(Unofficial Windows\)\.lnk/);
  assert.match(include, /\$DESKTOP\\Freehand \(Unofficial Windows\)\.lnk/);
});

test("Installed apps Publisher and executable CompanyName are ADADP AI LTD; the copyright text is unchanged", () => {
  assert.deepEqual(config.extraMetadata.author, { name: "ADADP AI LTD" });
  assert.equal(config.copyright, "Copyright © 2026 Microsoft Corporation");
  assert.equal(config.win.publisherName, undefined, "unsigned build: electron-updater relies on the SHA-512 in latest.yml");
  const upstream = JSON.parse(fs.readFileSync(path.join(desktop, "package.json"), "utf8"));
  assert.equal(upstream.author, "Microsoft Corporation", "upstream package.json is not edited; the build overrides author");
});

test("a fresh per-user install defaults to %LOCALAPPDATA%\\Programs\\Adadp\\Freehand-DG", () => {
  const include = fs.readFileSync(path.join(desktop, "build", "installer-dg.nsh"), "utf8");
  const init = include.slice(include.indexOf("!macro customInit"));
  assert.ok(include.includes("!macro customInit"), "customInit sets the fresh default after initMultiUser");
  assert.match(init, /\$installMode == "CurrentUser"/);
  // only when no installation is recorded under the app id, per user or per machine
  assert.match(init, /ReadRegStr \$R7 HKCU "\${INSTALL_REGISTRY_KEY}" InstallLocation/);
  assert.match(init, /ReadRegStr \$R8 HKCU "\${UNINSTALL_REGISTRY_KEY}" UninstallString/);
  assert.match(init, /ReadRegStr \$R9 HKLM "\${INSTALL_REGISTRY_KEY}" InstallLocation/);
  assert.match(init, /ReadRegStr \$R9 HKLM "\${UNINSTALL_REGISTRY_KEY}" UninstallString/);
  // and only when $INSTDIR is still the stock default ending in \${APP_FILENAME}
  assert.ok(init.includes("$R7 == " + String.fromCharCode(34) + "\\${APP_FILENAME}"), "suffix check uses the stock default name");
  assert.match(init, /StrCpy \$INSTDIR "\$R8\\Adadp\\Freehand-DG"/);
  const hook = require("../desktop/build/shortcut-template.js");
  const edit = hook.edits.find((e) => e[0] === "assistedInstaller.nsh");
  assert.ok(edit, "the directory page check keeps the Adadp\\Freehand-DG folder");
  assert.match(edit[2], /Function instFilesPre/);
  assert.match(edit[3], /"\\Adadp\\Freehand-DG"/);
  assert.ok(edit[3].includes("StrCpy $INSTDIR " + String.fromCharCode(34) + "$INSTDIR\\${APP_FILENAME}"), "other folders still get the application sub-folder");
  assert.equal(config.nsis.perMachine, false);
  assert.equal(config.nsis.allowToChangeInstallationDirectory, true);
});

test("an upgrade keeps the folder recorded in InstallLocation", () => {
  const include = fs.readFileSync(path.join(desktop, "build", "installer-dg.nsh"), "utf8");
  const init = include.slice(include.indexOf("!macro customInit"));
  // the default changes only inside the "nothing recorded" branch, so initMultiUser's InstallLocation stays in $INSTDIR
  const guard = init.indexOf('\$R7 == ""');
  const change = init.indexOf("Adadp");
  assert.ok(guard > 0 && change > guard);
  assert.equal((init.match(/StrCpy \$INSTDIR/g) || []).length, 1);
  assert.match(include, /ReadRegStr \$R7 SHELL_CONTEXT "\${INSTALL_REGISTRY_KEY}" InstallLocation/);
  assert.match(include, /cannot change the existing installation directory during upgrade/);
});
