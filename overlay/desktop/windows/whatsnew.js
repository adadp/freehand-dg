// What's new (the unofficial Windows build): a window of its own, designed like About and the update window, that opens
// on the first launch after an update and from Help -> What's new. Both open the same window: every release on the
// left, the newest selected (0.1.5-win.7; before, an update opened only the releases since the old version). It follows ADADP CAB's What's new dialog: the
// versions on one side, a release's changes on the other, and a footer checkbox, "Show again on next launch", which is
// off every time the window opens. Closing the window (Esc, the title bar, quitting) acknowledges what was shown: it
// is not shown again on the next launch, unless that box was ticked.
//
// Each release lists two sections: what the original FreeHand (microsoft/FreeHand) changed, shown with the first
// release based on a new upstream version, and what this Windows build changed. Both come from whatsnew/releases.json of
// this repository, copied into the app at build time (scripts/Build-FreehandWindows.ps1), in the supported languages;
// scripts/check-whatsnew.js checks it against CHANGELOG.md.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { t, nativeLocale } = require("./language");
const locales = require("./locales");
const { resolveTheme, themeQuery } = require("./themes");

const WHATSNEW_DIR = path.join(__dirname, "whatsnew");
const DATA_FILE = path.join(WHATSNEW_DIR, "releases.json");
const WIDTH = 800, HEIGHT = 580;
// an install whose state does not say which version it came from (0.1.5-win.3 did not keep one) is taken to come from here
const ASSUMED_FROM = "0.1.5-win.3";

const WORDS = {
  title: "What's new in Freehand DG", windowTitle: "What's new in Freehand DG", subtitleAll: "Changes in every release of this Windows build.", versions: "Release versions", loading: "Loading changes…",
  upstream: "The original FreeHand (Microsoft)", port: "This Windows build",
  upstreamNew: "FreeHand {v}, released {d}", upstreamNone: "No changes in the original FreeHand: this release is still based on FreeHand {v}.",
  portNone: "Nothing was recorded for this release.", unavailable: "The release notes are not available in this build.",
  showAgain: "Show again on next launch", anytime: "Available anytime from Help → What's new.",
  security: "Security", added: "Added", changed: "Changed", fixed: "Fixed",
};

// 0.1.5-win.3 -> [0, 1, 5, 3]; null for anything that is not one of this build's versions
function parseVersion(version) {
  const m = /^(\d+)\.(\d+)\.(\d+)-win\.(\d+)$/.exec(String(version || ""));
  return m ? m.slice(1).map(Number) : null;
}
function compareVersions(a, b) {
  const x = parseVersion(a), y = parseVersion(b);
  if (!x || !y) return 0;
  for (let i = 0; i < 4; i++) if (x[i] !== y[i]) return x[i] < y[i] ? -1 : 1;
  return 0;
}

// the bundled data, or an empty one when it is missing or damaged (the window then says so)
function loadReleases(file = DATA_FILE) {
  try {
    const data = JSON.parse(fs.readFileSync(file, "utf8"));
    const releases = Array.isArray(data.releases) ? data.releases.filter((r) => r && parseVersion(r.version) && Array.isArray(r.items)) : [];
    releases.sort((a, b) => compareVersions(b.version, a.version));
    return { upstream: data.upstream && typeof data.upstream === "object" ? data.upstream : {}, releases };
  } catch {
    return { upstream: {}, releases: [] };
  }
}

// Whether to open on this start, and the version the person came from. `state` is state.json as the app started.
//   - ticked "Show again on next launch" last time: again, with what was shown then
//   - another version than the one last acknowledged: the releases since it
//   - nothing saved and nothing else saved either: a fresh install, which has nothing to catch up on
//   - nothing saved but other settings are: an update from a build that did not keep this
function decide(state, current) {
  const saved = state && state.whatsNew && typeof state.whatsNew === "object" ? state.whatsNew : null;
  if (saved && typeof saved.lastSeen === "string") {
    const order = compareVersions(saved.lastSeen, current);
    if (order > 0) return { show: false };                                    // an older build over a newer one
    if (order < 0) {
      const earlier = saved.showNextLaunch === true && typeof saved.from === "string" && compareVersions(saved.from, saved.lastSeen) < 0;
      return { show: true, from: earlier ? saved.from : saved.lastSeen };
    }
    return saved.showNextLaunch === true ? { show: true, from: typeof saved.from === "string" ? saved.from : null } : { show: false };
  }
  if (!state || Object.keys(state).length === 0) return { show: false, fresh: true };
  return { show: true, from: ASSUMED_FROM };
}

// what to keep once the window has been closed: this version is seen; the box says whether to show it again
function acknowledged(previous, current, again, from) {
  const next = { lastSeen: current, showNextLaunch: again === true };
  if (again === true && typeof from === "string") next.from = from;
  const result = { ...(previous && typeof previous === "object" ? previous : {}), ...next };
  if (!next.from) delete result.from;
  return result;
}

// the releases a window shows: every one since `from` up to this version, newest first; with no `from`, this version's
function releasesSince(data, from, current) {
  const known = data.releases.filter((r) => compareVersions(r.version, current) <= 0);
  const chosen = from ? known.filter((r) => compareVersions(r.version, from) > 0) : known.slice(0, 1);
  return chosen.length ? chosen : known.slice(0, 1);
}

function whatsNewWords(language) {
  const words = {};
  for (const [key, text] of Object.entries(WORDS)) words[key] = t(text, language);
  return { ...words, lang: nativeLocale(language).tag, dir: nativeLocale(language).dir };
}

