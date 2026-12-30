// Minimize to tray on close in the unofficial Windows build (desktop/windows/tray.js), with fake Electron parts.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const { EventEmitter } = require("node:events");
const { createTray, trayOnClose, TOOLTIP, NOTICE } = require("../desktop/windows/tray.js");

class FakeWindow extends EventEmitter {
  constructor() { super(); this.visible = true; this.minimized = false; this.focused = 0; this.destroyed = false; }
  isDestroyed() { return this.destroyed; }
  isVisible() { return this.visible; }
  isMinimized() { return this.minimized; }
  restore() { this.minimized = false; }
  show() { this.visible = true; }
  hide() { this.visible = false; }
  focus() { this.focused += 1; }
  // what Electron does on a close: the "close" listeners, then it closes unless one prevented it
  close() {
    let prevented = false;
    this.emit("close", { preventDefault: () => { prevented = true; } });
    if (!prevented) { this.destroyed = true; this.visible = false; }
    return !prevented;
  }
}

function setup(state = {}, onQuit = null) {
  const app = new EventEmitter();
  app.isQuitting = false;
  app.quits = 0;
  // app.quit() as Electron does it: before-quit first, then each window's close
  app.quit = () => { app.quits += 1; app.emit("before-quit"); if (win && !win.destroyed) win.close(); };
  const trays = [], notices = [], updates = [];
  let updateQuit = null;
  class Tray extends EventEmitter {
    constructor(image) { super(); this.image = image; this.destroyed = false; trays.push(this); }
    setToolTip(text) { this.tooltip = text; }
    setContextMenu(menu) { this.menu = menu; }
    isDestroyed() { return this.destroyed; }
    destroy() { this.destroyed = true; }
  }
  const Menu = { buildFromTemplate: (items) => ({ items }) };
  class Notification extends EventEmitter {
    static isSupported() { return true; }
    constructor(options) { super(); this.options = options; }
    show() { notices.push(this); }
  }
  const saved = { ...state };
  let win = new FakeWindow();
  const controller = createTray({ app, Tray, Menu, Notification, image: "icon.png",
    readState: () => ({ ...saved }), remember: (changes) => Object.assign(saved, changes),
    checkUpdates: () => updates.push("checked"), getWindow: () => win,
    onQuit, onUpdateQuit: (mark) => { updateQuit = mark; } });
  controller.attach(win);
  return { app, controller, trays, notices, updates, saved, get win() { return win; }, updateQuit: () => updateQuit(),
    item: (label) => trays.at(-1).menu.items.find((i) => i.label === label) };
}

test("the setting is on by default and stored with the desktop preferences", () => {
  assert.equal(trayOnClose({}), true);
  assert.equal(trayOnClose(undefined), true);
  assert.equal(trayOnClose({ minimizeToTray: true }), true);
  assert.equal(trayOnClose({ minimizeToTray: false }), false);
  const t = setup();
  assert.equal(t.controller.enabled(), true);
  assert.equal(t.controller.set(false), false);
  assert.equal(t.saved.minimizeToTray, false);
});

test("closing the window hides it behind the app's icon, with its tooltip and menu", () => {
  const t = setup();
  assert.equal(t.win.close(), false);
  assert.equal(t.win.isVisible(), false);
  assert.equal(t.win.isDestroyed(), false);
  assert.equal(t.trays.length, 1);
  assert.equal(t.trays[0].image, "icon.png");
  assert.equal(t.trays[0].tooltip, TOOLTIP);
  assert.equal(TOOLTIP, "Freehand DG");
  assert.deepEqual(t.trays[0].menu.items.filter((i) => i.label).map((i) => i.label),
    ["Show Freehand DG", "Check for Updates…", "Quit"]);
  assert.equal(t.app.quits, 0);
});

test("clicking the icon, or Show Freehand DG, restores and focuses the window", () => {
  const t = setup();
  t.win.close();
  t.win.minimized = true;
  t.trays[0].emit("click");
  assert.equal(t.win.isVisible(), true);
  assert.equal(t.win.isMinimized(), false);
  assert.equal(t.win.focused, 1);
  t.win.close();
  t.item("Show Freehand DG").click();
  assert.equal(t.win.isVisible(), true);
  assert.equal(t.win.focused, 2);
  t.item("Check for Updates…").click();
  assert.deepEqual(t.updates, ["checked"]);
});

