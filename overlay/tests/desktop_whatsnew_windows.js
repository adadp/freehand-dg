// What's new in the Windows build (desktop/windows/whatsnew.js, windows/whatsnew/): when it opens, what its checkbox
// means (as in ADADP CAB), the releases it lists in two sections and two languages, and its window.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { EventEmitter } = require("node:events");
const { test } = require("node:test");
const news = require("../desktop/windows/whatsnew");
const { decide, acknowledged, releasesSince, viewFor, compareVersions, loadReleases, whatsNewWords, WORDS } = news;
// Stage the actual production metadata in a disposable Node module, as the builder does.
const { latestRelease, installerURL, RELEASES } = (() => {
  const desktop = path.join(__dirname, "..", "desktop");
  const dir = fs.mkdtempSync(path.join(desktop, ".test-whatsnew-updater-"));
  try {
    const extraMetadata = require("../desktop/electron-builder.win").extraMetadata;
    fs.copyFileSync(path.join(desktop, "updates.js"), path.join(dir, "updates.js"));
    fs.writeFileSync(path.join(dir, "package.json"), JSON.stringify(extraMetadata));
    assert.equal(extraMetadata.freehandUpdateRepo, "adadp/freehand-dg");
    return require(path.join(dir, "updates.js"));
  } finally { fs.rmSync(dir, { recursive: true, force: true }); }
})();

const ROOT = path.join(__dirname, "..");
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), "utf8");
const item = (kind, en, he) => ({ kind, en, he });
const DATA = {
  upstream: { "0.1.5": { date: "2026-12-10", items: [item("security", "Terminal text is cleaned.", "טקסט בטרמינל מנוקה.")] },
    "0.1.4": { date: "2026-12-09", items: [item("added", "ACP.", "ACP.")] } },
  releases: [
    { version: "0.1.5-win.4", date: "2026-12-11", base: "0.1.5", baseIsNew: false, items: [item("added", "Startup options.", "אפשרויות הפעלה.")] },
    { version: "0.1.5-win.3", date: "2026-12-11", base: "0.1.5", baseIsNew: false, items: [item("added", "Updates.", "עדכונים.")] },
    { version: "0.1.5-win.1", date: "2026-12-10", base: "0.1.5", baseIsNew: true, items: [item("changed", "Based on v0.1.5.", "מבוסס על v0.1.5.")] },
    { version: "0.1.4-win.3", date: "2026-12-09", base: "0.1.4", baseIsNew: false, items: [item("fixed", "ACP fixes.", "תיקוני ACP.")] }],
};

test("versions of this build compare by upstream version, then by win number", () => {
  assert.equal(compareVersions("0.1.5-win.3", "0.1.5-win.4"), -1);
  assert.equal(compareVersions("0.1.5-win.10", "0.1.5-win.4"), 1);
  assert.equal(compareVersions("0.1.4-win.9", "0.1.5-win.1"), -1);
  assert.equal(compareVersions("0.1.5-win.4", "0.1.5-win.4"), 0);
});

test("What's new opens once after an update, again only if the box was ticked, never on a fresh install", () => {
  const current = "0.1.5-win.4";
  assert.deepEqual(decide({}, current), { show: false, fresh: true }, "a new install has nothing to catch up on");
  assert.deepEqual(decide({ theme: "dark" }, current), { show: true, from: "0.1.5-win.3" }, "an update from a build that kept no version");
  assert.deepEqual(decide({ whatsNew: { lastSeen: "0.1.5-win.3", showNextLaunch: false } }, current), { show: true, from: "0.1.5-win.3" });
  assert.deepEqual(decide({ whatsNew: { lastSeen: "0.1.4-win.2" } }, current), { show: true, from: "0.1.4-win.2" }, "skipped releases are all listed");
  assert.deepEqual(decide({ whatsNew: { lastSeen: current, showNextLaunch: false } }, current), { show: false });
  assert.deepEqual(decide({ whatsNew: { lastSeen: current, showNextLaunch: true, from: "0.1.5-win.3" } }, current), { show: true, from: "0.1.5-win.3" });
  assert.deepEqual(decide({ whatsNew: { lastSeen: "0.1.5-win.9" } }, current), { show: false }, "an older build over a newer one");
  assert.deepEqual(decide({ whatsNew: { lastSeen: "0.1.5-win.3", showNextLaunch: true, from: "0.1.4-win.1" } }, current), { show: true, from: "0.1.4-win.1" });
});

