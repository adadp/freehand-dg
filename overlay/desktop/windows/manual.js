// Help -> Freehand DG Manual (F1) and Settings -> Freehand DG Manual, in the unofficial Windows build only
// (desktop/electron-builder.win.js ships this file and windows/manual/). The manual is a Markdown file shown in a window
// of its own by a viewer that works offline: marked, DOMPurify and Mermaid are bundled, and nothing is fetched.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { resolveTheme, themeQuery } = require("./themes");

const MANUAL_DIR = path.join(__dirname, "manual");
const MANUAL_FILE = path.join(MANUAL_DIR, "FREEHAND-MANUAL.md");
const MANUAL_FILE_HE = path.join(MANUAL_DIR, "FREEHAND-MANUAL.he.md");   // used when the page is in Hebrew

// Only web pages and mail links leave the viewer, and they open in the default browser, never in the viewer.
function externalUrl(value) {
  try {
    const url = new URL(String(value));
    return ["http:", "https:", "mailto:"].includes(url.protocol) ? url.href : null;
  } catch { return null; }
}

// What the viewer is told: the Markdown, and the theme to use. The app's own page says which theme the person picked
// (light, dark, cab-parchment, omarchy); otherwise ("system") the operating system decides.
function manualPayload(readFile, theme, systemDark, language = "en") {
  const look = resolveTheme(theme, systemDark);
  let markdown = null, shown = "en";
  if (language === "he") {                           // the Hebrew manual, or the English one when it is missing
    try { markdown = readFile(MANUAL_FILE_HE, "utf8"); shown = "he"; } catch (error) { markdown = null; }
  }
  if (markdown === null) {
    try { markdown = readFile(MANUAL_FILE, "utf8"); } catch (error) { markdown = null; }
  }
  return { markdown, theme: look.base, palette: look.palette, followSystem: look.followSystem,
    lang: language === "he" ? "he" : "en", rtl: shown === "he" };
}

// Creates the handlers once; open() shows the manual, or brings the open one to the front.
function createManual({ BrowserWindow, ipcMain, shell, nativeTheme, getParent, pageTheme, icon, language = () => "en" }) {
  let window = null;
  ipcMain.handle("manual-load", async (event) => {
    if (!window || event.sender !== window.webContents) throw new Error("Untrusted window");
    const theme = await pageTheme();
    return manualPayload(fs.readFileSync, theme, Boolean(nativeTheme?.shouldUseDarkColors), language());
  });
  ipcMain.handle("manual-open-external", (event, value) => {
    if (!window || event.sender !== window.webContents) throw new Error("Untrusted window");
    const url = externalUrl(value);
    if (!url) return false;
    shell.openExternal(url);
    return true;
  });
  return {
    async open() {
      if (window && !window.isDestroyed()) {
        if (window.isMinimized()) window.restore();
        window.show();
        window.focus();
        return window;
      }
      // the theme is known before the window is made: it opens in its colours, shown once its first frame is drawn
      const look = resolveTheme(await pageTheme(), Boolean(nativeTheme?.shouldUseDarkColors));
      const hebrew = language() === "he";
      window = new BrowserWindow({
        width: 1040, height: 780, minWidth: 520, minHeight: 420, title: hebrew ? "המדריך של Freehand DG" : "Freehand DG Manual", icon,
        autoHideMenuBar: true, backgroundColor: look.background, show: false,
        webPreferences: { preload: path.join(MANUAL_DIR, "preload.js"), contextIsolation: true, sandbox: true,
          nodeIntegration: false, spellcheck: false },
      });
      window.setMenuBarVisibility(false);
      const here = window.webContents;
      // links never navigate the viewer or open windows of their own: a web link goes to the default browser
      here.setWindowOpenHandler(({ url }) => { const out = externalUrl(url); if (out) shell.openExternal(out); return { action: "deny" }; });
      here.on("will-navigate", (event, url) => {
        if (url === here.getURL() || /^file:/.test(url) && url.split("#")[0] === here.getURL().split("#")[0]) return;
        event.preventDefault();
        const out = externalUrl(url);
        if (out) shell.openExternal(out);
      });
      window.on("closed", () => { window = null; });
      const shown = window;
      shown.once("ready-to-show", () => { if (!shown.isDestroyed()) shown.show(); });
      // the Hebrew manual when there is one: the direction follows the file that will be shown
      const rtl = hebrew && fs.existsSync(MANUAL_FILE_HE);
      await shown.loadFile(path.join(MANUAL_DIR, "viewer.html"), { query: themeQuery(look, rtl ? "he" : "en") });
      if (!shown.isDestroyed() && !shown.isVisible()) shown.show();
      return shown;
    },
    window: () => window,
  };
}

module.exports = { createManual, externalUrl, manualPayload, MANUAL_FILE, MANUAL_FILE_HE, MANUAL_DIR };
