// Help -> About Freehand DG in the unofficial Windows build (desktop/windows/about.js).
const assert = require("node:assert/strict");
const { test } = require("node:test");
const path = require("node:path");
const { aboutInfo, noticeFiles, showAbout, upstreamOf, DISCLAIMER } = require("../desktop/windows/about.js");

const pkg = { productName: "Freehand (Unofficial Windows)", freehandUpdateRepo: "adadp/freehand-dg",
  freehandUpstream: { tag: "v0.1.3", commit: "0123456789abcdef0123456789abcdef01234567" } };
const versions = { electron: "39.0.0", chrome: "142.0.0.0", node: "22.20.0" };

test("the upstream version is the Windows version without -win.<n>", () => {
  assert.equal(upstreamOf("0.1.3-win.2"), "0.1.3");
  assert.equal(upstreamOf("0.2.0-beta.1.win.4"), "0.2.0-beta.1");
  assert.equal(upstreamOf("0.1.3"), "0.1.3");
});

test("About names both versions, identifies independent maintenance and Microsoft non-affiliation, links the repository and the licenses", () => {
  const info = aboutInfo(pkg, "0.1.3-win.2", versions);
  assert.equal(info.title, "About Freehand DG");
  assert.equal(info.message, "Freehand DG 0.1.3-win.2");
  assert.match(info.detail, /microsoft\/FreeHand v0\.1\.3 \(commit 0123456789ab\)/);
  assert.ok(info.detail.includes(DISCLAIMER));
  assert.equal(DISCLAIMER, "Freehand DG is an independent Windows edition based on Microsoft FreeHand, maintained by ADADP AI LTD. It is not affiliated with, sponsored by, or endorsed by Microsoft.");
  assert.match(info.detail, /https:\/\/github\.com\/adadp\/freehand-dg/);
  assert.match(info.detail, /Electron 39\.0\.0 · Chromium 142\.0\.0\.0 · Node\.js 22\.20\.0/);
  assert.match(info.detail, /Copyright \(c\) Microsoft Corporation, MIT License/);
  assert.match(info.detail, /Copyright \(c\) 2026 ADADP AI LTD, MIT License/);
  assert.deepEqual(info.buttons, ["OK", "Open repository", "License and notices", "Third-party notices"]);
});

test("without build metadata the upstream tag comes from the version and a bad repository is not linked", () => {
  const info = aboutInfo({ freehandUpdateRepo: "evil.example/../x y" }, "0.1.4-win.1", {});
  assert.match(info.detail, /microsoft\/FreeHand v0\.1\.4 with/);
  assert.equal(info.repoUrl, "https://github.com/adadp/freehand-dg");
});

test("each button opens what it says, from the install folder", async () => {
  const dir = path.join("C:", "Users", "sam", "AppData", "Local", "Programs", "freehand");
  const files = noticeFiles(dir);
  assert.equal(files.thirdParty, path.join(dir, "THIRD_PARTY_NOTICES.txt"));
  for (const [response, expected] of [[0, []], [1, ["url https://github.com/adadp/freehand-dg"]],
    [2, [`path ${files.license}`]], [3, [`path ${files.thirdParty}`, `path ${files.chromium}`]]]) {
    const opened = [];
    let shown;
    const dialog = { showMessageBox: async (win, options) => { shown = options; return { response }; } };
    const shell = { openExternal: async (u) => opened.push(`url ${u}`), openPath: async (p) => opened.push(`path ${p}`) };
    assert.equal(await showAbout({ dialog, shell, win: null, pkg, version: "0.1.3-win.2", installDir: dir,
      fileExists: () => true }), response);
    assert.equal(shown.type, "info");
    assert.equal(shown.title, "About Freehand DG");
    assert.deepEqual(opened, expected);
  }
});

// Since 0.1.5-win.2 About is a window of its own (desktop/windows/about/), in the page's theme and language
const { EventEmitter } = require("node:events");
const fs = require("node:fs");
const { aboutContent, createAbout } = require("../desktop/windows/about.js");
function fakeWindows() {
  const made = [], handlers = {};
  class BrowserWindow extends EventEmitter {
    constructor(options) { super(); this.options = options; this.visible = false; this.destroyed = false;
      this.webContents = Object.assign(new EventEmitter(), { setWindowOpenHandler() {} }); made.push(this); }
    setMenuBarVisibility() {}
    async loadFile(file, options) { this.loaded = { file, options }; this.emit("ready-to-show"); }
    setContentSize(w, h) { this.size = [w, h]; }
    show() { this.visible = true; } focus() {} isDestroyed() { return this.destroyed; } isVisible() { return this.visible; }
    close() { this.destroyed = true; this.emit("closed"); }
  }
  return { BrowserWindow, ipcMain: { handle: (name, fn) => { handlers[name] = fn; } }, handlers, made };
}

test("About shows the same facts in its own window, translated, with the Windows port's copyright first", () => {
  const en = aboutContent(pkg, "0.1.3-win.2", versions, "en");
  assert.equal(en.dir, "ltr");
  assert.equal(en.title, "About Freehand DG");
  assert.equal(en.product, "Freehand DG");
  assert.equal(en.version, "0.1.3-win.2");
  assert.deepEqual(en.rows.map((r) => r[0]), ["Version", "Delivery Guard", "Upstream version", "Repository and updates", "Runtime"]);
  assert.match(en.rows[2][1], /microsoft\/FreeHand v0\.1\.3 \(commit 0123456789ab\)/);
  assert.equal(en.rows[3][1], "https://github.com/adadp/freehand-dg");
  assert.equal(en.note, DISCLAIMER);
  assert.match(en.copyright[0], /Copyright \(c\) 2026 ADADP AI LTD, MIT License/);
  assert.equal(en.close, undefined);                 // no Close button: Esc and the title bar's close button
  const he = aboutContent(pkg, "0.1.3-win.2", versions, "he");
  assert.equal(he.dir, "rtl");
  assert.equal(he.title, "אודות Freehand DG");
  assert.match(he.rows[2][1], /microsoft\/FreeHand v0\.1\.3 \(קומיט \u20660123456789ab\u2069\)/);
});

