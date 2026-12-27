// Themes and windows that open with no flash (the unofficial Windows build, 0.1.5-win.2): the page's five themes (System,
// Light, Dark, CAB Parchment, Omarchy (Tokyo Night)), the colour each window is made with, the address that carries the
// theme to the manual viewer and About before their first paint, and the right-to-left layout of Hebrew.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const { EventEmitter } = require("node:events");

const ROOT = path.join(__dirname, "..");
const read = (...p) => fs.readFileSync(path.join(ROOT, ...p), "utf8");
const { THEMES, resolveTheme, themeQuery, themeName } = require("../desktop/windows/themes.js");

test("each theme has a base and the background its windows are made with", () => {
  assert.deepEqual(Object.keys(THEMES), ["light", "dark", "cab-parchment", "omarchy"]);
  assert.deepEqual(resolveTheme("omarchy", false), { name: "omarchy", base: "dark", palette: "omarchy", background: "#1a1b26", followSystem: false });
  assert.deepEqual(resolveTheme("cab-parchment", true), { name: "cab-parchment", base: "light", palette: "cab-parchment", background: "#eee5d5", followSystem: false });
  assert.equal(resolveTheme("dark", false).background, "#0f0f11");
  assert.equal(resolveTheme("", true).background, "#0f0f11");             // the system's, when it follows the system
  assert.equal(resolveTheme("system", false).background, "#ffffff");
  assert.equal(themeName("<script>"), "system");
  assert.deepEqual(themeQuery(resolveTheme("omarchy"), "he"), { theme: "dark", palette: "omarchy", lang: "he", dir: "rtl" });
});

// a BrowserWindow that records how it was made and what it loaded
function fakeElectron() {
  const made = [];
  class BrowserWindow extends EventEmitter {
    constructor(options) { super(); this.options = options; this.visible = false; this.destroyed = false;
      this.webContents = Object.assign(new EventEmitter(), { setWindowOpenHandler() {}, getURL: () => "file:///x" }); made.push(this); }
    setMenuBarVisibility() {}
    async loadFile(file, options) { this.loaded = { file, options }; this.emit("ready-to-show"); }
    show() { this.visible = true; } focus() {} isDestroyed() { return this.destroyed; } isVisible() { return this.visible; }
    isMinimized() { return false; } close() { this.destroyed = true; this.emit("closed"); }
  }
  const handlers = {};
  const ipcMain = { handle: (name, fn) => { handlers[name] = fn; } };
  return { BrowserWindow, ipcMain, handlers, made };
}

test("the manual opens hidden, in its theme's colour, and is shown when its first frame is drawn", async () => {
  const { createManual } = require("../desktop/windows/manual.js");
  for (const [theme, background, base] of [["dark", "#0f0f11", "dark"], ["omarchy", "#1a1b26", "dark"],
    ["cab-parchment", "#eee5d5", "light"], ["light", "#ffffff", "light"]]) {
    const { BrowserWindow, ipcMain, made } = fakeElectron();
    const manual = createManual({ BrowserWindow, ipcMain, shell: {}, nativeTheme: { shouldUseDarkColors: false },
      pageTheme: async () => theme, language: () => "en" });
    const win = await manual.open();
    assert.equal(made[0].options.show, false, theme);
    assert.equal(made[0].options.backgroundColor, background, theme);
    assert.equal(made[0].loaded.options.query.theme, base);
    assert.equal(made[0].loaded.options.query.palette, theme === "omarchy" || theme === "cab-parchment" ? theme : "");
    assert.equal(win.visible, true);
  }
});

