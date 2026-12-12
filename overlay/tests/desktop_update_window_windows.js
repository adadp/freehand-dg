// The unofficial Windows build's updates since 0.1.5-win.3 (desktop/windows/updater.js, windows/updatewindow.js,
// windows/update/): the two switches and their defaults, the quiet schedule, the states the update window shows,
// install on restart or quit only once the local service is idle and stopped, and that a build with the old flow
// (0.1.5-win.2) still finds the new release the way it always did.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { EventEmitter } = require("node:events");
const { test } = require("node:test");
const { createWindowsUpdates, updateSettings, releaseNotes, EVERY_MS } = require("../desktop/windows/updater");
const { createUpdateWindow, updateWords, WORDS } = require("../desktop/windows/updatewindow");
const { latestRelease, installerNames, installerURL, RELEASES } = require("../desktop/updates");

const ROOT = path.join(__dirname, "..");
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), "utf8");
const NAME = "Freehand-Unofficial-Windows-0.1.5-win.3-x64-Setup.exe";
const release = { tag_name: "v0.1.5-win.3", draft: false, prerelease: false, body: "## Changed\r\n- Updates in the app.\n\n\n\n<!-- x -->",
  assets: [{ name: NAME, browser_download_url: `${RELEASES}/download/v0.1.5-win.3/${NAME}` }] };

function fakeEngine({ metadata = true, failDownload = false } = {}) {
  const engine = new EventEmitter();
  Object.assign(engine, { feeds: [], installs: [], downloads: 0,
    setFeedURL(feed) { this.feeds.push(feed); },
    async checkForUpdates() {
      return metadata ? { isUpdateAvailable: true, updateInfo: { version: "0.1.5-win.3", files: [{ url: NAME, sha512: "x" }] } } : null;
    },
    async downloadUpdate() {
      this.downloads += 1;
      this.emit("download-progress", { percent: 41.6, transferred: 62e6, total: 150e6 });
      if (failDownload) { this.emit("error", new Error("net::ERR_CONNECTION_RESET")); throw new Error("net::ERR_CONNECTION_RESET"); }
    },
    quitAndInstall(silent, runAfter) { this.installs.push([silent, runAfter]); } });
  return engine;
}

function setup({ saved = {}, busy = false, engine = fakeEngine(), found = [release], scheduled = true } = {}) {
  let state = { updates: saved };
  const calls = [], seen = [], timers = { made: [] };
  Object.assign(timers, {
    setTimeout: (fn, ms) => { const id = { fn, ms, kind: "timeout" }; timers.made.push(id); return id; },
    setInterval: (fn, ms) => { const id = { fn, ms, kind: "interval" }; timers.made.push(id); return id; },
    clearTimeout: (id) => { timers.made = timers.made.filter((t) => t !== id); },
    clearInterval: (id) => { timers.made = timers.made.filter((t) => t !== id); },
  });
  const updates = createWindowsUpdates({ currentVersion: "0.1.5-win.2", channel: "preview", getUpdater: () => engine,
    releases: async () => found, readState: () => state, remember: (changes) => { state = { ...state, ...changes }; },
    callService: async (route) => { calls.push(route); return route === "/api/ping" ? { busy } : {}; },
    saveDrafts: async () => calls.push("drafts"), recoverService: async () => calls.push("recover"),
    onState: (view) => seen.push(view.phase), timers, scheduled });
  return { updates, engine, calls, seen, timers, state: () => state };
}
const settle = () => new Promise((r) => setImmediate(r));

test("both switches are on unless turned off, and are kept in the app's state", () => {
  assert.deepEqual(updateSettings({}), { autoCheck: true, autoDownload: true });
  assert.deepEqual(updateSettings(null), { autoCheck: true, autoDownload: true });
  assert.deepEqual(updateSettings({ updates: { autoDownload: false } }), { autoCheck: true, autoDownload: false });
  const { updates, state } = setup();
  assert.deepEqual(updates.configure({ autoDownload: false }), { autoCheck: true, autoDownload: false });
  assert.deepEqual(state().updates, { autoCheck: true, autoDownload: false });
  updates.configure({ autoCheck: "yes" });             // not a boolean: unchanged
  assert.deepEqual(state().updates, { autoCheck: true, autoDownload: false });
});

