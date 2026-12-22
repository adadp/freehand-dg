// The Windows build's startup options (desktop/windows/startup.js, Settings -> General -> Startup): start maximized and
// start in full screen, both off by default, never both, kept in state.json; and the window's place, checked against the
// screens and kept while the window is maximized or full screen.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const { startupSettings, changeStartup, startupMode, usableBounds, boundsToRemember } = require("../desktop/windows/startup");

const ROOT = path.join(__dirname, "..");
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), "utf8");
const SCREEN = [{ x: 0, y: 0, width: 1920, height: 1040 }];

test("both options are off by default, and never both", () => {
  assert.deepEqual(startupSettings({}), { maximized: false, fullscreen: false });
  assert.deepEqual(startupSettings(null), { maximized: false, fullscreen: false });
  assert.deepEqual(startupSettings({ startup: { maximized: "yes", fullscreen: 1 } }), { maximized: false, fullscreen: false });
  assert.deepEqual(startupSettings({ startup: { maximized: true } }), { maximized: true, fullscreen: false });
  assert.deepEqual(startupSettings({ startup: { maximized: true, fullscreen: true } }), { maximized: false, fullscreen: true }, "full screen wins");
  assert.equal(startupMode({ maximized: false, fullscreen: false }), "normal");
  assert.equal(startupMode({ maximized: true, fullscreen: false }), "maximized");
  assert.equal(startupMode({ maximized: false, fullscreen: true }), "fullscreen");
});

test("turning one option on turns the other off; turning one off leaves the other", () => {
  const off = { maximized: false, fullscreen: false };
  const maximized = changeStartup(off, { maximized: true });
  assert.deepEqual(maximized, { maximized: true, fullscreen: false });
  const fullscreen = changeStartup(maximized, { fullscreen: true });
  assert.deepEqual(fullscreen, { maximized: false, fullscreen: true });
  assert.deepEqual(changeStartup(fullscreen, { maximized: true }), { maximized: true, fullscreen: false });
  assert.deepEqual(changeStartup(fullscreen, { fullscreen: false }), off);
  assert.deepEqual(changeStartup(maximized, { maximized: true, fullscreen: true }), { maximized: false, fullscreen: true });
  assert.deepEqual(changeStartup(maximized, { maximized: "x", other: true }), maximized, "only booleans count");
});

test("the saved place is used while a screen still shows it, and is cut down or dropped otherwise", () => {
  assert.deepEqual(usableBounds({ x: 100, y: 80, width: 1000, height: 700 }, SCREEN), { x: 100, y: 80, width: 1000, height: 700 });
  assert.deepEqual(usableBounds(undefined, SCREEN), { width: 1280, height: 860 });
  assert.deepEqual(usableBounds({ x: 4200, y: 100, width: 1000, height: 700 }, SCREEN), { width: 1000, height: 700 }, "an unplugged screen");
  assert.deepEqual(usableBounds({ x: -2500, y: 0, width: 1000, height: 700 }, SCREEN), { width: 1000, height: 700 });
  assert.deepEqual(usableBounds({ x: -1500, y: 0, width: 1000, height: 700 }, [...SCREEN, { x: -1920, y: 0, width: 1920, height: 1040 }]),
    { x: -1500, y: 0, width: 1000, height: 700 }, "a second screen to the left");
  assert.deepEqual(usableBounds({ x: 0, y: 5000, width: 1000, height: 700 }, SCREEN), { width: 1000, height: 700 });
  assert.deepEqual(usableBounds({ x: 10, y: 10, width: 9000, height: 9000 }, SCREEN), { x: 10, y: 10, width: 1920, height: 1040 });
  assert.deepEqual(usableBounds({ x: 10, y: 10, width: 100, height: 100 }, SCREEN), { x: 10, y: 10, width: 420, height: 480 });
  assert.deepEqual(usableBounds({ x: "a", width: NaN, height: -4 }, SCREEN), { width: 1280, height: 860 });
  assert.deepEqual(usableBounds({ x: 5, y: 5, width: 800, height: 600 }, []), { x: 5, y: 5, width: 800, height: 600 });
});

test("while maximized, minimized or in full screen the ordinary place is what is remembered", () => {
  const ordinary = { x: 120, y: 90, width: 1100, height: 760 }, whole = { x: 0, y: 0, width: 1920, height: 1040 };
  assert.deepEqual(boundsToRemember({ bounds: ordinary, normalBounds: ordinary, tracked: ordinary }), ordinary);
  assert.deepEqual(boundsToRemember({ maximized: true, bounds: whole, normalBounds: whole, tracked: ordinary }), ordinary);
  assert.deepEqual(boundsToRemember({ fullscreen: true, bounds: whole, normalBounds: whole, tracked: ordinary }), ordinary);
  assert.deepEqual(boundsToRemember({ minimized: true, bounds: { x: -32000, y: -32000, width: 160, height: 28 }, normalBounds: ordinary }), ordinary);
  assert.equal(boundsToRemember({ maximized: true }), null);
});

test("the main window uses them: hidden until drawn, then maximized or full screen, and the page's switches", () => {
  const main = read("desktop", "main.js");
  assert.match(main, /usableBounds\(readState\(\)\.bounds, screen\.getAllDisplays\(\)\.map\(\(d\) => d\.workArea\)\)/);
  assert.match(main, /startMode = startup && !SMOKE \? startup\.startupMode\(startup\.startupSettings\(readState\(\)\)\)/);
  assert.match(main, /show: false/);
  assert.match(main, /startMode === "fullscreen"\) \{ win\.setFullScreen\(true\); win\.show\(\); \}/);
  assert.match(main, /startMode === "maximized"\) \{ win\.maximize\(\); win\.show\(\); \}/);
  assert.match(main, /boundsToRemember\(/);
  assert.match(main, /ipcMain\.handle\("startup-settings"/);
  assert.match(main, /ipcMain\.handle\("set-startup-settings"/);
  assert.match(main, /remember\(\{ startup: next \}\)/);
  const preload = read("desktop", "preload.js");
  for (const name of ["startupSettings", "setStartupSettings"]) assert.match(preload, new RegExp(`${name}: process\\.platform === "win32"`));
  assert.ok(read("desktop", "electron-builder.win.js").includes('"windows/startup.js"'));
  const app = read("src", "freehand", "web", "app.js");
  for (const text of ["Start Freehand DG maximized", "Start Freehand DG in full screen", '"Startup"']) assert.ok(app.includes(text), text);
  const he = read("src", "freehand", "web", "i18n-he.js");
  for (const text of ["Start Freehand DG maximized", "Start Freehand DG in full screen", "Startup"]) assert.ok(he.includes(`"${text}":`), text);
});
