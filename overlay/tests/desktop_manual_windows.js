// Help -> Freehand DG Manual (F1) and Settings -> Freehand DG Manual in the unofficial Windows build:
// desktop/windows/manual.js and the offline viewer in desktop/windows/manual/.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { spawnSync } = require("node:child_process");
const { test } = require("node:test");
const { externalUrl, manualPayload, MANUAL_FILE, MANUAL_DIR } = require("../desktop/windows/manual.js");
const lib = require("../desktop/windows/manual/viewer-lib.js");

const read = (...p) => fs.readFileSync(path.join(__dirname, "..", ...p), "utf8");
const manualText = fs.readFileSync(MANUAL_FILE, "utf8");

test("only web and mail links leave the viewer", () => {
  assert.equal(externalUrl("https://github.com/adadp/freehand-windows"), "https://github.com/adadp/freehand-windows");
  assert.equal(externalUrl("mailto:someone@example.com"), "mailto:someone@example.com");
  for (const bad of ["file:///C:/Windows/System32/cmd.exe", "javascript:alert(1)", "ms-msdt:/id", "#x", "", undefined, "not a url"]) {
    assert.equal(externalUrl(bad), null, String(bad));
  }
});

test("the theme is the app's own, or the system's when it follows the system", () => {
  const fake = () => "# x";
  assert.deepEqual(manualPayload(fake, "light", true), { markdown: "# x", theme: "light", palette: "", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(manualPayload(fake, "dark", false), { markdown: "# x", theme: "dark", palette: "", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(manualPayload(fake, "", true), { markdown: "# x", theme: "dark", palette: "", followSystem: true, lang: "en", rtl: false });
  // the Windows build's two more themes: a palette on a light or dark base
  assert.deepEqual(manualPayload(fake, "cab-parchment", true), { markdown: "# x", theme: "light", palette: "cab-parchment", followSystem: false, lang: "en", rtl: false });
  assert.deepEqual(manualPayload(fake, "omarchy", false), { markdown: "# x", theme: "dark", palette: "omarchy", followSystem: false, lang: "en", rtl: false });
  assert.equal(manualPayload(() => { throw new Error("gone"); }, "", false).markdown, null);
});

test("heading ids match GitHub's, so every # link of the manual lands somewhere", () => {
  assert.equal(lib.slug("2. The unofficial Windows build (adadp/freehand-windows)"),
    "2-the-unofficial-windows-build-adadpfreehand-windows");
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

test("the manual renders: sanitized, with every Mermaid block drawn as SVG, offline, in an Electron window", (t) => {
  let electron;
  try { electron = process.env.FREEHAND_TEST_ELECTRON || require(require.resolve("electron", { paths: [path.join(__dirname, "..", "desktop")] })); }
  catch { return t.skip("Electron is not installed"); }
  if (typeof electron !== "string") return t.skip("Electron is not installed");
  const args = [path.join(__dirname, "helpers", "manual_selftest_main.js")];
  if (process.platform === "linux") args.unshift("--no-sandbox");
  const run = spawnSync(electron, args, { encoding: "utf8", timeout: 120000, env: { ...process.env, ELECTRON_ENABLE_LOGGING: "" } });
  const line = (run.stdout || "").split("\n").find((l) => l.startsWith("RESULT "));
  assert.ok(line, `the viewer did not report: ${run.stderr || run.stdout}`.slice(0, 600));
  const { info, opened, remote } = JSON.parse(line.slice(7));
  const diagrams = (manualText.match(/^```mermaid$/gm) || []).length;
  assert.equal(info.svgs, diagrams);
  assert.equal(info.errors, 0);
  assert.ok(info.headings >= 4 && info.tables >= 5 && info.toc >= 10);
  assert.equal(info.scripts, 0);
  assert.equal(info.anchored, true);
  assert.equal(info.theme, "dark");
  assert.match(info.background, /^rgb\(15, 15, 17\)$/);
  assert.equal(info.title, "Freehand DG: overview and manual");
  assert.deepEqual(opened, ["https://github.com/adadp/freehand-windows"]);   // the web link went to the browser
  assert.deepEqual(remote, []);                                                  // and nothing was fetched
});