test("a quiet check at startup and every four hours, only while automatic checks are on", () => {
  const on = setup();
  assert.equal(on.updates.schedule(), true);
  assert.deepEqual(on.timers.made.map((t) => [t.kind, t.ms]), [["timeout", 15000], ["interval", EVERY_MS]]);
  assert.equal(EVERY_MS, 4 * 60 * 60 * 1000);
  on.updates.configure({ autoCheck: false });          // turned off: the timers go
  assert.equal(on.timers.made.length, 0);
  on.updates.configure({ autoCheck: true });
  assert.equal(on.timers.made.length, 2);
  assert.equal(setup({ saved: { autoCheck: false } }).updates.schedule(), false);
  assert.equal(setup({ scheduled: false }).updates.schedule(), false);   // development and smoke builds
});

test("up to date, then an update found and downloaded quietly, with its notes and progress", async () => {
  const none = setup({ found: [] });
  assert.equal((await none.updates.check()).phase, "none");
  const auto = setup();
  await auto.updates.check();
  await settle(); await settle();
  assert.deepEqual(auto.seen, ["checking", "available", "downloading", "downloading", "ready"]);
  const view = auto.updates.state();
  assert.equal(view.phase, "ready");
  assert.equal(view.version, "0.1.5-win.3");
  assert.equal(view.notes, "## Changed\n- Updates in the app.");
  assert.equal(view.url, `${RELEASES}/tag/v0.1.5-win.3`);
  assert.equal(auto.engine.feeds[0].url, `${RELEASES}/download/v0.1.5-win.3/`);   // latest.yml of that release
  assert.equal(auto.engine.autoInstallOnAppQuit, false, "not installed on quit before the service is stopped");
  assert.equal((await auto.updates.check()).phase, "ready", "a ready update is not checked again");
});

test("with automatic downloads off, the update waits for Download", async () => {
  const manual = setup({ saved: { autoDownload: false } });
  assert.equal((await manual.updates.check({ interactive: true })).phase, "available");
  await settle();
  assert.equal(manual.engine.downloads, 0);
  assert.equal((await manual.updates.download()).phase, "ready");
  assert.equal(manual.engine.downloads, 1);
  const later = setup({ saved: { autoDownload: false } });  // turning automatic downloads on downloads it
  await later.updates.check();
  later.updates.configure({ autoDownload: true });
  await settle(); await settle();
  assert.equal(later.updates.state().phase, "ready");
});

test("what went wrong is shown with the download page, and the download can be tried again", async () => {
  const broken = setup({ engine: fakeEngine({ metadata: false }) });
  const view = await broken.updates.check({ interactive: true });
  assert.equal(view.phase, "error");
  assert.equal(view.reason, "check");
  assert.equal(view.download, `${RELEASES}/download/v0.1.5-win.3/${NAME}`);
  const reset = setup({ engine: fakeEngine({ failDownload: true }) });
  await reset.updates.check();
  await settle(); await settle();
  assert.equal(reset.updates.state().phase, "error");
  assert.equal(reset.updates.state().reason, "download");
  const offline = setup();
  offline.updates.check();
  const failing = createWindowsUpdates({ currentVersion: "0.1.5-win.2", getUpdater: fakeEngine, releases: async () => { throw new Error("offline"); },
    readState: () => ({}), remember: () => {}, callService: async () => ({}), saveDrafts: async () => {} });
  assert.equal((await failing.check()).phase, "error");
});

test("Restart to update installs silently and opens Freehand again, once the service is idle and stopped", async () => {
  const busy = setup({ busy: true });
  await busy.updates.check(); await settle(); await settle();
  const waiting = await busy.updates.restart();
  assert.equal(waiting.phase, "ready");
  assert.equal(waiting.busy, true);
  assert.deepEqual(busy.engine.installs, []);
  assert.ok(!busy.calls.includes("/api/shutdown"));
  const idle = setup();
  await idle.updates.check(); await settle(); await settle();
  assert.equal((await idle.updates.restart()).phase, "installing");
  assert.deepEqual(idle.calls, ["/api/ping", "drafts", "/api/shutdown"]);
  assert.deepEqual(idle.engine.installs, [[true, true]]);
});

