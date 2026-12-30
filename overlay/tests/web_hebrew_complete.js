// Hebrew completeness (the unofficial Windows build, 0.1.5-win.2): every English string the web UI or the desktop shell
// shows must have a Hebrew entry. web_hebrew.js checks the strings the page translates into Chinese; this one sweeps the
// rest: literal text handed to the page's builders (el, button, toast, card, dialogs), titles, placeholders, aria-labels,
// prose literals anywhere in the scripts, index.html, the messages built from templates (by sample), and the shell's
// menus, tray, dialogs and updater messages (desktop/windows/language.js). A new English string fails here until it
// has Hebrew; a name that stays in English is listed in i18n-he.js as itself.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");

const ROOT = path.join(__dirname, "..");
const WEB = path.join(ROOT, "src", "freehand", "web");
const DESK = path.join(ROOT, "desktop");
const read = (dir, name) => fs.readFileSync(path.join(dir, name), "utf8");

function tables() {
  const ctx = { document: { body: {}, documentElement: {}, querySelectorAll: () => [] }, MutationObserver: class { observe() {} },
    NodeFilter: {}, requestAnimationFrame: () => {}, console };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(read(WEB, "locale-registry.js"), ctx);
  for(const f of ["i18n-he.js","i18n-pilot.js","i18n-v022-locales.js","i18n-dg-legacy.js"])vm.runInContext(read(WEB,f),ctx);
  vm.runInContext(read(WEB, "i18n.js"), ctx);
  return ctx.freehandI18n;
}

const lit = String.raw`"(?:[^"\\\n]|\\.)*"`;
const joined = String.raw`(?:\s*\+\s*` + lit + `)*`;
const S = `(${lit}${joined})`;
const unq = (s) => s.match(new RegExp(lit, "g")).map((p) => JSON.parse(p)).join("");
// not words a person reads: media queries, SVG paths, CSS classes, key names compared in code, fragments of longer text
const NOT_UI = new Set(["(prefers-reduced-motion: reduce)", "(prefers-color-scheme: dark)", "(max-width: 600px)",
  "New conversation Start without a project", "Binary files", "“npm uninstall -g @openai/codex”.", "MCP servers first.",
  "(guessed from the repository, not from the MCP Registry)", "(this folder is gone)", "Meta", "Alt", "Mod", "Home",
  "ArrowDown", "ArrowUp", "Escape", "Enter", "Backspace", "Delete", "Insert", "PageUp", "PageDown", "Ctrl+Q"]);

