// The update window (Help -> Check for Updates…, the tray's Check for Updates…, Settings): what the updater is doing,
// in the page's theme and language, like About. It shows checking, up to date, an update with its notes and Download,
// the download's progress, Restart to update, and what went wrong with a way to try again or download it by hand. It
// replaces the system's message boxes the updater used to show (desktop/updates.js still has them for other systems).
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
const path = require("node:path");
const { t, nativeLocale } = require("./language");
const locales = require("./locales");
const { resolveTheme, themeQuery } = require("./themes");

const UPDATE_DIR = path.join(__dirname, "update");
const WIDTH = 640, HEIGHT = 240, MIN = 150, MAX = 560;

// every word the window shows; {v} is a version, {a} and {b} amounts, filled in by the page
const WORDS = {
  title: "Software update", checking: "Checking for updates…", checkingDetail: "Looking for a newer Freehand DG on GitHub.",
  none: "Freehand DG is up to date", noneDetail: "You have version {v}, the newest available.",
  available: "Freehand DG {v} is available", availableDetail: "You have version {v}.", notes: "What's new",
  notesTooLarge: "The release notes are too large to display here. Open Release notes for the full description.",
  notesMissing: "The release notes are not available in this build.",
  notesComplete: "No matching language section was identified. Showing the full release description.",
  download: "Download", later: "Later", releaseNotes: "Release notes",
  downloading: "Downloading Freehand DG {v}…", progress: "{a} of {b}",
  ready: "Ready to install", readyDetail: "Freehand DG {v} has been downloaded. Restart Freehand DG to finish updating; it is also installed when you quit.",
  restart: "Restart to update", busy: "Finish running tasks and close terminals first; the update is kept.",
  failedToStart: "The installer could not start. Your update is kept; try again.",
  installing: "Installing…", installingDetail: "Freehand DG will open again in a moment.",
  error: "Couldn't update", errorCheck: "Check your connection and try again, or download the installer yourself.",
  errorDownload: "The download did not finish. Try again, or download the installer yourself.",
  retry: "Try again", openDownload: "Open download page",
};

function updateWords(language) {
  const words = {};
  for (const [key, text] of Object.entries(WORDS)) words[key] = t(text, language);
  const locale = nativeLocale(language);
  return { ...words, lang: locale.tag, dir: locale.dir, notesLanguage: locale.name, notesLanguages: locales.enabled.map(e => e.name) };
}

// what the updater says, with its error in the window's language where the shell knows the words
const localized = (view, language) => view && view.detail ? { ...view, detail: t(view.detail, language) } : view;

function createUpdateWindow({ BrowserWindow, ipcMain, shell, nativeTheme, getParent, pageTheme, icon, iconDataUrl,
  language = () => "en", updates }) {
  let window = null;
  const trusted = (event) => { if (!window || event.sender !== window.webContents) throw new Error("Untrusted window"); };
  const safe = (url) => typeof url === "string" && /^https:\/\/github\.com\/[\w.-]+\/[\w.-]+\/releases\//.test(url);
  ipcMain.handle("update-load", (event) => {
    trusted(event);
    return { words: updateWords(language()), state: localized(updates.state(), language()), icon: iconDataUrl ? iconDataUrl() : "" };
  });
  // the page's height for the state it shows; the window is shown once it has it
  ipcMain.handle("update-fit", (event, height) => {
    trusted(event);
    const h = Math.round(Number(height));
    if (Number.isFinite(h) && h > 0) window.setContentSize(WIDTH, Math.min(MAX, Math.max(MIN, h)));
    if (!window.isVisible()) window.show();
    return true;
  });
  ipcMain.handle("update-action", async (event, action) => {
    trusted(event);
    const now = updates.state();
    if (action === "check") return updates.check({ interactive: true });
    if (action === "download") return updates.download();
    if (action === "restart") return updates.restart();
    if (action === "notes" && safe(now.url)) { await shell.openExternal(now.url); return true; }
    if (action === "open-download" && safe(now.download || now.url)) { await shell.openExternal(now.download || now.url); return true; }
    if (action === "later" || action === "close") { if (window && !window.isDestroyed()) window.close(); return true; }
    return false;
  });
  return {
    // the updater's news, for an open window
    state(view) { if (window && !window.isDestroyed()) window.webContents.send("update-state", localized(view, language())); },
    async open({ check = true } = {}) {
      if (!window || window.isDestroyed()) {
        const look = resolveTheme(await pageTheme(), Boolean(nativeTheme?.shouldUseDarkColors));
        const parent = getParent ? getParent() : null;
        window = new BrowserWindow({
          width: WIDTH, height: HEIGHT, useContentSize: true, resizable: false, minimizable: false, maximizable: false,
          fullscreenable: false, title: t(WORDS.title, language()), icon, show: false, autoHideMenuBar: true,
          backgroundColor: look.background, ...(parent && !parent.isDestroyed() ? { parent } : {}),
          webPreferences: { preload: path.join(UPDATE_DIR, "preload.js"), contextIsolation: true, sandbox: true,
            nodeIntegration: false, spellcheck: false },
        });
        window.setMenuBarVisibility(false);
        const shown = window, here = shown.webContents;
        here.setWindowOpenHandler(() => ({ action: "deny" }));
        here.on("will-navigate", (event) => event.preventDefault());
        here.on("before-input-event", (event, input) => {
          if (input.type === "keyDown" && input.key === "Escape") { event.preventDefault(); shown.close(); }
        });
        shown.on("closed", () => { if (window === shown) window = null; });
        // shown when the page has its height (update-fit); if it never says, once it is drawn and a moment later
        shown.once("ready-to-show", () => setTimeout(() => { if (!shown.isDestroyed() && !shown.isVisible()) shown.show(); }, 700));
        await shown.loadFile(path.join(UPDATE_DIR, "update.html"), { query: themeQuery(look, language()) });
      } else { window.show(); window.focus(); }
      if (check) updates.check({ interactive: true });
      return window;
    },
    window: () => window,
  };
}

module.exports = { createUpdateWindow, updateWords, localized, WORDS, UPDATE_DIR };