test("a downloaded update is installed as Freehand quits, unless the service is busy", async () => {
  const idle = setup();
  await idle.updates.check(); await settle(); await settle();
  let prevented = false, quits = 0;
  const event = { preventDefault: () => { prevented = true; } };
  assert.equal(idle.updates.beforeQuit(event, () => { quits += 1; }), true);
  assert.equal(prevented, true);
  for (let i = 0; i < 5; i++) await settle();
  assert.equal(quits, 1);
  assert.equal(idle.engine.autoInstallOnAppQuit, true);
  assert.deepEqual(idle.calls, ["/api/ping", "drafts", "/api/shutdown"]);
  assert.equal(idle.updates.beforeQuit({ preventDefault() { throw new Error("not again"); } }, () => {}), false);
  const busy = setup({ busy: true });
  await busy.updates.check(); await settle(); await settle();
  busy.updates.beforeQuit({ preventDefault() {} }, () => {});
  for (let i = 0; i < 5; i++) await settle();
  assert.equal(busy.engine.autoInstallOnAppQuit, false);
  assert.ok(!busy.calls.includes("/api/shutdown"));
  const nothing = setup({ found: [] });
  await nothing.updates.check();
  assert.equal(nothing.updates.beforeQuit({ preventDefault() { throw new Error("no"); } }, () => {}), false);
});

function fakeWindows() {
  const made = [], handlers = {};
  class BrowserWindow extends EventEmitter {
    constructor(options) { super(); this.options = options; this.visible = false; this.destroyed = false; this.sent = [];
      this.webContents = Object.assign(new EventEmitter(), { setWindowOpenHandler() {}, send: (...a) => this.sent.push(a) }); made.push(this); }
    setMenuBarVisibility() {}
    async loadFile(file, options) { this.loaded = { file, options }; this.emit("ready-to-show"); }
    setContentSize(w, h) { this.size = [w, h]; }
    show() { this.visible = true; } focus() {} isDestroyed() { return this.destroyed; } isVisible() { return this.visible; }
    close() { this.destroyed = true; this.emit("closed"); }
  }
  return { BrowserWindow, ipcMain: { handle: (name, fn) => { handlers[name] = fn; } }, handlers, made };
}

test("the update window opens hidden in the theme's colour, in Hebrew right to left, checks, and does what its buttons say", async () => {
  const { BrowserWindow, ipcMain, handlers, made } = fakeWindows();
  const asked = [], opened = [];
  let view = { phase: "error", detail: "Missing update for this computer", url: `${RELEASES}/tag/v0.1.5-win.3`, download: "https://evil.example/x.exe" };
  const updates = { state: () => view, check: async (o) => asked.push(["check", o]), download: async () => asked.push("download"),
    restart: async () => asked.push("restart") };
  const win = createUpdateWindow({ BrowserWindow, ipcMain, shell: { openExternal: async (u) => opened.push(u) },
    nativeTheme: { shouldUseDarkColors: true }, pageTheme: async () => "", language: () => "he", updates });
  const w = await win.open();
  assert.equal(made[0].options.show, false);
  assert.equal(made[0].options.backgroundColor, "#0f0f11");
  assert.equal(made[0].options.title, "עדכון תוכנה");
  assert.deepEqual(made[0].loaded.options.query, { theme: "dark", palette: "", lang: "he", dir: "rtl" });
  assert.match(made[0].loaded.file, /update[\\/]update\.html$/);
  assert.equal(w.visible, false);                     // shown once its page has the height of what it shows
  assert.deepEqual(asked, [["check", { interactive: true }]]);
  const event = { sender: w.webContents };
  await handlers["update-fit"](event, 300);
  assert.deepEqual(w.size, [made[0].options.width, 300]);
  assert.equal(w.visible, true);
  await handlers["update-fit"](event, 9000);
  assert.deepEqual(w.size, [made[0].options.width, 560]);
  const loaded = await handlers["update-load"](event);
  assert.equal(loaded.words.dir, "rtl");
  assert.equal(loaded.words.restart, "הפעלה מחדש לעדכון");
  assert.equal(loaded.state.detail, "חסר עדכון למחשב הזה");
  await assert.rejects(async () => handlers["update-load"]({ sender: {} }), /Untrusted window/);
  await handlers["update-action"](event, "download");
  await handlers["update-action"](event, "restart");
  await handlers["update-action"](event, "notes");
  assert.equal(await handlers["update-action"](event, "open-download"), false, "only this repository's release pages");
  assert.deepEqual(opened, [`${RELEASES}/tag/v0.1.5-win.3`]);
  assert.deepEqual(asked.slice(1), ["download", "restart"]);
  win.state({ phase: "downloading", percent: 40 });
  assert.deepEqual(w.sent.at(-1), ["update-state", { phase: "downloading", percent: 40 }]);
  w.webContents.emit("before-input-event", { preventDefault() {} }, { type: "keyDown", key: "Escape" });
  assert.equal(w.destroyed, true);
  for (const text of Object.values(WORDS)) assert.notEqual(updateWords("he")[Object.keys(WORDS).find((k) => WORDS[k] === text)], text, text);
  assert.equal(updateWords("en").download, "Download");
});