function webStrings() {
  const contexts = [
    new RegExp(String.raw`\btr\(\s*` + S, "g"),
    new RegExp(String.raw`\bel\(\s*"[\w-]+"\s*,\s*(?:"[^"]*"|[\w.]+)\s*,\s*` + S, "g"),
    new RegExp(String.raw`\b(?:button|toast|card|confirmDialog|danger|notice|askText|choose|link)\(\s*` + S, "g"),
    new RegExp(String.raw`\b(?:card|confirmDialog|danger|askText|choose)\(\s*(?:${lit}|tr\([^)]*\))\s*,\s*` + S, "g"),
    new RegExp(String.raw`\.(?:textContent|title|placeholder)\s*=\s*` + S, "g"),
    new RegExp(String.raw`setAttribute\(\s*"(?:aria-label|title|placeholder)"\s*,\s*` + S, "g"),
    new RegExp(String.raw`\b(?:label|detail|placeholder|title)\s*:\s*` + S, "g"),
  ];
  const ui = (s) => /^[A-Z“"(]/.test(s) && /[a-z]{2}/.test(s) && !/[{}<>=;]|^[A-Z_][A-Z0-9_]+$|^M[\d.]/.test(s);
  const prose = (s) => ui(s) && /\s/.test(s) && !/=>|\bfunction\b|\\n/.test(s);
  const found = new Map();
  for (const file of fs.readdirSync(WEB).filter((n) => n.endsWith(".js") && !n.startsWith("i18n") && !n.startsWith("locale-") && n!=="file-icons.js")) {
    const text = read(WEB, file);
    const at = (i) => `${file}:${text.slice(0, i).split("\n").length}`;
    for (const re of contexts) {
      let m;
      while ((m = re.exec(text))) { try { const s = unq(m[1]).trim(); if (ui(s) && !found.has(s)) found.set(s, at(m.index)); } catch { /* not a string */ } }
    }
    const any = new RegExp(lit + joined, "g");
    let m;
    while ((m = any.exec(text))) {
      const line = text.slice(text.lastIndexOf("\n", m.index) + 1, m.index);
      if (/console\.\w+\(|\/\/|\bmatches\(/.test(line)) continue;
      // The shared registry's English suffix is deliberately invariant in the language picker.
      if (file === "locale-registry.js" && /\benglishName:\s*$/.test(line)) continue;
      let s; try { s = unq(m[0]).trim(); } catch { continue; }
      if (/[\u4e00-\u9fff]/.test(s) || !prose(s) || found.has(s)) continue;
      found.set(s, at(m.index));
    }
  }
  const html = read(WEB, "index.html");
  for (const m of html.matchAll(/>([^<>]*[A-Za-z][^<>]*)</g)) { const s = m[1].replace(/\s+/g, " ").trim(); if (ui(s)) found.set(s, "index.html"); }
  for (const m of html.matchAll(/(?:aria-label|title|placeholder|alt)="([^"]+)"/g)) if (ui(m[1])) found.set(m[1], "index.html");
  for (const s of NOT_UI) found.delete(s);
  return found;
}

test("every English literal the web UI shows has Hebrew", () => {
  const { translate } = tables();
  const all = webStrings();
  const missing = [...all].filter(([s]) => !translate(s, "he")).map(([s, at]) => `${at} ${JSON.stringify(s)}`);
  console.log(`# web UI literals: ${all.size}, without Hebrew: ${missing.length}`);
  assert.ok(all.size > 700, `expected the whole sweep, found ${all.size}`);
  assert.deepEqual(missing, []);
});

// what the page builds from templates, as it shows it: each must come out in Hebrew
const SAMPLES = ["The server answered 502.", "Unexpected error: boom", "Running npm test in your shell · Esc stops it",
  "you ran this · exit 1", "Enter sends · Ctrl+Enter queues · Shift+Enter new line", "Menu of Fix the build",
  "Archived sessions (3)…", "2 conversations finished since you last looked", "Archived in freehand",
  "“Fix it”\nIt is moved to the trash folder in Freehand DG's home, not erased. The files it changed stay as they are.",
  "notes.txt · 1,204 characters, sent with the message", "Remove the image a.png", "Too large · limit 20 MB",
  "Back as they were since your last message. The other files keep their changes; the model is told with your next message.",
  "No file has changed since “Fix it”. What the model edits shows up here, to review before you keep it.",
  "Put every file back as it was since your last message", "3 files put back", "12k of 200k tokens in context",
  "What the files changed since “Fix it”", "Open in VS Code", "Commit all 4 changed files on main",
  "Push 2 commits to origin/main", "Pull 1 commits from origin/main", "All changes are committed on main and pushed to origin/main.",
  "The commits of feat are merged into the branch checked out in ~/x. A merge that conflicts is undone.", "Merged into main",
  "A worktree of ~/x", "Switch to dev", "New worktree from main…", "12 models found.", "5 min ago", "3 marked as reviewed",
  "4.2 GB free on this disk", "Service default (gpt-5)", "Saved list: 12 models — pickers use it without asking the service",
  "Enter code ABCD-1234 on GitHub.", "env must be a JSON object.", "Install Git for Windows?", "Signed in as sam",
  "gh forgets the sign-in of sam on this computer.", "Cannot be installed: no SKILL.md", "pdf will be replaced.",
  "1.2 MB of interface data · 2 terminals", "CAB Parchment", "Omarchy (Tokyo Night)"];

test("messages built from templates come out in Hebrew", () => {
  const { translate } = tables();
  const missing = SAMPLES.filter((s) => !/[\u0590-\u05ff]/.test(translate(s, "he") || ""));
  assert.deepEqual(missing, []);
});

test("every English string of the desktop shell has Hebrew (menus, tray, dialogs, updater, About)", () => {
  const { t } = require(path.join(DESK, "windows", "language.js"));
  const INTERNAL = new Set(["Freehand DG", "Untrusted window", "Untrusted shortcut request", "Invalid UI preference key"]);
  const ctxs = [new RegExp(String.raw`\bt\(\s*` + S, "g"), new RegExp(String.raw`\brole\(\s*"\w+"\s*,\s*` + S, "g"),
    new RegExp(String.raw`\b(?:message|detail|title|label|body|checkboxLabel)\s*:\s*` + S, "g"),
    new RegExp(String.raw`new Error\(\s*` + S, "g")];
  const files = ["main.js", ...fs.readdirSync(path.join(DESK, "windows")).filter((f) => f.endsWith(".js") && f !== "language.js" && !f.startsWith("locale-"))
    .map((f) => `windows/${f}`), ...fs.readdirSync(DESK).filter((f) => /^(updates|recovery|notice|development)[\w-]*\.js$/.test(f))];
  let total = 0;
  const missing = [];
  for (const file of files) {
    const text = read(DESK, file);
    for (const re of ctxs) {
      let m;
      while ((m = re.exec(text))) {
        let s; try { s = unq(m[1]); } catch { continue; }
        if (!/[a-z]{2}/.test(s) || !/^[A-Z(]/.test(s) || INTERNAL.has(s)) continue;
        total += 1;
        if (t(s, "he") === s) missing.push(`${file} ${JSON.stringify(s)}`);
      }
    }
  }
  console.log(`# desktop shell strings: ${total}, without Hebrew: ${missing.length}`);
  assert.ok(total > 80);
  assert.deepEqual([...new Set(missing)], []);
});

test("the About window and the manual viewer have their Hebrew words", () => {
  const { t } = require(path.join(DESK, "windows", "language.js"));
  for (const s of ["About Freehand DG", "Version", "Upstream version", "Runtime", "Repository and updates", "Close",
    "Open repository", "License and notices", "Third-party notices"]) assert.notEqual(t(s, "he"), s, s);
  const { aboutContent } = require(path.join(DESK, "windows", "about.js"));
  const he = aboutContent({ freehandUpstream: { tag: "v0.1.5", commit: "0123456789abcdef" } }, "0.1.5-win.2",
    { electron: "39", chrome: "142", node: "22" }, "he");
  assert.equal(he.dir, "rtl");
  assert.match(he.copyright[0], /ADADP AI LTD/);
  assert.match(he.note, /[\u0590-\u05ff]/);
  assert.match(he.built, /[\u0590-\u05ff]/);
});