test("closing records the version as seen; the box (off every time) says whether it comes back, as in CAB", () => {
  const once = acknowledged({ lastSeen: "0.1.5-win.3", other: 1 }, "0.1.5-win.4", false, "0.1.5-win.3");
  assert.deepEqual(once, { lastSeen: "0.1.5-win.4", showNextLaunch: false, other: 1 });
  assert.equal(decide({ whatsNew: once }, "0.1.5-win.4").show, false);
  const again = acknowledged(once, "0.1.5-win.4", true, "0.1.5-win.3");
  assert.deepEqual(again, { lastSeen: "0.1.5-win.4", showNextLaunch: true, from: "0.1.5-win.3", other: 1 });
  assert.deepEqual(decide({ whatsNew: again }, "0.1.5-win.4"), { show: true, from: "0.1.5-win.3" });
  assert.equal("from" in acknowledged(again, "0.1.5-win.4", false), false, "unticking it forgets what to show again");
  assert.equal(decide({ whatsNew: acknowledged(again, "0.1.5-win.4", false) }, "0.1.5-win.4").show, false);
  assert.deepEqual(acknowledged(null, "0.1.5-win.4", false), { lastSeen: "0.1.5-win.4", showNextLaunch: false });
});

test("the releases since the one you came from, with the original FreeHand's changes only where upstream changed", () => {
  assert.deepEqual(releasesSince(DATA, "0.1.5-win.3", "0.1.5-win.4").map((r) => r.version), ["0.1.5-win.4"]);
  assert.deepEqual(releasesSince(DATA, "0.1.4-win.3", "0.1.5-win.4").map((r) => r.version), ["0.1.5-win.4", "0.1.5-win.3", "0.1.5-win.1"]);
  assert.deepEqual(releasesSince(DATA, null, "0.1.5-win.4").map((r) => r.version), ["0.1.5-win.4"]);
  assert.deepEqual(releasesSince(DATA, "0.1.5-win.4", "0.1.5-win.4").map((r) => r.version), ["0.1.5-win.4"], "never an empty window");
  const en = viewFor(DATA, { language: "en", current: "0.1.5-win.4", mode: "since", from: "0.1.4-win.3" });
  assert.deepEqual(en.releases.map((r) => [r.version, r.upstream.isNew]), [["0.1.5-win.4", false], ["0.1.5-win.3", false], ["0.1.5-win.1", true]]);
  assert.deepEqual(en.releases[2].upstream.items, [{ kind: "security", text: "Terminal text is cleaned." }]);
  assert.deepEqual(en.releases[0].upstream.items, []);
  assert.equal(en.releases[0].port[0].text, "Startup options.");
  const zhData = structuredClone(DATA);
  zhData.releases[0].items[0].zh = "启动选项。";
  const zh = viewFor(zhData, { language: "zh-CN", current: "0.1.5-win.4", mode: "all" });
  assert.deepEqual(zh.releases[0].port[0], { kind: "added", text: "启动选项。" });
  assert.deepEqual(zh.releases[2].upstream.items[0], { kind: "security", text: "Terminal text is cleaned.", lang: "en" });
  const he = viewFor(DATA, { language: "he", current: "0.1.5-win.4", mode: "all" });
  assert.equal(he.releases.length, 4);
  assert.equal(he.releases[0].port[0].text, "אפשרויות הפעלה.");
  assert.equal(he.releases[2].upstream.items[0].text, "טקסט בטרמינל מנוקה.");
  assert.equal(viewFor(DATA, { language: "en", current: "0.1.5-win.3", mode: "all" }).releases[0].version, "0.1.5-win.3", "nothing newer than this version");
});

