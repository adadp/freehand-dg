// Hebrew in Settings -> Appearance -> Language (the unofficial Windows build): src/freehand/web/i18n-he.js, looked up by i18n.js.
// Checks that the table covers every English string the page translates into Chinese (and the labels the Windows build adds),
// that product and technical names survive, and that switching the language to "he" and back renders.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");

const WEB = path.join(__dirname, "..", "src", "freehand", "web");
const read = (name) => fs.readFileSync(path.join(WEB, name), "utf8");

// labels added by the Windows build (Settings -> GitHub, MCP and Skills installers, tray, manual); they have no Chinese
const WINDOWS_LABELS = ["Add GitHub MCP server", "Add and test", "Add from registry / repo", "Choose a .zip…", "Copy code",
  "Get Git", "Get gh", "Install with winget…", "Install…", "Import…", "Minimize to tray on close", "Not signed in",
  "Review and add…", "Run with", "Search the MCP Registry", "Server name", "Set up Git credentials", "Sign in with GitHub",
  "Sign out…", "Open the manual", "Freehand DG Manual", "Also under Help (F1)", "Remove skill?", "Replace skills?",
  "Install skills", "Install a skill from a .zip", "GitHub CLI (gh)", "Git for Windows", "HTTP header",
  "Closing the window quits Freehand DG", "Closing the window keeps Freehand DG in the tray", "Reading…", "Searching…"];
const NOT_UI = new Set(["en", "zh", "he"]);

// every "English", "中文" pair the web scripts write (tr(en, zh), arrays of labels) plus the Chinese table's own keys
const lit = String.raw`"(?:[^"\\\n]|\\.)*"`;
const joined = String.raw`(?:\s*\+\s*` + lit + `)*`;
const unq = (s) => s.match(new RegExp(lit, "g")).map((p) => JSON.parse(p)).join("");
function corpus(zhKeys) {
  const found = new Set(zhKeys);
  const pair = new RegExp(`(${lit}${joined})\\s*,\\s*(${lit}${joined})`, "g");
  for (const file of fs.readdirSync(WEB).filter((n) => n.endsWith(".js") && !n.startsWith("i18n") && !n.startsWith("locale-"))) {
    const text = read(file);
    let m;
    while ((m = pair.exec(text))) {
      let en, zh;
      try { en = unq(m[1]); zh = unq(m[2]); } catch { continue; }
      if (/[\u4e00-\u9fff]/.test(zh) && !/[\u4e00-\u9fff]/.test(en)) found.add(en.trim());
    }
  }
  for (const label of WINDOWS_LABELS) found.add(label);
  return [...found].filter((s) => /[A-Za-z]/.test(s) && !NOT_UI.has(s));
}

// a page of text nodes and attributes, just enough for i18n.js to walk
function load(withHebrew = true) {
  const nodes = [], attributed = [];
  const textNode = (value) => { const n = { nodeValue: value, parentElement: { closest: () => null } }; nodes.push(n); return n; };
  const element = (attrs) => {
    const el = { attrs: { ...attrs }, matches:()=>false, closest: () => null, getAttribute: (k) => (k in el.attrs ? el.attrs[k] : null),
      setAttribute: (k, v) => { el.attrs[k] = String(v); }, hasAttribute: (k) => k in el.attrs,
      removeAttribute: (k) => { delete el.attrs[k]; } };
    attributed.push(el); return el;
  };
  const root = { isConnected: true, querySelectorAll: () => attributed };
  const documentElement = { lang: "en", dir:"ltr" };
  const document = { body: {}, documentElement, querySelectorAll: selector => selector.startsWith(".file-open") ? [] : [root],
    createTreeWalker: () => { let i = -1; return { get currentNode() { return nodes[i]; }, nextNode: () => ++i < nodes.length }; } };
  const ctx = { document, view:{state:{}}, $:()=>({dataset:{}}), Event:class{}, dispatchEvent(){}, MutationObserver: class { observe() {} takeRecords() { return []; } }, NodeFilter: { SHOW_TEXT: 4 },
    requestAnimationFrame: (f) => f(), console };
  ctx.window = ctx;
  vm.createContext(ctx);
  vm.runInContext(read("locale-registry.js"), ctx);
  vm.runInContext(read("i18n-pilot.js"), ctx);
  if (withHebrew) for(const f of ["i18n-he.js","i18n-v022-locales.js"])vm.runInContext(read(f),ctx);
  vm.runInContext(read("i18n-dg-legacy.js"),ctx);
  vm.runInContext(read("i18n.js"), ctx);
  return { ctx, textNode, element, documentElement };
}

