// The unofficial Windows build's updates since 0.1.5-win.3 (desktop/windows/updater.js, windows/updatewindow.js,
// windows/update/): the two switches and their defaults, the quiet schedule (15 s after start, then hourly), the states the update window shows,
// install on restart or quit only once the local service is idle and stopped, and that a build with the old flow
// (0.1.5-win.2) still finds the new release the way it always did.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { EventEmitter } = require("node:events");
const { test } = require("node:test");
// Match the DG metadata injected by the Windows builder, without mutating the official source package.
const desktop = path.join(__dirname, "..", "desktop");
const fixture = fs.mkdtempSync(path.join(desktop, ".test-dg-updater-"));
let updater, updatesModule;
try {
  fs.mkdirSync(path.join(fixture, "windows"));
  fs.copyFileSync(path.join(desktop, "windows", "updater.js"), path.join(fixture, "windows", "updater.js"));
  fs.copyFileSync(path.join(desktop, "updates.js"), path.join(fixture, "updates.js"));
  fs.writeFileSync(path.join(fixture, "package.json"), JSON.stringify({ freehandUpdateRepo: "adadp/freehand-dg" }));
  updater = require(path.join(fixture, "windows", "updater.js"));
  updatesModule = require(path.join(fixture, "updates.js"));
} finally {
  fs.rmSync(fixture, { recursive: true, force: true });
}
const { createWindowsUpdates, updateSettings, releaseNotes, EVERY_MS, FIRST_MS } = updater;
const { createUpdateWindow, updateWords, WORDS } = require("../desktop/windows/updatewindow");
const { latestRelease, installerNames, installerURL, RELEASES } = updatesModule;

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
      return metadata ? { isUpdateAvailable: true, updateInfo: { version: "0.1.5-win.3", files: [{ url: NAME, sha512: Buffer.alloc(64).toString("base64"), size: 150000000 }] } } : null;
    },
    async downloadUpdate() {
      this.downloads += 1;
      this.emit("download-progress", { percent: 41.6, transferred: 62e6, total: 150e6 });
      if (failDownload) { this.emit("error", new Error("net::ERR_CONNECTION_RESET")); throw new Error("net::ERR_CONNECTION_RESET"); }
    },
    quitAndInstall(silent, runAfter) { this.installs.push([silent, runAfter]); } });
  return engine;
}

