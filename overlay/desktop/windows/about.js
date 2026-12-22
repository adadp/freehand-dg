// Help -> About Freehand DG, in the unofficial Windows build only (desktop/electron-builder.win.js ships this file and
// windows/about/). What it shows comes from package.json as electron-builder.win.js wrote it: the version
// (<upstream>-win.<n>), the upstream tag and commit it was built from, and the repository its updates come from.
// Since 0.1.5-win.2 it is a window of its own (about/), in the page's theme and language, like the manual viewer;
// showAbout, the system's message box, is kept for where that window cannot be made.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { dialogOptions, t } = require("./language");
const { resolveTheme, themeQuery } = require("./themes");

const ABOUT_DIR = path.join(__dirname, "about");

const DISCLAIMER = "Unofficial Windows build, not affiliated with Microsoft. It is not sponsored or endorsed by "
  + "Microsoft; FreeHand is Microsoft's project.";

// The upstream version a Windows build was made from: 0.1.3-win.2 -> 0.1.3, 0.2.0-beta.1.win.1 -> 0.2.0-beta.1.
function upstreamOf(version) {
  return String(version || "").replace(/[-.]win\.\d+$/, "");
}

function aboutInfo(pkg, version, versions = process.versions) {
  const repo = /^[\w.-]+\/[\w.-]+$/.test(pkg.freehandUpdateRepo || "") ? pkg.freehandUpdateRepo
    : "adadp/freehand-windows";
  const upstream = pkg.freehandUpstream || {};
  const tag = upstream.tag || `v${upstreamOf(version)}`;
  const commit = /^[0-9a-f]{7,40}$/.test(upstream.commit || "") ? upstream.commit.slice(0, 12) : "";
  return {
    title: "About Freehand DG",
    message: `${pkg.freehandDisplayName || pkg.productName || "Freehand (Unofficial Windows)"} ${version}`,
    detail: [
      `Built from microsoft/FreeHand ${tag}${commit ? ` (commit ${commit})` : ""} with the Windows port patch.`,
      "",
      DISCLAIMER,
      "",
      `Repository and updates: https://github.com/${repo}`,
      `Electron ${versions.electron || "?"} · Chromium ${versions.chrome || "?"} · Node.js ${versions.node || "?"}`,
      "",
      "FreeHand: Copyright (c) Microsoft Corporation, MIT License.",
      "Windows port: Copyright (c) 2026 ADADP AI LTD, MIT License.",
      "Bundled components (Electron, Chromium, Python and its packages) keep their own licenses.",
    ].join("\n"),
    repoUrl: `https://github.com/${repo}`,
    buttons: ["OK", "Open repository", "License and notices", "Third-party notices"],
  };
}

// The files a button opens, all installed next to the app's .exe by electron-builder.win.js.
function noticeFiles(installDir) {
  return {
    license: path.join(installDir, "NOTICE-UNOFFICIAL.txt"),
    thirdParty: path.join(installDir, "THIRD_PARTY_NOTICES.txt"),
    chromium: path.join(installDir, "LICENSES.chromium.html"),
  };
}

async function showAbout({ dialog, shell, win, language = "en", pkg, version, installDir, fileExists }) {
  const info = aboutInfo(pkg, version);
  const files = noticeFiles(installDir);
  const answer = await dialog.showMessageBox(win, dialogOptions({ type: "info", title: info.title,
    message: info.message, detail: info.detail, buttons: info.buttons, defaultId: 0, cancelId: 0, noLink: true }, language));
  if (answer.response === 1) await shell.openExternal(info.repoUrl);
  else if (answer.response === 2) await shell.openPath(files.license);
  else if (answer.response === 3) {
    await shell.openPath(files.thirdParty);
    if (fileExists(files.chromium)) await shell.openPath(files.chromium);
  }
  return answer.response;
}

// What the About window shows, in the page's language: the same facts as aboutInfo, one by one.
function aboutContent(pkg, version, versions = process.versions, language = "en") {
  const info = aboutInfo(pkg, version, versions);
  const say = (text) => t(text, language);
  const upstream = pkg.freehandUpstream || {};
  const tag = upstream.tag || `v${upstreamOf(version)}`;
  const commit = /^[0-9a-f]{7,40}$/.test(upstream.commit || "") ? upstream.commit.slice(0, 12) : "";
  return {
    lang: language === "he" ? "he" : "en",
    dir: language === "he" ? "rtl" : "ltr",
    title: say(info.title),
    product: pkg.freehandDisplayName || pkg.productName || "Freehand (Unofficial Windows)",
    version: String(version || ""),
    rows: [
      [say("Version"), String(version || "")],
      [say("Delivery Guard"), "0.3.0"],
      ...(pkg.freehandDisplayName ? [[say("Installed product"), pkg.freehandDisplayName]] : []),
      // the commit is isolated, so in Hebrew its digits do not join the word before it
      [say("Upstream version"), `microsoft/FreeHand ${tag}${commit ? ` (${say("commit")} ${language === "he" ? `\u2066${commit}\u2069` : commit})` : ""}`],
      [say("Repository and updates"), info.repoUrl],
      [say("Runtime"), `Electron ${versions.electron || "?"} · Chromium ${versions.chrome || "?"} · Node.js ${versions.node || "?"}`],
    ],
    built: say(`Built from microsoft/FreeHand ${tag}${commit ? ` (commit ${commit})` : ""} with the Windows port patch.`),
    note: say(DISCLAIMER),
    copyright: [say("Windows port: Copyright (c) 2026 ADADP AI LTD, MIT License."),
      say("FreeHand: Copyright (c) Microsoft Corporation, MIT License."),
      say("Bundled components (Electron, Chromium, Python and its packages) keep their own licenses.")],
    repoUrl: info.repoUrl,
    links: { repo: say("Open repository"), license: say("License and notices"), thirdParty: say("Third-party notices") },
  };
}