test("the viewer and About set the theme in <head>, before anything is drawn", () => {
  for (const file of [["manual", "viewer.html"], ["about", "about.html"]]) {
    const html = read("desktop", "windows", ...file);
    const head = html.slice(0, html.indexOf("</head>"));
    assert.match(head, /<script src="\.\.\/shared\/boot\.js"><\/script>\s*<link rel="stylesheet" href="\.\.\/shared\/palette\.css">/, file[1]);
    assert.doesNotMatch(html, /unsafe-eval|https?:\/\//);
  }
  const palette = read("desktop", "windows", "shared", "palette.css");
  for (const p of ["cab-parchment", "omarchy"]) assert.match(palette, new RegExp(`:root\\[data-palette="${p}"\\]`));
  assert.match(palette, /--bg: #1a1b26/);
  assert.match(palette, /--bg: #eee5d5/);
  const builder = read("desktop", "electron-builder.win.js");
  for (const f of ["windows/themes.js", "windows/about/**/*", "windows/shared/**/*"]) assert.ok(builder.includes(`"${f}"`), f);
});

test("the page offers the five themes and puts the chosen one on <html> before its first paint", () => {
  const server = read("src", "freehand", "server.py");
  assert.match(server, /"web_theme": \(None, "system", "light", "dark", "cab-parchment", "omarchy"\)/);
  assert.match(server, /data-palette="/);
  const app = read("src", "freehand", "web", "app.js");
  assert.match(app, /THEME_BASE = \{ light: "light", dark: "dark", "cab-parchment": "light", omarchy: "dark" \}/);
  assert.match(app, /freehandDesktop\?\.setTheme/);
  const workbench = read("src", "freehand", "web", "workbench.js");
  assert.match(workbench, /\["cab-parchment", tr\("CAB Parchment"/);
  assert.match(workbench, /\["omarchy", tr\("Omarchy \(Tokyo Night\)"/);
  const themes = read("src", "freehand", "web", "themes.css");
  assert.match(themes, /:root\[data-palette="cab-parchment"\] \{[^}]*--bg: #eee5d5/);
  assert.match(themes, /:root\[data-palette="omarchy"\] \{[^}]*--bg: #1a1b26/);
  assert.match(themes, /select option/);                          // the drop-down list stays readable
  const index = read("src", "freehand", "web", "index.html");
  assert.ok(index.indexOf("/themes.css") > index.indexOf("/panels.css"), "themes.css comes after the base styles");
  // the main window opens in the remembered theme's colour, and the page tells the shell when it changes
  const main = read("desktop", "main.js");
  assert.match(main, /resolveTheme\(readState\(\)\.theme/);
  assert.match(main, /ipcMain\.handle\("set-theme"/);
  assert.match(read("desktop", "preload.js"), /setTheme: process\.platform === "win32"/);
});

test("Hebrew reads right to left: dir on <html>, logical properties, code stays left to right", () => {
  const web = (n) => read("src", "freehand", "web", n);
  assert.match(web("direction.js"), /root\.dir = language === "he" \? "rtl" : "ltr"/);
  assert.match(web("i18n.js"), /document\.documentElement\.dir = value === "he" \? "rtl" : "ltr"/);
  assert.match(web("workbench.js"), /document\.documentElement\.dir = prefs\.language === "he" \? "rtl" : "ltr"/);
  // no physical left/right margins, paddings, borders or positions remain in the page's styles
  for (const file of ["app.css", "workbench.css", "panels.css"]) {
    let css = web(file).replace(/\/\*[\s\S]*?\*\//g, "");
    // A toast is anchored to the physical viewport x-coordinate of the composer,
    // not the reading direction. Preserve that precise one-property exception.
    if (file === "app.css") {
      assert.match(web("app.js"), /field\.left \+ field\.width \/ 2/);
      assert.match(css, /#toasts \{[^}]*left: var\(--toast-x, 50%\)/);
      css = css.replace("left: var(--toast-x, 50%)", "");
    }
    const physical = css.match(/(?<![-\w])(?:margin|padding|border)-(?:left|right)\b|(?<![-\w])(?:left|right)\s*:(?!\s*50%)|text-align:\s*(?:left|right)/g) || [];
    assert.deepEqual(physical, [], file);
  }
  const rtl = web("rtl.css");
  assert.match(rtl, /\[dir="rtl"\] :is\(pre, code/);
  assert.match(rtl, /direction: ltr/);
  assert.match(rtl, /unicode-bidi: plaintext/);
  assert.match(rtl, /data-icon="chev"/);
});

test("Hebrew: a model's brand icon keeps its space from the name (0.1.5-win.3)", () => {
  // the mark is .model-logo.mono; the left-to-right island for .mono made it ltr inside a right-to-left line, so its
  // margin-inline-end fell on the far side and the name touched it
  const web = path.join(__dirname, "..", "src", "freehand", "web");
  const rtl = fs.readFileSync(path.join(web, "rtl.css"), "utf8");
  assert.match(rtl, /\.mono:not\(\.model-logo\)\) \{ direction: ltr;/);
  assert.doesNotMatch(rtl, /[ ,(]\.mono\)\s*\{\s*direction: ltr/);
  const app = fs.readFileSync(path.join(web, "app.css"), "utf8");
  assert.match(app, /\.model-logo \{[^}]*margin-inline-end: 6px/);
});