test("the update window draws every state, with no Close button, and the page's notice and Settings use it", () => {
  const page = read("desktop", "windows", "update", "update.js");
  for (const phase of ["checking", "none", "available", "downloading", "ready", "installing"]) assert.match(page, new RegExp(`phase === "${phase}"`));
  assert.match(page, /event\.key === "Escape"/);
  assert.match(page, /\\u2066/, "versions keep their order in Hebrew");
  const html = read("desktop", "windows", "update", "update.html");
  assert.match(html, /default-src 'none'/);
  assert.match(html, /shared\/boot\.js[\s\S]*<\/head>/);
  const main = read("desktop", "main.js");
  assert.match(main, /label: t\("Check for Updates…"\), click: WINDOWS \? \(\) => openUpdates\(\)/);
  assert.match(main, /checkUpdates: \(\) => openUpdates\(\)/);
  assert.match(main, /if \(WINDOWS\) windowsUpdates\(\)\.schedule\(\)/);
  assert.match(main, /winUpdates\.beforeQuit\(event, \(\) => app\.quit\(\)\)/);
  for (const name of ["open-updates", "download-update", "restart-to-update", "update-settings", "set-update-settings"]) {
    assert.match(main, new RegExp(`ipcMain\\.handle\\("${name}"`));
  }
  const preload = read("desktop", "preload.js");
  for (const name of ["openUpdates", "onUpdateState", "restartToUpdate", "downloadUpdate", "updateSettings", "setUpdateSettings"]) {
    assert.match(preload, new RegExp(`${name}: process\\.platform === "win32"`));
  }
  const builder = read("desktop", "electron-builder.win.js");
  for (const file of ["windows/updater.js", "windows/updatewindow.js", "windows/update/**/*"]) assert.ok(builder.includes(`"${file}"`), file);
  const app = read("src", "freehand", "web", "app.js");
  assert.match(app, /"Automatically check for updates"/);
  assert.match(app, /"Automatically download updates in the background"/);
  assert.match(read("src", "freehand", "web", "index.html"), /<script src="\/update-notice\.js"><\/script>/);
  const notice = read("src", "freehand", "web", "update-notice.js");
  assert.match(notice, /phase === "ready"/);
  assert.match(notice, /restartToUpdate/);
  assert.match(notice, /!s\.settings\?\.autoDownload/);
  assert.match(read("src", "freehand", "web", "workbench.js"), /desktop\.openUpdates\) \{ desktop\.openUpdates\(\)/);
});

test("a 0.1.5-win.2 app, with the old flow, still finds 0.1.5-win.3 and its installer", () => {
  for (const channel of ["preview", "stable"]) assert.equal(latestRelease([release], "0.1.5-win.2", channel), release);
  assert.equal(installerNames("0.1.5-win.3", "win32", "x64", "")[0], NAME);
  assert.equal(installerURL(release, "win32", "x64", ""), `${RELEASES}/download/v0.1.5-win.3/${NAME}`);
  const builder = read("desktop", "electron-builder.win.js");
  assert.match(builder, /artifactName: "Freehand-Unofficial-Windows-\$\{version\}-x64-Setup\.\$\{ext\}"/);
  assert.match(builder, /provider: "github"/);
  assert.equal(releaseNotes("x".repeat(5000)).length, 4001);
});