// The About window: made once, brought to the front when it is open. Its theme is known before it is made, so it
// opens in its colours (themes.js). It is wide enough that no line breaks for a word or two, takes the height of what it
// shows (about-fit), and is shown once it has it; Esc or the title bar's close button closes it.
const ABOUT_WIDTH = 740, ABOUT_HEIGHT = 520, ABOUT_MIN = 360, ABOUT_MAX = 760;
function createAbout({ BrowserWindow, ipcMain, shell, nativeTheme, getParent, pageTheme, icon, iconDataUrl,
  language = () => "en", pkg, version, installDir, fileExists = fs.existsSync, versions = process.versions }) {
  let window = null;
  const trusted = (event) => { if (!window || event.sender !== window.webContents) throw new Error("Untrusted window"); };
  ipcMain.handle("about-load", (event) => {
    trusted(event);
    return { ...aboutContent(pkg, version, versions, language()), icon: iconDataUrl ? iconDataUrl() : "" };
  });
  ipcMain.handle("about-action", async (event, action) => {
    trusted(event);
    const files = noticeFiles(installDir);
    if (action === "repo") { await shell.openExternal(aboutInfo(pkg, version, versions).repoUrl); return true; }
    if (action === "license") { await shell.openPath(files.license); return true; }
    if (action === "third-party") {
      await shell.openPath(files.thirdParty);
      if (fileExists(files.chromium)) await shell.openPath(files.chromium);
      return true;
    }
    if (action === "close") { if (window && !window.isDestroyed()) window.close(); return true; }
    return false;
  });
  ipcMain.handle("about-fit", (event, height) => {
    trusted(event);
    const h = Math.round(Number(height));
    if (Number.isFinite(h) && h > 0) window.setContentSize(ABOUT_WIDTH, Math.min(ABOUT_MAX, Math.max(ABOUT_MIN, h)));
    if (!window.isVisible()) window.show();
    return true;
  });
  return {
    async open() {
      if (window && !window.isDestroyed()) { window.show(); window.focus(); return window; }
      const look = resolveTheme(await pageTheme(), Boolean(nativeTheme?.shouldUseDarkColors));
      const parent = getParent ? getParent() : null;
      window = new BrowserWindow({
        width: ABOUT_WIDTH, height: ABOUT_HEIGHT, useContentSize: true, resizable: false, minimizable: false, maximizable: false,
        fullscreenable: false, title: t("About Freehand DG", language()), icon, show: false, autoHideMenuBar: true,
        backgroundColor: look.background, ...(parent && !parent.isDestroyed() ? { parent } : {}),
        webPreferences: { preload: path.join(ABOUT_DIR, "preload.js"), contextIsolation: true, sandbox: true,
          nodeIntegration: false, spellcheck: false },
      });
      window.setMenuBarVisibility(false);
      const shown = window, here = shown.webContents;
      here.setWindowOpenHandler(() => ({ action: "deny" }));
      here.on("will-navigate", (event) => event.preventDefault());
      // Esc closes it even before its page has its own listener
      here.on("before-input-event", (event, input) => {
        if (input.type === "keyDown" && input.key === "Escape") { event.preventDefault(); shown.close(); }
      });
      shown.on("closed", () => { if (window === shown) window = null; });
      // shown when the page has its height (about-fit); if it never says, once it is drawn and a moment later
      shown.once("ready-to-show", () => setTimeout(() => { if (!shown.isDestroyed() && !shown.isVisible()) shown.show(); }, 700));
      await shown.loadFile(path.join(ABOUT_DIR, "about.html"), { query: themeQuery(look, language()) });
      return shown;
    },
    window: () => window,
  };
}

module.exports = { ABOUT_WIDTH, aboutInfo, aboutContent, createAbout, noticeFiles, showAbout, upstreamOf, DISCLAIMER, ABOUT_DIR };