// the data in one language, as the page draws it
function viewFor(data, { language = "en", current, mode = "since", from = null }) {
  const locale = locales.resolve(language);
  const pick = (item) => {
    const translated = typeof item[locale.id] === "string" && item[locale.id].trim();
    const text = translated ? item[locale.id] : String(item.en || "");
    return { kind: item.kind, text, ...(locale.id !== "en" && !translated ? { lang: "en" } : {}) };
  };
  const list = mode === "all" ? data.releases.filter((r) => compareVersions(r.version, current) <= 0) : releasesSince(data, from, current);
  return {
    current, mode,
    releases: list.map((release) => {
      const upstream = data.upstream[release.base];
      return { version: release.version, date: release.date, base: release.base,
        upstream: { base: release.base, isNew: release.baseIsNew === true && Boolean(upstream),
          date: upstream ? upstream.date : "", items: release.baseIsNew && upstream ? upstream.items.map(pick) : [] },
        port: release.items.map(pick) };
    }),
  };
}

function createWhatsNewWindow({ BrowserWindow, ipcMain, nativeTheme, getParent, pageTheme, icon, iconDataUrl, language = () => "en",
  currentVersion, readState, remember, data = loadReleases() }) {
  let window = null, again = false, shown = null;
  const trusted = (event) => { if (!window || event.sender !== window.webContents) throw new Error("Untrusted window"); };
  ipcMain.handle("whatsnew-load", (event) => {
    trusted(event);
    return { words: whatsNewWords(language()), icon: iconDataUrl ? iconDataUrl() : "", view: shown };
  });
  ipcMain.handle("whatsnew-again", (event, value) => { trusted(event); again = value === true; return again; });
  ipcMain.handle("whatsnew-ready", (event) => { trusted(event); if (!window.isVisible()) window.show(); return true; });
  // what closing records, once per window, whichever way the window goes (Esc, the title bar, quitting)
  let acknowledgedOnce = true;
  const acknowledge = () => {
    if (acknowledgedOnce) return;
    acknowledgedOnce = true;
    try { remember({ whatsNew: acknowledged(readState().whatsNew, currentVersion, again, shown && shown.from) }); }
    catch { /* not worth stopping for */ }
  };
  // Esc asks the window to close through here: acknowledged first, then closed
  ipcMain.handle("whatsnew-close", (event) => { trusted(event); acknowledge(); window.close(); return true; });
  return {
    // One window for both ways in (0.1.5-win.7): after an update and from Help -> What's new it lists every release on
    // the left, the newest one selected. `mode` is still accepted from callers that pass it, and ignored; `from` is
    // only what closing remembers for "Show again on next launch".
    async open({ from = null } = {}) {
      if (window && !window.isDestroyed()) { window.show(); window.focus(); return window; }
      again = false; acknowledgedOnce = false;
      shown = { ...viewFor(data, { language: language(), current: currentVersion, mode: "all", from }), from };
      const look = resolveTheme(await pageTheme(), Boolean(nativeTheme?.shouldUseDarkColors));
      const parent = getParent ? getParent() : null;
      window = new BrowserWindow({
        width: WIDTH, height: HEIGHT, useContentSize: true, resizable: false, minimizable: false, maximizable: false,
        title: t(WORDS.windowTitle, language()), icon, show: false, autoHideMenuBar: true,
        backgroundColor: look.background, ...(parent && !parent.isDestroyed() ? { parent } : {}),
        webPreferences: { preload: path.join(WHATSNEW_DIR, "preload.js"), contextIsolation: true, sandbox: true,
          nodeIntegration: false, spellcheck: false },
      });
      window.setMenuBarVisibility(false);
      const mine = window, here = mine.webContents;
      here.setWindowOpenHandler(() => ({ action: "deny" }));
      here.on("will-navigate", (event) => event.preventDefault());
      here.on("before-input-event", (event, input) => {
        if (input.type === "keyDown" && input.key === "Escape") { event.preventDefault(); mine.close(); }
      });
      mine.on("close", acknowledge);
      mine.on("closed", () => { acknowledge(); if (window === mine) window = null; });
      // shown when the page has drawn (whatsnew-ready); if it never says, a moment after it is drawn
      mine.once("ready-to-show", () => setTimeout(() => { if (!mine.isDestroyed() && !mine.isVisible()) mine.show(); }, 700));
      await mine.loadFile(path.join(WHATSNEW_DIR, "whatsnew.html"), { query: themeQuery(look, language()) });
      return window;
    },
    window: () => window,
  };
}

// Called only after the main local document finishes loading. Never put a second window over its splash.
async function afterStartupAnimation(parent) {
  if (!parent || parent.isDestroyed()) return false;
  try {
    return await parent.webContents.executeJavaScript(`new Promise(resolve => {
      const root = document.documentElement;
      if (!root.classList.contains("splashing")) { resolve(true); return; }
      const observer = new MutationObserver(check);
      const timer = setTimeout(() => finish(false), 10500);
      function finish(ok) { observer.disconnect(); clearTimeout(timer); resolve(ok); }
      function check() { if (!root.classList.contains("splashing")) finish(true); }
      observer.observe(root, { attributes: true, attributeFilter: ["class"] });
      check();
    })`);
  } catch { return false; } // navigation, window closure or failed page: leave news for a later launch
}
module.exports = { afterStartupAnimation, createWhatsNewWindow, loadReleases, parseVersion, compareVersions, decide, acknowledged, releasesSince, viewFor,
  whatsNewWords, WORDS, WHATSNEW_DIR, DATA_FILE, ASSUMED_FROM };