test("the first hide says once that Freehand DG is still running in the tray", () => {
  const t = setup();
  t.win.close();
  assert.equal(t.notices.length, 1);
  assert.equal(t.notices[0].options.title, NOTICE.title);
  assert.match(t.notices[0].options.body, /still running in the tray/);
  assert.equal(t.saved.trayNoticeShown, true);
  t.notices[0].emit("click");
  assert.equal(t.win.isVisible(), true);
  t.win.close();
  assert.equal(t.notices.length, 1);
  const again = setup({ trayNoticeShown: true });                 // and not after a restart either
  again.win.close();
  assert.equal(again.notices.length, 0);
});

test("Quit in the tray menu quits", () => {
  const t = setup();
  t.win.close();
  t.item("Quit").click();
  assert.equal(t.app.quits, 1);
  assert.equal(t.app.isQuitting, true);
  assert.equal(t.win.isDestroyed(), true);
});

test("File -> Quit, Ctrl+Q and an update's quit-and-install quit (before-quit comes first)", () => {
  const t = setup();
  t.app.quit();                                                   // the menu's role quit, its Ctrl+Q included
  assert.equal(t.win.isDestroyed(), true);
  const u = setup();
  u.updateQuit();                                                 // autoUpdater's before-quit-for-update
  assert.equal(u.win.close(), true);
});

test("Windows shutting down or signing out closes the window", () => {
  const t = setup();
  t.win.emit("session-end");
  assert.equal(t.win.close(), true);
});

test("with the setting off, closing quits as before, and turning it off shows a hidden window", () => {
  const t = setup({ minimizeToTray: false });
  assert.equal(t.trays.length, 0);
  assert.equal(t.win.close(), true);
  const u = setup();
  u.win.close();
  u.controller.set(false);
  assert.equal(u.win.isVisible(), true);
  assert.equal(u.trays[0].destroyed, true);
  u.controller.set(true);
  assert.equal(u.trays.length, 2);
  u.app.emit("will-quit");
  assert.equal(u.trays[1].destroyed, true);
});

test("main.js wires the tray on Windows: launching again shows the hidden window; Settings can change it", () => {
  const desktop = path.join(__dirname, "..", "desktop");
  const main = fs.readFileSync(path.join(desktop, "main.js"), "utf8");
  assert.match(main, /if \(WINDOWS && !SMOKE\) \{[\s\S]*require\("\.\/windows\/tray"\)\.createTray\(/);
  assert.match(main, /app\.on\("second-instance", \(\) => \{\s*if \(tray\) tray\.show\(\);/);
  assert.match(main, /if \(tray\) tray\.attach\(win\);/);
  assert.match(main, /autoUpdater\.on\("before-quit-for-update", mark\)/);
  assert.match(main, /ipcMain\.handle\("set-tray-on-close", \(event, on\) => \{\s*assertTrusted\(event\);/);
  const preload = fs.readFileSync(path.join(desktop, "preload.js"), "utf8");
  assert.match(preload, /trayOnClose: \(\) => ipcRenderer\.invoke\("tray-on-close"\)/);
  const builder = fs.readFileSync(path.join(desktop, "electron-builder.win.js"), "utf8");
  assert.match(builder, /"windows\/tray\.js"/);
  const page = fs.readFileSync(path.join(__dirname, "..", "src", "freehand", "web", "app.js"), "utf8");
  assert.match(page, /card\("Minimize to tray on close"/);
});

test("a full-quit tray action delegates to the idle-service and draft checks",()=>{
  let called=0;const t=setup({},()=>{called++;});
  assert.ok(t.item("Quit Freehand completely"));
  t.item("Quit Freehand completely").click();
  assert.equal(called,1);assert.equal(t.app.quits,0);assert.equal(t.win.destroyed,false);
});