test("the bundled notes are valid, in both languages, for every release", () => {
  const file = path.join(ROOT, "desktop", "windows", "whatsnew", "releases.json");
  if (!fs.existsSync(file)) return;                   // copied in from the repository by the build
  const data = loadReleases(file);
  assert.ok(data.releases.length >= 10);
  for (const r of data.releases) {
    assert.ok(r.items.length > 0, r.version);
    for (const i of r.items) { assert.ok(["security", "added", "changed", "fixed"].includes(i.kind)); assert.ok(i.en && /[\u0590-\u05ff]/.test(i.he), `${r.version}: ${i.en}`); }
    if (r.baseIsNew) assert.ok(data.upstream[r.base].items.length > 0, r.base);
  }
  assert.deepEqual(data.releases.map((r) => r.version), [...data.releases.map((r) => r.version)].sort((a, b) => compareVersions(b, a)));
  assert.deepEqual(loadReleases("/no/such/file"), { upstream: {}, releases: [] });
});

function fakeWindows() {
  const made = [], handlers = {};
  class BrowserWindow extends EventEmitter {
    constructor(options) { super(); this.options = options; this.visible = false; this.destroyed = false;
      this.webContents = Object.assign(new EventEmitter(), { setWindowOpenHandler() {} }); made.push(this); }
    setMenuBarVisibility() {}
    async loadFile(file, options) { this.loaded = { file, options }; this.emit("ready-to-show"); }
    show() { this.visible = true; } focus() {} isDestroyed() { return this.destroyed; } isVisible() { return this.visible; }
    close() { this.emit("close"); this.destroyed = true; this.emit("closed"); }
  }
  return { BrowserWindow, ipcMain: { handle: (name, fn) => { handlers[name] = fn; } }, handlers, made };
}