function setup({ saved = {}, busy = false, engine = fakeEngine(), found = [release], scheduled = true, everyMs, releases, clock } = {}) {
  let state = { updates: saved };
  const calls = [], seen = [], timers = { made: [] }, asked = { releases: 0 };
  Object.assign(timers, {
    setTimeout: (fn, ms) => { const id = { fn, ms, kind: "timeout" }; timers.made.push(id); return id; },
    setInterval: (fn, ms) => { const id = { fn, ms, kind: "interval" }; timers.made.push(id); return id; },
    clearTimeout: (id) => { timers.made = timers.made.filter((t) => t !== id); },
    clearInterval: (id) => { timers.made = timers.made.filter((t) => t !== id); },
  });
  const updates = createWindowsUpdates({ currentVersion: "0.1.5-win.2", channel: "preview", getUpdater: () => engine,
    releases: releases || (async () => { asked.releases += 1; return found; }), everyMs, clock, readState: () => state, remember: (changes) => { state = { ...state, ...changes }; },
    callService: async (route) => { calls.push(route); return route === "/api/ping" ? { busy } : {}; },
    saveDrafts: async () => calls.push("drafts"), recoverService: async () => calls.push("recover"),
    onState: (view) => seen.push(view.phase), timers, scheduled });
  return { updates, engine, calls, seen, timers, asked, state: () => state };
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

test("a quiet check at startup and every hour, only while automatic checks are on", () => {
  const on = setup();
  assert.equal(on.updates.schedule(), true);
  assert.deepEqual(on.timers.made.map((t) => [t.kind, t.ms]), [["timeout", 15000], ["interval", EVERY_MS]]);
  assert.equal(EVERY_MS, 60 * 60 * 1000);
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

test("Restart to update installs silently and opens Freehand DG again, once the service is idle and stopped", async () => {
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

test("a downloaded update is installed as Freehand DG quits, unless the service is busy", async () => {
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

test("full quit hands the already stopped service to the updater without a second shutdown", async () => {
  const a=setup(); await a.updates.check(); await settle(); await settle();
  let quits=0, prevented=0;
  assert.equal(a.updates.beforeQuit({preventDefault(){prevented++;}},()=>{quits++;},true),true);
  for(let i=0;i<5;i++)await settle();
  assert.equal(prevented,1);assert.equal(quits,1);assert.equal(a.engine.autoInstallOnAppQuit,true);
  assert.deepEqual(a.calls,[]);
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
  assert.match(main, /winUpdates\.beforeQuit\(event, \(\) => app\.quit\(\), serviceStoppedForQuit\)/);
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

test("a 0.1.5-win.2 app, with the old flow, still finds a later release and its installer", () => {
  for (const channel of ["preview", "stable"]) assert.equal(latestRelease([release], "0.1.5-win.2", channel), release);
  assert.equal(installerNames("0.1.5-win.3", "win32", "x64", "")[0], NAME);
  assert.equal(installerURL(release, "win32", "x64", ""), `${RELEASES}/download/v0.1.5-win.3/${NAME}`);
  const builder = read("desktop", "electron-builder.win.js");
  assert.match(builder, /artifactName: "Freehand-DG-Windows-\$\{version\}-x64-Setup\.\$\{ext\}"/);
  assert.match(builder, /provider: "github"/);
  assert.equal(releaseNotes("x".repeat(5000)).length, 5000);
});

// The hourly check (0.1.5-win.5). The timers here are fakes: a test runs a tick by calling the timer's function.
const tick = (ticks) => ticks.made.find((x) => x.kind === "interval").fn();
const firstCheck = (ticks) => ticks.made.find((x) => x.kind === "timeout").fn();
const hanging = () => { let release; const gate = new Promise((resolve) => { release = resolve; }); return { gate, release }; };

test("the hourly interval is a constant that a test (or a build) can override", () => {
  assert.equal(EVERY_MS, 3600000);
  const custom = setup({ everyMs: 1000 });
  custom.updates.schedule();
  assert.deepEqual(custom.timers.made.map((x) => [x.kind, x.ms]), [["timeout", 15000], ["interval", 1000]]);
});

test("an update that appears while the app is open is found by a later tick, and the Restart notice state follows", async () => {
  let latest = [];
  const a = setup({ releases: async () => latest });
  a.updates.schedule();
  firstCheck(a.timers); await settle();
  assert.equal(a.updates.state().phase, "none");
  latest = [release];                                   // published while the app is running
  tick(a.timers); await settle(); await settle(); await settle();
  assert.equal(a.updates.state().phase, "ready");
  assert.ok(a.seen.includes("downloading") && a.seen.at(-1) === "ready", a.seen.join());
});

test("the tick follows the automatic-check switch, also one that was turned off after the timer was made", async () => {
  const off = setup({ saved: { autoCheck: false } });
  assert.equal(off.updates.schedule(), false);
  assert.equal(off.timers.made.length, 0);
  const on = setup();
  on.updates.schedule();
  const stale = on.timers.made.find((x) => x.kind === "interval").fn;
  on.updates.configure({ autoCheck: false });          // the timers are cleared; a tick already queued does nothing
  stale(); await settle();
  assert.equal(on.asked.releases, 0);
  // automatic downloads off: it still looks (to offer the update), and never downloads
  const manual = setup({ saved: { autoDownload: false } });
  manual.updates.schedule();
  tick(manual.timers); await settle(); await settle();
  assert.equal(manual.updates.state().phase, "available");
  assert.equal(manual.engine.downloads, 0);
});

test("a tick never overlaps a check or a download", async () => {
  const slow = hanging();
  const a = setup({ releases: async () => { a.asked.releases += 1; await slow.gate; return [release]; } });
  a.updates.schedule();
  tick(a.timers); tick(a.timers); tick(a.timers); await settle();
  assert.equal(a.asked.releases, 1, "one check at a time");
  slow.release(); await settle(); await settle(); await settle();
  // a download in progress: the download hangs, ticks do nothing
  const hold = hanging();
  const engine = fakeEngine();
  engine.downloadUpdate = async function () { this.downloads += 1; await hold.gate; };
  const b = setup({ engine });
  b.updates.schedule();
  tick(b.timers); await settle(); await settle();
  assert.equal(b.updates.state().phase, "downloading");
  const before = b.asked.releases;
  tick(b.timers); tick(b.timers); await settle();
  assert.equal(b.asked.releases, before, "no check while downloading");
  assert.equal(engine.downloads, 1);
  hold.release(); await settle(); await settle();
  assert.equal(b.updates.state().phase, "ready");
});

test("once an update is downloaded and waiting, the timers are gone and nothing is checked or shown again", async () => {
  const a = setup();
  a.updates.schedule();
  const staleTick = a.timers.made.find((x) => x.kind === "interval").fn;
  tick(a.timers); await settle(); await settle(); await settle();
  assert.equal(a.updates.state().phase, "ready");
  assert.equal(a.timers.made.length, 0, "no timer left");
  const asked = a.asked.releases, shown = a.seen.length;
  staleTick(); await a.updates.resumed(); await settle();
  assert.equal(a.asked.releases, asked);
  assert.equal(a.seen.length, shown, "the Restart to update notice is not announced again");
  assert.equal(a.engine.downloads, 1);
  assert.equal(a.updates.schedule(), false, "scheduling again (a switch change) does not restart them");
  a.updates.configure({ autoCheck: false }); a.updates.configure({ autoCheck: true });
  assert.equal(a.timers.made.length, 0);
});

test("a failed check (offline) is silent and the next hour tries again", async () => {
  let online = false;
  const a = setup({ releases: async () => { a.asked.releases += 1; if (!online) throw new Error("getaddrinfo ENOTFOUND api.github.com"); return [release]; } });
  a.updates.schedule();
  tick(a.timers); await settle();
  assert.equal(a.updates.state().interactive, false, "a quiet failure is not an interactive one");
  assert.equal(a.updates.state().reason, "check");
  const notice = a.updates.state();
  assert.ok(!["ready", "available", "downloading"].includes(notice.phase), "nothing for the notice to draw");
  online = true;
  tick(a.timers); await settle(); await settle(); await settle();
  assert.equal(a.updates.state().phase, "ready");
  assert.equal(a.asked.releases, 2);
});

test("an offered update stays on screen through quiet checks, even failing ones", async () => {
  let online = true;
  const a = setup({ saved: { autoDownload: false }, releases: async () => { a.asked.releases += 1; if (!online) throw new Error("offline"); return [release]; } });
  a.updates.schedule();
  tick(a.timers); await settle(); await settle();
  assert.equal(a.updates.state().phase, "available");
  const shown = a.seen.length;
  tick(a.timers); await settle(); await settle();             // same release again: nothing changes, nothing is announced
  online = false;
  tick(a.timers); await settle(); await settle();             // offline: still offered
  assert.equal(a.updates.state().phase, "available");
  assert.equal(a.seen.length, shown);
  assert.equal(a.asked.releases, 3);
});

test("the timers never keep the app alive, and quitting clears them", () => {
  const a = setup();
  const unrefs = [];
  const base = a.timers.setTimeout, baseI = a.timers.setInterval;
  a.timers.setTimeout = (fn, ms) => Object.assign(base(fn, ms), { unref() { unrefs.push("timeout"); } });
  a.timers.setInterval = (fn, ms) => Object.assign(baseI(fn, ms), { unref() { unrefs.push("interval"); } });
  a.updates.schedule();
  assert.deepEqual(unrefs, ["timeout", "interval"]);
  assert.equal(a.timers.made.length, 2);
  assert.equal(a.updates.beforeQuit({ preventDefault() {} }, () => {}), false);   // nothing waiting: quits at once
  assert.equal(a.timers.made.length, 0, "before-quit clears the timers");
  const b = setup(); b.updates.schedule(); b.updates.stop();
  assert.equal(b.timers.made.length, 0);
});

test("when the computer wakes from sleep it checks if the last check is an interval old", async () => {
  let time = 1.7e12;                                    // a real clock reads far more than an interval
  const a = setup({ clock: () => time, everyMs: 3600000, found: [] });   // nothing newer, so it keeps looking
  a.updates.schedule();
  await a.updates.resumed(); await settle();
  assert.equal(a.asked.releases, 1, "never checked yet: check now");
  time += 10 * 60 * 1000;
  await a.updates.resumed(); await settle();
  assert.equal(a.asked.releases, 1, "ten minutes ago: not yet");
  time += 61 * 60 * 1000;
  await a.updates.resumed(); await settle();
  assert.equal(a.asked.releases, 2, "over an hour ago: check");
  const off = setup({ saved: { autoCheck: false }, clock: () => 9e12 });
  await off.updates.resumed();
  assert.equal(off.asked.releases, 0);
  assert.equal((await setup({ scheduled: false, clock: () => 9e12 }).updates.resumed()).phase, "idle");
});

test("the app asks the updater on wake-up, and the first check is still 15 seconds after the start", () => {
  const main = read("desktop", "main.js");
  assert.match(main, /powerMonitor\.on\("resume", \(\) => \{[^}]*windowsUpdates\(\)\.resumed\(\)/);
  assert.match(main, /windowsUpdates\(\)\.schedule\(\)/);
  assert.equal(FIRST_MS, 15000);
});

test("metadata rejects extra files, conflicting paths, malformed hashes and sizes", () => {
  const { validMetadata } = updater;
  const hash = Buffer.alloc(64).toString("base64");
  const file = {url: NAME, sha512: hash, size: 123};
  const info = {version:"0.1.5-win.3", path:NAME, sha512:hash, files:[file]};
  assert.equal(validMetadata(info, info.version, NAME), true);
  for (const bad of [{...info, files:[file,file]}, {...info,path:"other.exe"}, {...info,sha512:"bad"},
    {...info,files:[{...file,url:"https://example.com/other.exe"}]},
    {...info,files:[{...file,size:0}]}, {...info,files:[{...file,sha512:"x"}]}])
    assert.equal(validMetadata(bad, info.version, NAME), false);
});


test("an offered update whose newer metadata fails validation can no longer be downloaded", async () => {
  const win4 = { ...release, tag_name: "v0.1.5-win.4" };
  let found = [release];
  const engine = fakeEngine();
  const good = engine.checkForUpdates;
  engine.checkForUpdates = async function () {
    if (found[0] === release) return good.call(this);
    return { isUpdateAvailable: true, updateInfo: { version: "0.1.5-win.4", files: [{ url: NAME.replace("win.3", "win.4"), sha512: "x", size: 1 }] } };
  };
  const a = setup({ saved: { autoDownload: false }, engine, releases: async () => found });
  await a.updates.check();
  assert.equal(a.updates.state().phase, "available");
  found = [win4];
  a.updates.schedule(); tick(a.timers); await settle(); await settle();   // a quiet check finds win.4 with bad metadata
  assert.equal(a.updates.state().phase, "error");
  await a.updates.download();
  assert.equal(engine.downloads, 0);                        // nothing is downloaded from the unchecked metadata
});

// Since 0.1.6-win.3 latest.yml may name either installer: the legacy Freehand-Unofficial-Windows name this release still
// publishes, or the Freehand-DG-Windows name. Any other file name is rejected.
test("latest.yml is accepted with the legacy or the Freehand DG installer name, and rejected with any other", () => {
  const { validMetadata } = updater;
  const version = "0.1.6-win.3";
  const legacy = `Freehand-Unofficial-Windows-${version}-x64-Setup.exe`;
  const dg = `Freehand-DG-Windows-${version}-x64-Setup.exe`;
  const allowed = installerNames(version, "win32", "x64", "");
  assert.deepEqual(allowed, [legacy, dg]);
  const hash = Buffer.alloc(64).toString("base64");
  const info = (url, extra = {}) => ({ version, files: [{ url, sha512: hash, size: 123 }], ...extra });
  for (const name of [legacy, dg]) {
    assert.equal(validMetadata(info(name), version, allowed), true, name);
    assert.equal(validMetadata(info(name, { path: name }), version, allowed), true, name);
  }
  assert.equal(validMetadata(info(dg, { path: legacy }), version, allowed), false, "path must name the same file as url");
  for (const bad of ["Freehand-DG-Windows-0.1.6-win.2-x64-Setup.exe", "Freehand-Unofficial-Windows-0.1.6-win.4-x64-Setup.exe",
    "Freehand-Windows-0.1.6-win.3-x64-Setup.exe", "Freehand-DG-Windows-0.1.6-win.3-x64-Setup.exe.blockmap",
    "freehand-dg-windows-0.1.6-win.3-x64-setup.exe", `https://example.com/${dg}`, "../" + dg]) {
    assert.equal(validMetadata(info(bad), version, allowed), false, bad);
  }
  assert.equal(validMetadata({ version, files: [info(legacy).files[0], info(dg).files[0]] }, version, allowed), false);
});

test("an update check offers a release whose latest.yml or assets use the Freehand DG installer name", async () => {
  const version = "0.1.5-win.3";
  const dg = `Freehand-DG-Windows-${version}-x64-Setup.exe`;
  const dgRelease = { ...release, assets: [{ name: dg, browser_download_url: `${RELEASES}/download/v${version}/${dg}` }] };
  const engineFor = (url) => {
    const engine = fakeEngine();
    engine.checkForUpdates = async () => ({ isUpdateAvailable: true,
      updateInfo: { version, path: url, files: [{ url, sha512: Buffer.alloc(64).toString("base64"), size: 150000000 }] } });
    return engine;
  };
  const offered = setup({ saved: { autoDownload: false }, engine: engineFor(dg), found: [dgRelease] });
  const view = await offered.updates.check({ interactive: true });
  assert.equal(view.phase, "available");
  assert.equal(view.download, `${RELEASES}/download/v${version}/${dg}`);
  for (const bad of ["Freehand-Windows-0.1.5-win.3-x64-Setup.exe", "Freehand-DG-Windows-0.1.5-win.2-x64-Setup.exe"]) {
    const rejected = setup({ saved: { autoDownload: false }, engine: engineFor(bad), found: [release] });
    assert.equal((await rejected.updates.check({ interactive: true })).phase, "error", bad);
  }
});

test("complete release notes are preserved; over-limit descriptions are explicitly unavailable", () => {
  const { MAX_NOTES_CHARS, MAX_NOTES_LINES } = updater;
  const full = Array.from({ length: 150 }, (_, i) => "- " + i + " " + "complete content ".repeat(10)).join("\n");
  assert.ok(full.length > 4000 && full.split("\n").length > 80);
  assert.equal(releaseNotes(full), full.trim());
  assert.equal(releaseNotes("a".repeat(MAX_NOTES_CHARS)), "a".repeat(MAX_NOTES_CHARS));
  assert.equal(releaseNotes("a".repeat(MAX_NOTES_CHARS + 1)), null);
  assert.equal(releaseNotes("x\n".repeat(MAX_NOTES_LINES)), null);
  assert.equal(releaseNotes("Shared\r\n<!-- hidden -->\r\nLater"), "Shared\n\nLater");
  assert.equal(releaseNotes({ unexpected: "not text" }), "");
});

test("a quiet discovery resolving during a manual download cannot switch its selected metadata or notes", async () => {
  const discover = hanging(), complete = hanging();
  const newerName = NAME.replace("win.3", "win.4");
  const newer = { ...release, tag_name: "v0.1.5-win.4", body: "# Wrong for the accepted win.3 download",
    assets: [{ name: newerName, browser_download_url: RELEASES + "/download/v0.1.5-win.4/" + newerName }] };
  const selected = { ...release, body: "# Selected win.3\n" + "complete notes ".repeat(400) };
  let discoveryCount = 0;
  const engine = fakeEngine();
  engine.downloadUpdate = async function () { this.downloads++; await complete.gate; };
  const a = setup({ engine, saved: { autoDownload: false }, releases: async () => ++discoveryCount === 1 ? [selected] : (await discover.gate) });
  const offer = await a.updates.check({ interactive: true });
  assert.equal(offer.phase, "available");
  assert.equal(offer.current, "0.1.5-win.2");
  assert.equal(offer.version, "0.1.5-win.3");
  assert.equal(offer.notesVersion, offer.version);
  assert.equal(offer.notes, selected.body.trim());
  const discovering = a.updates.check();
  await settle();
  assert.equal(discoveryCount, 2);
  const download = a.updates.download();
  await settle();
  assert.equal(engine.downloads, 1);
  assert.equal(a.updates.state().phase, "downloading");
  discover.release([newer]);
  assert.equal((await discovering).phase, "downloading");
  assert.equal(engine.feeds.length, 1, "discovery must not change validated feed mid-download");
  complete.release();
  const ready = await download;
  assert.equal(ready.phase, "ready");
  for (const k of ["version", "notesVersion", "notes", "url", "download", "current"]) assert.equal(ready[k], offer[k], k);
  assert.doesNotMatch(ready.notes, /Wrong for/);
});

test("an over-limit selected release remains downloadable and exposes an explicit notes state", async () => {
  const a = setup({ found: [{ ...release, body: "x".repeat(updater.MAX_NOTES_CHARS + 1) }] });
  await a.updates.check();
  await settle(); await settle();
  const ready = a.updates.state();
  assert.equal(ready.phase, "ready");
  assert.equal(ready.notes, null);
  assert.equal(ready.notesVersion, ready.version);
  assert.equal(ready.url, RELEASES + "/tag/v0.1.5-win.3");
});

const vm = require("node:vm");
const registry = require("../desktop/windows/locales");

// Test the actual sandboxed renderer without Electron or network. This DOM stub
// rejects HTML insertion and any element other than the renderer's p/button.
async function rendered(language, state) {
  const words = updateWords(language);
  const elements = new Map();
  class Element {
    constructor(tagName) {
      this.tagName = tagName; this.children = []; this.style = {}; this.dataset = {};
      this.textContent = ""; this.dir = ""; this.className = ""; this.hidden = false; this.scrollTop = 0;
    }
    set innerHTML(_) { throw new Error("untrusted markup insertion"); }
    insertAdjacentHTML() { throw new Error("untrusted markup insertion"); }
    replaceChildren(...nodes) { this.children = nodes; }
    addEventListener() {}
    querySelector(selector) { return this.children.find(n => selector === ".primary" && n.className === "primary"); }
    focus() {}
    getBoundingClientRect() { return { height: 400 }; }
  }
  const document = {
    documentElement: new Element("html"), activeElement: null, addEventListener() {},
    getElementById(id) { if (!elements.has(id)) elements.set(id, new Element(id)); return elements.get(id); },
    createElement(tag) { assert.ok(["p", "button"].includes(tag), "no unsafe DOM element"); return new Element(tag); }
  };
  const actions = [];
  const window = { freehandUpdate: {
    action: async name => actions.push(name), fit: async () => {}, onState() {}, load: async () => ({ words, state }),
  }};
  const context = vm.createContext({ document, window });
  vm.runInContext(read("desktop", "windows", "update", "update.js"), context);
  await settle();
  const get = id => document.getElementById(id);
  const content = () => get("notes").children.map(p => p.textContent).join("\n");
  return { get, content, words, window, context, actions, render: window.freehandUpdateRender };
}

const preamble = "# Freehand DG 0.2.2-win.2\n**Signed installer**\n> [!IMPORTANT]\n> Shared Undo warning.\n- **SHA-256:** abc123\n## Changes\nShared change paragraph.";
const suffix = "## Further details\nShared postscript.";
const section = ({ id, name, dir }) => {
  const lines = Array.from({ length: 96 }, (_, i) => "- LOCALE_" + id + "_LINE_" + String(i).padStart(3, "0") + " " + "details ".repeat(12));
  if (dir === "rtl") lines.unshift('<div dir="rtl">'), lines.push("</div>");
  return "### " + name + "\n" + lines.join("\n");
};
const multilingual = [preamble, ...registry.enabled.map(section), suffix].join("\n");
function readyNotes(notes, overrides = {}) {
  return { phase: "ready", current: "0.2.2-win.1", version: "0.2.2-win.2", notesVersion: "0.2.2-win.2", notes, ...overrides };
}

test("all twenty locales show the selected complete section and shared release information; installed and target versions are distinct", async () => {
  assert.ok(multilingual.length > 4000 && multilingual.split("\n").length > 80);
  assert.notEqual(releaseNotes(multilingual), null);
  for (const locale of registry.enabled) {
    const page = await rendered(locale.id, readyNotes(multilingual));
    const {get, words, content} = page;
    assert.equal(get("notes-box").hidden, false);
    assert.equal(get("installed-version").hidden, false);
    assert.ok(get("installed-version").textContent.includes("0.2.2-win.1"), locale.id);
    assert.doesNotMatch(get("installed-version").textContent, /0\.2\.2-win\.2/);
    assert.ok(get("detail").textContent.includes("0.2.2-win.2"), locale.id);
    assert.doesNotMatch(get("detail").textContent, /0\.2\.2-win\.1/);
    assert.ok(get("notes-title").textContent.includes("0.2.2-win.2"));
    const displayed = content();
    assert.ok(displayed.includes("Signed installer") && displayed.includes("Shared Undo warning."));
    assert.ok(displayed.includes("Shared change paragraph.") && displayed.includes("Shared postscript."));
    assert.ok(displayed.includes("SHA-256: abc123"));
    assert.ok(displayed.includes("LOCALE_" + locale.id + "_LINE_000"));
    assert.ok(displayed.includes("LOCALE_" + locale.id + "_LINE_095"), "no line truncation");
    for (const other of registry.enabled.filter(e => e.id !== locale.id)) assert.ok(!displayed.includes("LOCALE_" + other.id + "_LINE_"), other.id);
    assert.doesNotMatch(displayed, /\[!IMPORTANT\]|<div|<\/div>|\*\*/);
    assert.equal(get("notes").children.find(p => p.textContent === "IMPORTANT").className, "alert-head");
    if (locale.dir === "rtl") {
      assert.equal(get("notes").children.find(p => p.textContent.includes("LOCALE_" + locale.id + "_LINE_095")).dir, "rtl");
      assert.ok(get("installed-version").textContent.includes("\u20660.2.2-win.1\u2069"));
      assert.ok(get("notes-title").textContent.includes("\u20660.2.2-win.2\u2069"));
    }
    // Progress and ready states carry the same identity and description; the
    // renderer should not rebuild or reset the scrolling pane.
    get("notes-scroll").scrollTop = 123;
    page.render(readyNotes(multilingual, {phase: "downloading", percent: 33}));
    assert.equal(get("notes-scroll").scrollTop, 123);
    assert.equal(get("notes-title").textContent, words.notes + " · " + (locale.dir === "rtl" ? "\u20660.2.2-win.2\u2069" : "0.2.2-win.2"));
  }
});

test("wrong-version or over-limit notes never appear as the downloaded version's description", async () => {
  const page = await rendered("en", readyNotes("Wrong release body", {notesVersion: "0.2.2-win.1"}));
  assert.equal(page.content(), page.words.notesMissing);
  assert.ok(page.get("notes-title").textContent.includes("0.2.2-win.2"));
  page.render(readyNotes(null));
  assert.equal(page.content(), page.words.notesTooLarge);
  assert.ok(page.get("buttons").children.some(b => b.dataset.action === "notes"));
  page.render(readyNotes("Correct release body"));
  assert.equal(page.content(), "Correct release body");
  page.render(readyNotes("Correct release body", { current: "0.2.2-win.2" }));
  assert.equal(page.get("notes-box").hidden, true);
  assert.equal(page.content(), "");
});

test("unrecognized or missing language sections show a clear complete-description fallback", async () => {
  for (const body of [
    [preamble, section(registry.resolve("en")), suffix].join("\n"),
    [preamble, section(registry.resolve("he")), "### Other format", "UNKNOWN_CONTENT", suffix].join("\n"),
    [preamble, section(registry.resolve("he")), section(registry.resolve("he")), suffix].join("\n"),
  ]) {
    const page = await rendered("he", readyNotes(body));
    assert.ok(page.content().startsWith(page.words.notesComplete));
    assert.ok(page.content().includes("Shared Undo warning."));
    assert.ok(page.content().includes("Shared postscript."));
    if (body.includes("UNKNOWN_CONTENT")) assert.ok(page.content().includes("UNKNOWN_CONTENT"));
    if (body.includes("LOCALE_en_LINE_095")) assert.ok(page.content().includes("LOCALE_en_LINE_095"));
  }
});

test("remote markup remains inert plain text without raw wrapper tags, scripts or clickable links", async () => {
  const body = "# Plain\n<div dir=\"rtl\">\n> [!WARNING]\n> literal warning\n- **bold** and [label](javascript:evil)\n" +
    "<img src=x onerror=globalThis.pwned=1>\n<script>globalThis.pwned=2</script>\n<svg onload='evil()'>safe text</svg>\n" +
    "[escaped](https://example.invalid)\nA < B &amp; C > D\n</div>\nTAIL";
  const page = await rendered("en", readyNotes(body));
  const t = page.content();
  assert.doesNotMatch(t, /<div|<\/div>|<script|<svg|<img|javascript:evil|https:\/\/example\.invalid|\[\!WARNING\]/);
  assert.ok(t.includes("safe text") && t.includes("globalThis.pwned=2") && t.includes("A < B & C > D"));
  assert.ok(t.includes("TAIL") && t.includes("label"));
  assert.equal(page.context.pwned, undefined);
  assert.ok(page.get("notes").children.every(p => p.tagName === "p"));
});
