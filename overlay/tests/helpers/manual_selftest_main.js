// Run by tests/desktop_manual_windows.js with Electron: opens the manual viewer exactly as Help -> Freehand Manual does
// and reports what it drew, as one JSON line. Nothing is shown (the window is hidden) and nothing is fetched.
const { app, BrowserWindow, ipcMain, shell, nativeTheme, session } = require("electron");
const path = require("node:path");
const opened = [];
shell.openExternal = async (url) => { opened.push(url); };
app.disableHardwareAcceleration();
const THEME = process.env.MANUAL_THEME || "dark";
const LANGUAGE = process.env.MANUAL_LANG || "en";
const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));
app.whenReady().then(async () => {
  const requests = [];
  session.defaultSession.webRequest.onBeforeRequest((details, done) => {
    requests.push(details.url); done({ cancel: /^https?:/i.test(details.url) });
  });
  const { createManual } = require(path.join(__dirname, "..", "..", "desktop", "windows", "manual.js"));
  const manual = createManual({ BrowserWindow, ipcMain, shell, nativeTheme, pageTheme: async () => THEME, language: () => LANGUAGE });
  const win = await manual.open();
  win.hide();
  let info = null;
  for (let i = 0; i < 60 && !info; i++) {                       // the diagrams are drawn after the page loads
    await sleep(500);
    const ready = await win.webContents.executeJavaScript(
      "document.querySelectorAll('div.mermaid svg').length + document.querySelectorAll('.diagram-error').length");
    if (ready > 0 && await win.webContents.executeJavaScript("document.querySelectorAll('div.mermaid').length") === ready) {
      info = await win.webContents.executeJavaScript(`(() => {
        const main = document.getElementById("doc");
        const first = main.querySelector('a[href^="#"]');
        first.click();
        const anchored = document.getElementById(decodeURIComponent(first.getAttribute("href").slice(1))) !== null;
        const missingAnchors = [...main.querySelectorAll('a[href^="#"]')].map(a=>a.getAttribute("href"))
          .filter(href=>!document.getElementById(decodeURIComponent(href.slice(1))));
        const out = main.querySelector('a[href^="https://"]');
        out.click();
        return { svgs: document.querySelectorAll("div.mermaid svg").length, errors: document.querySelectorAll(".diagram-error").length,
          headings: main.querySelectorAll("h2").length, tables: main.querySelectorAll("table").length,
          toc: document.querySelectorAll("#toc a").length, theme: document.documentElement.dataset.theme,
          title: document.title, anchored, missingAnchors, clicked: out.href, lang: document.documentElement.lang, dir: document.documentElement.dir,
          fallback: main.querySelector(".manual-fallback")?.lang || null,
          codeLtr: [...main.querySelectorAll("pre")].every(x => getComputedStyle(x).direction === "ltr"), scripts: main.querySelectorAll("script, iframe, form").length,
          background: getComputedStyle(document.body).backgroundColor };
      })()`);
    }
  }
  await sleep(300);
  const remote = requests.filter((url) => /^https?:/i.test(url));
  console.log("RESULT " + JSON.stringify({ info, opened, remote }));
  app.exit(info ? 0 : 1);
});