test("the window opens hidden in the theme's colour, in Hebrew right to left, and closing it records what the box says", async () => {
  const { BrowserWindow, ipcMain, handlers, made } = fakeWindows();
  let state = { theme: "omarchy", whatsNew: { lastSeen: "0.1.5-win.3" } };
  const make = (language) => news.createWhatsNewWindow({ BrowserWindow, ipcMain, nativeTheme: { shouldUseDarkColors: false },
    pageTheme: async () => "omarchy", language: () => language, currentVersion: "0.1.5-win.4", data: DATA,
    readState: () => state, remember: (changes) => { state = { ...state, ...changes }; } });
  const win = make("he");
  const w = await win.open({ mode: "since", from: "0.1.5-win.3" });
  assert.equal(made[0].options.show, false);
  assert.equal(made[0].options.backgroundColor, "#1a1b26");
  assert.equal(made[0].options.title, whatsNewWords("he").windowTitle);
  assert.deepEqual(made[0].loaded.options.query, { theme: "dark", palette: "omarchy", lang: "he", dir: "rtl" });
  assert.match(made[0].loaded.file, /whatsnew[\\/]whatsnew\.html$/);
  const event = { sender: w.webContents };
  const loaded = await handlers["whatsnew-load"](event);
  assert.equal(loaded.words.dir, "rtl");
  assert.equal(loaded.words.showAgain, "להציג שוב בהפעלה הבאה");
  // the same window as Help -> What's new: every release in the left panel, the newest first (and selected by the page)
  assert.deepEqual(loaded.view.releases.map((r) => r.version), ["0.1.5-win.4", "0.1.5-win.3", "0.1.5-win.1", "0.1.4-win.3"]);
  assert.equal(loaded.view.mode, "all");
  await assert.rejects(async () => handlers["whatsnew-load"]({ sender: {} }), /Untrusted window/);
  assert.equal(w.visible, false, "shown when its page has drawn");
  await handlers["whatsnew-ready"](event);
  assert.equal(w.visible, true);
  assert.equal(await win.open(), w, "a second request brings the open window forward");
  assert.equal(made.length, 1);
  w.webContents.emit("before-input-event", { preventDefault() {} }, { type: "keyDown", key: "Escape" });
  assert.equal(w.destroyed, true);
  assert.deepEqual(state.whatsNew, { lastSeen: "0.1.5-win.4", showNextLaunch: false });
  assert.equal(state.theme, "omarchy", "the rest of the state is kept");
  // ticked: it comes back at the next launch, with the same releases
  const second = await win.open({ mode: "since", from: "0.1.5-win.3" });
  await handlers["whatsnew-again"]({ sender: second.webContents }, true);
  second.close();
  assert.deepEqual(state.whatsNew, { lastSeen: "0.1.5-win.4", showNextLaunch: true, from: "0.1.5-win.3" });
  // opened again from Help: the box is off again, and closing it un-ticks it
  const third = await win.open({ mode: "all" });
  third.close();
  assert.deepEqual(state.whatsNew, { lastSeen: "0.1.5-win.4", showNextLaunch: false });
  // the page's Esc goes through the main process: noted, then closed
  const fourth = await win.open({ mode: "since", from: "0.1.5-win.3" });
  state = { ...state, whatsNew: { lastSeen: "0.1.5-win.3", showNextLaunch: false } };
  await handlers["whatsnew-close"]({ sender: fourth.webContents });
  assert.equal(fourth.destroyed, true);
  assert.deepEqual(state.whatsNew, { lastSeen: "0.1.5-win.4", showNextLaunch: false });
  // a window that goes without a "close" event (it was destroyed) is still noted, from "closed"
  const fifth = await win.open({ mode: "since", from: "0.1.5-win.3" });
  state = { ...state, whatsNew: { lastSeen: "0.1.5-win.3", showNextLaunch: false } };
  fifth.destroyed = true; fifth.emit("closed");
  assert.deepEqual(state.whatsNew, { lastSeen: "0.1.5-win.4", showNextLaunch: false });
  await assert.rejects(async () => handlers["whatsnew-close"]({ sender: {} }), /Untrusted window/);
  const en = await make("en").open();
  assert.equal(made.at(-1).options.title, "What's new in Freehand DG");
  assert.equal(made.at(-1).options.backgroundColor, "#1a1b26");
  en.close();
});

