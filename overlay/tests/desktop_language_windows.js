// The desktop shell in Hebrew (unofficial Windows build): application menu, tray menu, update, recovery and About dialogs
// follow the page's language (desktop/windows/language.js); the manual viewer picks the Hebrew manual and reads it right to left.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const lang = require("../desktop/windows/language.js");
const { aboutInfo } = require("../desktop/windows/about.js");
const { manualPayload, MANUAL_FILE_HE } = require("../desktop/windows/manual.js");

const read = (...p) => fs.readFileSync(path.join(__dirname, "..", ...p), "utf8");
const main = read("desktop", "main.js");
const HEBREW = /[\u0590-\u05ff]/;

test("every word of the application menu and the tray menu has a Hebrew label", () => {
  const wanted = new Set();
  for (const m of main.matchAll(/\bt\("([^"]+)"\)/g)) wanted.add(m[1]);
  for (const m of main.matchAll(/lang\.role\("\w+", "([^"]+)"\)/g)) wanted.add(m[1]);
  for (const m of read("desktop", "windows", "tray.js").matchAll(/\bt\("([^"]+)"\)/g)) wanted.add(m[1]);
  for (const [, label] of main.matchAll(/\["\w+", "([A-Za-z ]+)", "Alt\+\d"\]/g)) wanted.add(label);   // the View items
  for (const word of ["File", "Edit", "View", "Window", "Help", "Freehand DG Manual", "Check for Updates…", "About Freehand DG",
    "Show Freehand DG", "Quit", "Minimize", "Close"]) wanted.add(word);
  assert.ok(wanted.size >= 30, `found only ${wanted.size} labels`);
  const names = new Set(["Git"]);                       // a product name stays in English
  const missing = [...wanted].filter((w) => !names.has(w) && !HEBREW.test(lang.t(w, "he")));
  assert.deepEqual(missing, []);
  assert.equal(lang.t("File", "en"), "File");
});

test("every message of the update, recovery and About dialogs has a Hebrew text", () => {
  const strings = new Set();
  for (const file of [["desktop", "updates.js"], ["desktop", "main.js"], ["desktop", "windows", "about.js"]]) {
    const text = read(...file);
    for (const m of text.matchAll(/(?:message|detail|title): "([^"$`]{12,})"|buttons: \[([^\]]+)\]|"([A-Z][^"$`]{25,}[.…])"/g)) {
      if (m[1]) strings.add(m[1]);
      if (m[2]) for (const b of m[2].matchAll(/"([^"]+)"/g)) strings.add(b[1]);
      if (m[3]) strings.add(m[3]);
    }
  }
  const skip = /^(Missing|Update is no longer|Installer refused|Update download failed|Untrusted|Invalid|Not available|No window|No update|The bundled CLI is missing\. Reinstall|This Mac|This release is not marked|Missing update|Installation help|Microsoft;|Released builds include the CLI\. For a source checkout, install it with:\\n)/;
  const missing = [...strings].filter((s) => !skip.test(s) && !HEBREW.test(lang.t(s, "he")));
  assert.deepEqual(missing, []);
});

test("messages with a version or a name are translated; Chinese now has a native catalog", () => {
  assert.match(lang.t("Freehand DG 0.1.4-win.2 is available", "he"), /^Freehand DG 0\.1\.4-win\.2 [\u0590-\u05ff]+$/);
  assert.match(lang.t("You're up to date on the stable channel.", "he"), /stable/);
  assert.equal(lang.t("Freehand DG 1.0 is available", "en"), "Freehand DG 1.0 is available");
  assert.equal(lang.set("zh"), "zh");
  assert.equal(lang.t("File"), "文件");
  assert.equal(lang.nativeLocale().tag, "zh-CN");
  assert.equal(lang.set("he"), "he");
  assert.equal(lang.t("File"), "קובץ");
  assert.deepEqual(lang.role("copy", "Copy"), { role: "copy", label: "העתקה" });
  lang.set("en");
  assert.deepEqual(lang.role("copy", "Copy"), { role: "copy" });
  const out = lang.dialogOptions({ type: "info", message: "Update postponed.", detail: "Later", buttons: ["Download", "Later"], cancelId: 1 }, "he");
  assert.equal(out.cancelId, 1);
  assert.ok([out.message, out.detail, ...out.buttons].every((s) => HEBREW.test(s)));
});

test("the About window is translated line by line, and its facts stay as they were", () => {
  const info = aboutInfo({ freehandUpstream: { tag: "v0.1.4", commit: "abcdef1234567" } }, "0.1.4-win.2");
  const he = lang.dialogOptions(info, "he");
  assert.match(he.title, /אודות Freehand/);
  assert.match(he.detail, /microsoft\/FreeHand v0\.1\.4 \([\u0590-\u05ff]+ abcdef123456\)/);
  assert.match(he.detail, /https:\/\/github\.com\/adadp\/freehand-dg/);
  assert.match(he.detail, /ADADP AI LTD/);
  assert.equal(he.buttons.length, 4);
  assert.ok(he.buttons.every((b) => HEBREW.test(b)));
  assert.equal(info.title, "About Freehand DG");           // English is unchanged
});

test("the page tells the shell its language and the shell rebuilds its menus", () => {
  assert.match(read("desktop", "preload.js"), /setLanguage: process\.platform === "win32"/);
  assert.match(main, /ipcMain\.handle\("set-language"[\s\S]*?buildMenu\(\);\s*if \(tray\) tray\.rebuild\(\);/);
  assert.match(main, /lang\.set\(readState\(\)\.language\);\s*buildMenu\(\);/);            // right at the start
  assert.match(read("src", "freehand", "web", "workbench.js"), /freehandDesktop\?\.setLanguage\?\.\(selectedLanguage\)/);
  assert.match(read("desktop", "electron-builder.win.js"), /"windows\/language\.js"/);
});

test("the tray menu is built again, with its words, when the language changes", () => {
  const { createTray } = require("../desktop/windows/tray.js");
  const { EventEmitter } = require("node:events");
  const app = new EventEmitter();
  const menus = [];
  class Tray extends EventEmitter {
    setToolTip() {} setContextMenu(m) { menus.push(m); } isDestroyed() { return false; } destroy() {}
  }
  const Menu = { buildFromTemplate: (items) => items };
  const win = new EventEmitter();
  let language = "en";
  const tray = createTray({ app, Tray, Menu, Notification: null, image: {}, readState: () => ({}), remember() {},
    checkUpdates() {}, getWindow: () => win, t: (s) => lang.t(s, language) });
  tray.attach(win);
  assert.deepEqual(menus.at(-1).map((i) => i.label).filter(Boolean), ["Show Freehand DG", "Check for Updates…", "Quit"]);
  language = "he";
  tray.rebuild();
  assert.deepEqual(menus.at(-1).map((i) => i.label).filter(Boolean), ["הצגת Freehand DG", "בדיקת עדכונים…", "יציאה"]);
});

test("the manual viewer opens the Hebrew manual right to left, and falls back to English", () => {
  const files = { [MANUAL_FILE_HE]: "# שלום", };
  const reader = (file) => { if (file in files) return files[file]; if (/FREEHAND-MANUAL\.md$/.test(file)) return "# Hello"; throw new Error("gone"); };
  const he = manualPayload(reader, "", false, "he");
  assert.deepEqual([he.markdown, he.lang, he.rtl], ["# שלום", "he", true]);
  const english = manualPayload(reader, "", false, "en");
  assert.deepEqual([english.markdown, english.lang, english.rtl], ["# Hello", "en", false]);
  const fallback = manualPayload((file) => { if (/\.he\.md$/.test(file)) throw new Error("gone"); return "# Hello"; }, "", false, "he");
  assert.deepEqual([fallback.markdown, fallback.lang, fallback.rtl, fallback.requestedLang, fallback.requestedDir], ["# Hello", "en", false, "he", "rtl"]);
  assert.match(fallback.fallback, /[\u0590-\u05ff]/);
  const css = read("desktop", "windows", "manual", "viewer.css");
  assert.match(css, /html\[data-dir="rtl"\] pre[^{]*\{[^}]*direction: ltr/);
  assert.match(css, /html\[data-dir="rtl"\][^{]*\.mermaid[^{]*\{[^}]*direction: ltr/);
  assert.match(read("desktop", "windows", "manual", "viewer.js"), /\.dir = payload\.rtl \? "rtl" : "ltr"/);
});

test("the Hebrew manual exists, has the same diagrams and sections, and keeps code in English", () => {
  const en = read("desktop", "windows", "manual", "FREEHAND-MANUAL.md"), he = read("desktop", "windows", "manual", "FREEHAND-MANUAL.he.md");
  const count = (text, re) => (text.match(re) || []).length;
  assert.equal(count(he, /^```mermaid$/gm), count(en, /^```mermaid$/gm));
  assert.equal(count(he, /^## /gm), count(en, /^## /gm));
  assert.equal(count(he, /^### /gm), count(en, /^### /gm));
  assert.equal(count(he, /^```/gm), count(en, /^```/gm));           // every code block and diagram is closed the same way
  assert.ok(count(he, /[\u0590-\u05ff]/g) > 5000);
  const code = (text) => {                                          // the fenced blocks that are not diagrams
    const blocks = []; let open = null;
    for (const line of text.split("\n")) {
      if (open === null && /^```\w*$/.test(line)) open = { mermaid: line === "```mermaid", lines: [] };
      else if (open && line === "```") { if (!open.mermaid) blocks.push(open.lines.join("\n")); open = null; }
      else if (open) open.lines.push(line);
    }
    return blocks;
  };
  assert.deepEqual(code(he), code(en));                              // commands and paths are untouched
});
