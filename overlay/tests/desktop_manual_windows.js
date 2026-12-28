// Help -> Freehand DG Manual (F1) and Settings -> Freehand DG Manual in the unofficial Windows build:
// desktop/windows/manual.js and the offline viewer in desktop/windows/manual/.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const os = require("node:os");
const { spawnSync } = require("node:child_process");
const { test } = require("node:test");
const { externalUrl, manualPayload, MANUAL_FILE, MANUAL_FILE_HE, MANUAL_DIR } = require("../desktop/windows/manual.js");
const lib = require("../desktop/windows/manual/viewer-lib.js");
const locales = require("../desktop/windows/locales");

const read = (...p) => fs.readFileSync(path.join(__dirname, "..", ...p), "utf8");
const manualText = fs.readFileSync(MANUAL_FILE, "utf8");

test("only web and mail links leave the viewer", () => {
  assert.equal(externalUrl("https://github.com/adadp/freehand-dg"), "https://github.com/adadp/freehand-dg");
  assert.equal(externalUrl("mailto:someone@example.com"), "mailto:someone@example.com");
  for (const bad of ["file:///C:/Windows/System32/cmd.exe", "javascript:alert(1)", "ms-msdt:/id", "#x", "", undefined, "not a url"]) {
    assert.equal(externalUrl(bad), null, String(bad));
  }
});