test("every word of the window has Hebrew, and the menu, the page and the build use it", () => {
  for (const key of Object.keys(WORDS)) assert.notEqual(whatsNewWords("he")[key], WORDS[key], key);
  assert.equal(whatsNewWords("en").showAgain, "Show again on next launch");
  assert.equal(whatsNewWords("en").title, "What\x27s new in Freehand DG");
  assert.equal(whatsNewWords("en").windowTitle, "What\x27s new in Freehand DG");
  const main = read("desktop", "main.js");
  assert.match(main, /label: t\("What's new"\), click: \(\) => openWhatsNew\(\)/);
  assert.match(main, /whatsNewStart = news\.decide\(readState\(\), app\.getVersion\(\)\)/);
  assert.match(main, /openWhatsNew\(\{ mode: "since", from: start\.from \}\)/);   // still passed: it only says what closing remembers
  for (const page of ["about/about", "manual/viewer", "update/update", "whatsnew/whatsnew"]) {
    assert.match(read("desktop", "windows", page + ".html"), /shared\/palette\.css/, page);
  }
  assert.match(main, /ipcMain\.handle\("open-whats-new"/);
  assert.ok(read("desktop", "preload.js").includes('openWhatsNew: process.platform === "win32"'));
  const builder = read("desktop", "electron-builder.win.js");
  for (const file of ["windows/whatsnew.js", "windows/whatsnew/**/*"]) assert.ok(builder.includes(`"${file}"`), file);
  const html = read("desktop", "windows", "whatsnew", "whatsnew.html");
  assert.match(html, /default-src 'none'/);
  assert.match(html, /shared\/boot\.js[\s\S]*<\/head>/);
  assert.doesNotMatch(html, /<button/, "no Close button: Esc and the title bar close it");
  assert.match(read("desktop", "windows", "whatsnew", "whatsnew.js"), /event\.key === "Escape"/);
  assert.match(read("src", "freehand", "web", "workbench.js"), /desktop\?\.openWhatsNew/);
  assert.match(read(".gitignore"), /desktop\/windows\/whatsnew\/releases\.json/);
});

test("visible scrollbars share one arrowless style without overriding hidden bars", () => {
  // Non-auto standard properties suppress Chromium’s custom scrollbar pseudo-elements.
  // Assert equal renderer styles and keep intentional hidden scrollbars distinct.
  const primary = read("src", "freehand", "web", "themes.css");
  const auxiliary = read("desktop", "windows", "shared", "palette.css");
  const rules = (css) => css.split("@media (forced-colors: none) {").at(-1).trim();
  for (const css of [primary, auxiliary]) {
    assert.match(css, /@media \(forced-colors: none\) \{/);
    assert.match(rules(css), /\*::-webkit-scrollbar \{ width: 5px; height: 5px; \}/);
    assert.match(rules(css), /\*::-webkit-scrollbar-button \{ display: none; \}/);
  }
  assert.equal(rules(primary), rules(auxiliary));
  for (const css of [primary, auxiliary, read("src", "freehand", "web", "app.css"),
    read("src", "freehand", "web", "panels.css"), read("desktop", "windows", "whatsnew", "whatsnew.css")]) {
    assert.doesNotMatch(css.replace(/\/\*[\s\S]*?\*\//g, ""), /scrollbar-(?:width:\s*thin|color:)/);
  }
  assert.match(read("src", "freehand", "web", "app.css"), /\.timeline-marks \{[^}]*scrollbar-width: none/);
});

test("a 0.1.5-win.3 app, with the new flow, finds 0.1.5-win.4 and its installer", () => {
  const name = "Freehand-Unofficial-Windows-0.1.5-win.4-x64-Setup.exe";
  const release = { tag_name: "v0.1.5-win.4", draft: false, prerelease: false, body: "x",
    assets: [{ name, browser_download_url: `${RELEASES}/download/v0.1.5-win.4/${name}` }] };
  for (const channel of ["preview", "stable"]) assert.equal(latestRelease([release], "0.1.5-win.3", channel), release);
  assert.equal(latestRelease([release], "0.1.5-win.4", "preview"), null);
  assert.equal(installerURL(release, "win32", "x64", ""), `${RELEASES}/download/v0.1.5-win.4/${name}`);
});

test("automatic news waits for the renderer's actual splash completion, not elapsed wall time", async () => {
  const { afterStartupAnimation } = news;
  let active = true, callback, disconnected = false, timerCallback;
  const root = { classList: { contains: () => active } };
  const parent = { isDestroyed: () => false, webContents: { executeJavaScript: source =>
    require("node:vm").runInNewContext(source, {
      document: { documentElement: root },
      MutationObserver: class { constructor(fn) { callback = fn; } observe() {} disconnect() { disconnected = true; } },
      setTimeout: fn => { timerCallback = fn; return 1; }, clearTimeout() {}
    }) } };
  let completed = false;
  const wait = afterStartupAnimation(parent).then(v => { completed = true; return v; });
  await Promise.resolve();
  assert.equal(completed, false);
  callback(); // unrelated root class changes cannot open news
  await Promise.resolve();
  assert.equal(completed, false);
  active = false;
  callback();
  assert.equal(await wait, true);
  assert.equal(disconnected, true);
  assert.equal(await afterStartupAnimation(parent), true); // reduced motion/skip
  active = true;
  const stalled = afterStartupAnimation(parent);
  timerCallback();
  assert.equal(await stalled, false);
  assert.equal(await afterStartupAnimation({ isDestroyed: () => true }), false);
  assert.equal(await afterStartupAnimation({ isDestroyed: () => false, webContents:{executeJavaScript: async () => {throw Error("closed")}} }), false);
});