test("the Hebrew table covers every string the page translates", () => {
  const { ctx } = load();
  const zhKeys = [...new Set([...Object.keys(ctx.freehandI18n.zh),...JSON.parse(read("dg-catalog-contract.json"))])];
  const all = corpus(zhKeys);
  const table = ctx.freehandHebrew.table;
  const missing = all.filter((s) => !(table[s] && table[s].trim()));
  const coverage = 100 * (all.length - missing.length) / all.length;
  console.log(`# Hebrew coverage: ${all.length - missing.length}/${all.length} strings = ${coverage.toFixed(1)}%`);
  assert.ok(all.length > 900, `expected the whole corpus, found ${all.length}`);
  assert.deepEqual(missing, []);
  assert.ok(coverage >= 99.9);
});

test("every pattern of the Chinese table has a Hebrew one with the same captures", () => {
  const { ctx } = load();
  const { patterns } = ctx.freehandI18n;
  assert.ok(patterns.length >= 60);
  for (const [re, zh] of patterns) {
    const he = ctx.freehandHebrew.patterns[re.source];
    assert.ok(he, `no Hebrew for ${re.source}`);
    const refs = (t) => [...new Set(t.match(/\$\d/g) || [])].sort().join();
    assert.equal(refs(he), refs(zh), re.source);
  }
});

test("product and technical names stay in English", () => {
  const { ctx } = load();
  const names = ["Freehand DG", "MCP", "GitHub", "Git", "gh", "SKILL.md", "AGENTS.md", "auth.json", "config.json", "freehand mcp",
    "freehand web", "Skills", "Skill", "OpenAI", "Anthropic", "Claude", "ChatGPT", "Copilot", "Codex"];
  const errors = [];
  for (const [en, he] of Object.entries(ctx.freehandHebrew.table)) {
    for (const name of names) {
      if (new RegExp(`(?<![\\w.])${name.replace(/[.]/g, "\\.")}(?![\\w])`).test(en) && !he.includes(name)) errors.push(`${name}: ${en}`);
    }
    assert.equal((en.match(/`/g) || []).length, (he.match(/`/g) || []).length, en);
  }
  assert.deepEqual(errors, []);
});

test("Settings -> Appearance -> Language offers Hebrew and the page sets lang=he", () => {
  const workbench = read("workbench.js");
  const { ctx } = load();
  assert.ok(ctx.freehandLocales.choices().some(([id, name]) => id === "he" && name === "\u05e2\u05d1\u05e8\u05d9\u05ea \u00b7 Hebrew"));
  assert.match(workbench, /freehandLocales\.choices\(\)/);
  assert.match(workbench, /window\.freehandLanguage\(selectedLanguage\)/);
  assert.match(read("index.html"), /<script src="\/i18n-he\.js"><\/script>\s*<script src="\/i18n-v022-locales\.js"><\/script>\s*<script src="\/i18n-dg-legacy\.js"><\/script>\s*<script src="\/i18n\.js">/);
  assert.match(read("index.html"), /<script src="\/i18n-pilot\.js"><\/script>\s*<script src="\/app\.js">/);
});

test("switching to Hebrew renders the table and patterns, and back restores English", async () => {
  const { ctx, textNode, element, documentElement } = load();
  const nodes = ["Settings", "Skills", "Add GitHub MCP server", "Retrying in 5s", "Not in the table at all"].map(textNode);
  const input = element({ placeholder: "Ask anything, or describe a task" });
  await ctx.freehandLanguage("he");
  assert.equal(documentElement.lang, "he");
  assert.deepEqual(nodes.map((n) => n.nodeValue), ["הגדרות", "Skills", "הוספת שרת GitHub MCP", "ניסיון חוזר בעוד \u20685\u2069 שנ׳",
    "Not in the table at all"]);
  assert.equal(input.attrs.placeholder, "שאלו כל דבר, או תארו משימה");
  await ctx.freehandLanguage("zh");                       // straight from Hebrew to Chinese: no Hebrew left behind
  assert.equal(nodes[0].nodeValue, "设置");
  await ctx.freehandLanguage("he");
  assert.equal(nodes[0].nodeValue, "הגדרות");
  await ctx.freehandLanguage("en");
  assert.equal(documentElement.lang, "en");
  assert.deepEqual(nodes.map((n) => n.nodeValue), ["Settings", "Skills", "Add GitHub MCP server", "Retrying in 5s",
    "Not in the table at all"]);
  assert.equal(input.attrs.placeholder, "Ask anything, or describe a task");
});