test("the About window opens hidden in the theme's colour, wide, at the height of its page, closes with Esc, and its links open what they say", async () => {
  const { BrowserWindow, ipcMain, handlers, made } = fakeWindows();
  const opened = [];
  const shell = { openExternal: async (u) => opened.push(`url ${u}`), openPath: async (p) => opened.push(`path ${p}`) };
  const dir = path.join("C:", "Program Files", "Freehand");
  const about = createAbout({ BrowserWindow, ipcMain, shell, nativeTheme: { shouldUseDarkColors: false },
    pageTheme: async () => "omarchy", language: () => "he", pkg, version: "0.1.3-win.2", installDir: dir,
    fileExists: () => false, versions });
  const win = await about.open();
  assert.equal(made[0].options.show, false);
  assert.equal(made[0].options.backgroundColor, "#1a1b26");
  assert.equal(made[0].options.title, "אודות Freehand DG");
  assert.deepEqual(made[0].loaded.options.query, { theme: "dark", palette: "omarchy", lang: "he", dir: "rtl" });
  assert.match(made[0].loaded.file, /about[\\/]about\.html$/);
  assert.ok(made[0].options.width >= 700 && made[0].options.useContentSize, "wide enough that a line does not break for a word or two");
  assert.equal(win.visible, false);                   // shown once the page has its height
  const event = { sender: win.webContents };
  await assert.rejects(async () => handlers["about-fit"]({ sender: {} }, 400), /Untrusted window/);
  await handlers["about-fit"](event, 431);
  assert.deepEqual(win.size, [made[0].options.width, 431]);
  assert.equal(win.visible, true);
  await handlers["about-fit"](event, 5000);           // bounded
  assert.deepEqual(win.size, [made[0].options.width, 760]);
  assert.equal((await handlers["about-load"](event)).dir, "rtl");
  await assert.rejects(async () => handlers["about-load"]({ sender: {} }), /Untrusted window/);
  await handlers["about-action"](event, "repo");
  await handlers["about-action"](event, "license");
  await handlers["about-action"](event, "third-party");
  assert.deepEqual(opened, ["url https://github.com/adadp/freehand-dg", `path ${path.join(dir, "NOTICE-UNOFFICIAL.txt")}`,
    `path ${path.join(dir, "THIRD_PARTY_NOTICES.txt")}`]);
  let prevented = false;                              // Esc, before the page has its own listener
  win.webContents.emit("before-input-event", { preventDefault: () => { prevented = true; } }, { type: "keyDown", key: "Escape" });
  assert.equal(prevented, true);
  assert.equal(win.destroyed, true);
  const again = await about.open();                   // a new one after it was closed
  assert.equal(made.length, 2);
  await handlers["about-action"]({ sender: again.webContents }, "close");
  assert.equal(again.destroyed, true);
});

test("Help -> About Freehand DG opens the window; the page can open it too", () => {
  const main = fs.readFileSync(path.join(__dirname, "..", "desktop", "main.js"), "utf8");
  assert.match(main, /label: t\("About Freehand DG"\), click: \(\) => openAbout\(\)/);
  assert.match(main, /ipcMain\.handle\("open-about"/);
  const html = fs.readFileSync(path.join(__dirname, "..", "desktop", "windows", "about", "about.html"), "utf8");
  assert.doesNotMatch(html, /data-action="close"|id="close"/);   // no Close button at the bottom
  assert.match(html, /data-action="repo"/);
  assert.match(html, /default-src 'none'/);
  const page = fs.readFileSync(path.join(__dirname, "..", "desktop", "windows", "about", "about.js"), "utf8");
  assert.match(page, /event\.key === "Escape"/);
  assert.match(page, /freehandAbout\.fit\(/);
  assert.match(page, /info\.note\.split\(/, "the disclaimer is a sentence per line");
  const css = fs.readFileSync(path.join(__dirname, "..", "desktop", "windows", "about", "about.css"), "utf8");
  assert.doesNotMatch(css, /\.primary|footer/);
});

test("Freehand DG is the displayed installed product; stable installer identity is unchanged", () => {
  const info = aboutContent({ ...pkg, freehandDisplayName: "Freehand DG" }, "0.1.6-win.1", versions, "en");
  assert.equal(info.product, "Freehand DG");
  assert.ok(info.rows.some(r => r[0] === "Installed product" && r[1] === "Freehand DG"));
  assert.ok(info.rows.some(r => r[0] === "Delivery Guard" && r[1] === "0.3.0"));
  const config = require("../desktop/electron-builder.win.js");
  assert.equal(config.productName, "Freehand DG");
  assert.equal(config.win.executableName, pkg.productName);
  assert.equal(config.extraMetadata.productName, pkg.productName);
  assert.equal(config.nsis.uninstallDisplayName, "Freehand DG");
  assert.equal(config.nsis.shortcutName, "Freehand DG");
  assert.equal(config.nsis.createDesktopShortcut, false);
  assert.equal(config.nsis.createStartMenuShortcut, false);
  assert.equal(config.nsis.include, "build/installer-dg.nsh");
  assert.equal(config.extraMetadata.freehandDisplayName, "Freehand DG");
  assert.equal(config.appId, "io.github.saharben.freehand-windows");
  assert.equal(config.publish[0].repo, "freehand-dg");
  assert.equal(config.win.icon, "build/freehand-dg.ico");
});