test("the theme is the app's own, or the system's when it follows the system", () => {
  const fake = () => "# x";
  const base = (...args) => { const { words, requestedLang, requestedDir, fallback, ...payload } = manualPayload(...args);
    assert.equal(requestedLang, "en"); assert.equal(requestedDir, "ltr"); assert.equal(fallback, "");
    assert.equal(words.contents, "Contents"); return payload; };
  assert.deepEqual(base(fake, "light", true), { markdown: "# x", theme: "light", palette: "", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(base(fake, "dark", false), { markdown: "# x", theme: "dark", palette: "", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(base(fake, "", true), { markdown: "# x", theme: "dark", palette: "", followSystem: true, lang: "en", rtl: false });
  // the Windows build's two more themes: a palette on a light or dark base
  assert.deepEqual(base(fake, "cab-parchment", true), { markdown: "# x", theme: "light", palette: "cab-parchment", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(base(fake, "omarchy", false), { markdown: "# x", theme: "dark", palette: "omarchy", followSystem: false, lang: "en", rtl: false });
  assert.equal(manualPayload(() => { throw new Error("gone"); }, "", false).markdown, null);
});

test("heading ids match GitHub's, so every # link of the manual lands somewhere", () => {
  assert.equal(lib.slug("2. Freehand DG for Windows (adadp/freehand-dg)"),
    "2-freehand-dg-for-windows-adadpfreehand-dg");
  const next = lib.slugger();
  assert.deepEqual([next("Install"), next("Install"), next("Install")], ["install", "install-1", "install-2"]);
  const next2 = lib.slugger();
  const ids = new Set(manualText.split("\n").filter((l) => /^#{1,6} /.test(l) && !l.startsWith("```"))
    .map((l) => next2(l.replace(/^#+\s+/, "").replace(/[*`]/g, ""))));
  const anchors = [...manualText.matchAll(/\]\(#([^)]+)\)/g)].map((m) => m[1]);
  assert.ok(anchors.length >= 4);
  for (const anchor of anchors) assert.ok(ids.has(anchor), `no heading for #${anchor}`);
  assert.deepEqual(["#a", "https://x.y", "http://x.y", "mailto:a@b.c", "file:///x", "javascript:1", "docs/a.md", "", null].map(lib.linkKind),
    ["anchor", "external", "external", "external", "none", "none", "none", "none", "none"]);
});


test("each staged manual preserves the canonical literal examples and diagram/heading structure", () => {
  const structure = raw => {
    const text=raw.replace(/\r\n/g,"\n");
    const fences=[...text.matchAll(/^```([^\n]*)\n([\s\S]*?)^```[ \t]*$/gm)];
    const prose=text.replace(/^```[^\n]*\n[\s\S]*?^```[ \t]*$/gm,"");
    return {literal:fences.filter(m=>m[1].trim()!=="mermaid").map(m=>[m[1],m[2]]),
      diagrams:fences.filter(m=>m[1].trim()==="mermaid").length,
      headings:[...prose.matchAll(/^(#{1,6})\s+/gm)].map(m=>m[1].length)};
  };
  const en=structure(manualText);
  assert.equal(en.diagrams,5);assert.equal(en.literal.length,4);assert.equal(en.headings.length,27);
  for(const locale of locales.entries) {
    const file=locale.id==="en"?MANUAL_FILE:path.join(MANUAL_DIR,"FREEHAND-MANUAL."+locale.id+".md");
    if(!fs.existsSync(file)) {
      assert.ok(locales.enabled.length<9, "missing fully enabled manual "+locale.id);
      continue; // source-only fixtures before the translator's handoff
    }
    const actual=structure(fs.readFileSync(file,"utf8"));
    assert.deepEqual(actual.literal,en.literal,locale.id+" literal examples");
    assert.deepEqual(actual.headings,en.headings,locale.id+" heading hierarchy");
    assert.equal(actual.diagrams,en.diagrams,locale.id+" diagram count");
  }
});

test("the bundled manual is English, has its diagrams and the footer", () => {
  assert.equal((manualText.match(/^```mermaid$/gm) || []).length >= 5, true);
  assert.match(manualText, /Help → Freehand DG Manual/);
  assert.match(manualText, /Community Windows build maintained by ADADP AI\. Not affiliated with Microsoft\./);
  assert.ok((manualText.match(/[\u0590-\u05ff]/g) || []).length <= 25, "the manual is English: Hebrew appears only as the language name");
});

test("Help -> Freehand DG Manual (F1) is a menu item of the Windows build and Settings has the same entry", () => {
  const main = read("desktop", "main.js");
  assert.match(main, /label: t\("Freehand DG Manual"\), accelerator: "F1", click: \(\) => openManual\(\)/);
  assert.match(main, /\.\.\.\(WINDOWS \? \[\{ label: t\("Freehand DG Manual"\)/);          // Windows only
  assert.match(main, /ipcMain\.handle\("open-manual"/);
  assert.match(read("desktop", "preload.js"), /openManual: process\.platform === "win32" \? \(\) => ipcRenderer\.invoke\("open-manual"\)/);
  const app = read("src", "freehand", "web", "app.js");
  assert.match(app, /\["about", "About"\],\s*\["manual", "Freehand DG Manual"\]/);
  assert.match(app, /SETTINGS_GROUPS = \{ mcp: "Tools", usage: "Data", about: "Freehand DG" \}/);   // under the Freehand DG group
  assert.match(app, /desktop\.openManual\(\)/);
  const builder = read("desktop", "electron-builder.win.js");
  assert.match(builder, /"windows\/manual\.js"/);
  assert.match(builder, /"windows\/manual\/\*\*\/\*"/);
  assert.match(builder, /THIRD_PARTY_MANUAL_VIEWER\.txt/);
});

test("the viewer works offline: local scripts, a strict policy, no network address", () => {
  const html = read("desktop", "windows", "manual", "viewer.html");
  const csp = html.match(/Content-Security-Policy" content="([^"]+)"/)[1];
  assert.match(csp, /default-src 'none'/);
  assert.doesNotMatch(csp, /unsafe-eval|https?:|\*/);
  assert.doesNotMatch(html, /(?:src|href)="https?:/);
  for (const file of ["marked.umd.js", "purify.min.js", "mermaid.min.js"]) {
    assert.ok(html.includes(`vendor/${file}`), file);
    assert.ok(fs.statSync(path.join(MANUAL_DIR, "vendor", file)).size > 10000, `${file} is bundled`);
  }
  assert.ok(fs.existsSync(path.join(MANUAL_DIR, "vendor", "LICENSES.txt")));
  const viewer = read("desktop", "windows", "manual", "viewer.js");
  assert.match(viewer, /DOMPurify\.sanitize/);
  assert.match(viewer, /securityLevel: "strict"/);
  assert.match(viewer, /saharben\/adadp-kanban-roadmap[\s\S]*Copyright \(c\) 2026 ADADP AI LTD/);
  assert.doesNotMatch(viewer, /https?:\/\/(?!github\.com)/);
});

for (const { id: language, tag, dir: localeDir } of locales.enabled) test(`the ${language} manual renders: sanitized, with every Mermaid block drawn as SVG, offline, in an Electron window`, (t) => {
  let electron;
  try { electron = process.env.FREEHAND_TEST_ELECTRON || require(require.resolve("electron", { paths: [path.join(__dirname, "..", "desktop")] })); }
  catch { return t.skip("Electron is not installed"); }
  if (typeof electron !== "string") return t.skip("Electron is not installed");
  // Launch a real Electron application directory with a disposable userData path;
  // the Windows cached Electron binary cannot reliably start a standalone JS file.
  const root = path.resolve(os.tmpdir());
  const dir = fs.mkdtempSync(path.join(root, "freehand-dg-manual-"));
  const helper = path.join(__dirname, "helpers", "manual_selftest_main.js");
  const profileDir = path.join(dir, "profile");
  fs.mkdirSync(profileDir);
  fs.writeFileSync(path.join(dir, "package.json"), JSON.stringify({ name: "freehand-dg-manual-selftest", version: "0.0.0", main: "index.js", private: true }));
  fs.writeFileSync(path.join(dir, "index.js"), `require('electron').app.setPath('userData', ${JSON.stringify(profileDir)}); require(${JSON.stringify(helper)});`);
  const args = [dir, "--disable-background-networking", "--disable-component-update", "--disable-sync", "--no-first-run"];
  if (process.platform === "linux") args.unshift("--no-sandbox");
  let run;
  try { run = spawnSync(electron, args, { encoding: "utf8", timeout: 120000, windowsHide: true, env: { ...process.env, ELECTRON_ENABLE_LOGGING: "", MANUAL_LANG: language } }); }
  finally { if (path.dirname(path.resolve(dir)) === root) fs.rmSync(dir, { recursive: true, force: true, maxRetries: 5, retryDelay: 100 }); }
  const line = (run.stdout || "").split("\n").find((l) => l.startsWith("RESULT "));
  assert.ok(line, `the viewer did not report (exit ${run.status}; ${run.error || "no launch error"}): ${run.stderr || run.stdout}`.slice(0, 600));
  const { info, opened, remote } = JSON.parse(line.slice(7));
  const file = language === "en" ? MANUAL_FILE : path.join(MANUAL_DIR, "FREEHAND-MANUAL." + language + ".md");
  const fallback = !fs.existsSync(file);
  const actual = fallback ? manualText : fs.readFileSync(file, "utf8");
  const diagrams = (actual.match(/^```mermaid$/gm) || []).length;
  assert.equal(info.svgs, diagrams);
  assert.equal(info.errors, 0);
  assert.ok(info.headings >= 4 && info.tables >= 5 && info.toc >= 10);
  assert.equal(info.scripts, 0);
  assert.equal(info.anchored, true);
  assert.deepEqual(info.missingAnchors, [], "every rendered inline heading link resolves");
  assert.equal(info.theme, "dark");
  assert.match(info.background, /^rgb\(15, 15, 17\)$/);
  assert.equal(info.lang, fallback ? "en" : tag);
  assert.equal(info.fallback, fallback ? tag : null);
  assert.equal(info.dir, fallback ? "ltr" : localeDir);
  assert.equal(info.codeLtr, true);
  assert.equal(info.title, actual.match(/^# (.+)$/m)[1].trim());
  assert.match(info.clicked, /^https:\/\/github\.com\/(?:adadp\/freehand-dg|microsoft\/FreeHand)(?:[/#]|$)/i);
  assert.deepEqual(opened, [info.clicked]);   // the web link went to the browser
  assert.deepEqual(remote, []);                                                  // and nothing was fetched
});
