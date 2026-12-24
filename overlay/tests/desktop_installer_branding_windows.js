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
