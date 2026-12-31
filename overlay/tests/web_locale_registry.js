"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { test } = require("node:test");
const WEB = path.join(__dirname, "..", "src", "freehand", "web");
const DESK = path.join(__dirname, "..", "desktop", "windows");
const read = (file) => fs.readFileSync(path.join(WEB, file), "utf8");
const registry = require(path.join(DESK, "locales.js"));

test("renderer and desktop agree on the twenty-locale inventory and enabled choices", () => {
  assert.equal(read("locale-registry.js"), fs.readFileSync(path.join(DESK, "locales.js"), "utf8"));
  assert.deepEqual(registry.entries.map(x => x.id), ["en", "zh", "he", "fr", "de", "it", "ja", "ru", "es", "ko", "pt", "pl", "nl", "zh-TW", "id", "tr", "uk", "vi", "ar", "hi"]);
  assert.deepEqual(registry.entries.filter(x => x.dir === "rtl").map(x => x.id), ["he", "ar"]);
  assert.deepEqual(registry.choices().map(x => x[0]), ["en", "zh", "he", "fr", "de", "it", "ja", "ru", "es", "ko", "pt", "pl", "nl", "zh-TW", "id", "tr", "uk", "vi", "ar", "hi"]);
  for (const key of ["zh", "zh-CN", "zh-Hans", "ZH-cn"]) assert.equal(registry.resolve(key).id, "zh");
  for (const key of ["xx", "__proto__", "", {}, null]) assert.equal(registry.resolve(key).id, "en");
  assert.equal(registry.find("bogus"), null);
  assert.equal(registry.resolve("de").id, "de");
});

function fixture(saved = "en", pilot = false) {
  const nodes = [], attrs = [];
  const root = { lang: "en", dir: "ltr" };
  // Actual region nodes returned by querySelectorAll are connected to the document.
  const region = { isConnected: true, querySelectorAll: () => attrs };
  const ctx = {
    view: { state: {} }, $: () => ({dataset:{},isContentEditable:false}), Event: class {}, dispatchEvent() {},
    loadLocale: async () => ({default:{}}),
    document: { body: {}, documentElement: root, querySelectorAll: selector => selector.startsWith(".file-open") ? [] : [region],
      createTreeWalker: () => { let i = -1; return { get currentNode() { return nodes[i]; }, nextNode: () => ++i < nodes.length }; } },
    MutationObserver: class { observe() {} takeRecords() { return []; } }, requestAnimationFrame: f => f(), NodeFilter: { SHOW_TEXT: 4 },
    localStorage: { getItem: () => JSON.stringify({ language: saved }) },
  };
  ctx.window = ctx;
  vm.createContext(ctx);
  // Use the actual production registry while the synthetic catalogs exercise fallback behavior.
  vm.runInContext(read("locale-registry.js"), ctx);
  vm.runInContext(read("direction.js"), ctx);
  vm.runInContext(read("i18n-he.js"), ctx);
  if (pilot) ctx.freehandLocaleCatalogs = {
    de: { table: { Settings: "Einstellungen", Search: "Suchen" }, patterns: {}, extra: [["^Synthetic (.+)$", "DE $1"]] },
    ja: { table: { Settings: "\u8a2d\u5b9a" }, patterns: {}, extra: [] },
  };
  vm.runInContext(read("i18n-dg-legacy.js"), ctx);
  // Empty base-pack stub deliberately exercises production legacy fallback. Real browser tests load actual packs.
  vm.runInContext(read("i18n.js").replace('import("./locale-" + packIds.get(code) + ".js")','loadLocale(code)'), ctx);
  const node = (value, excluded = false) => {
    const obj = { nodeValue: value, parentElement: { closest: selector => excluded && !selector.includes(".web-copy") && selector !== ".code-tools" ? {} : null } };
    nodes.push(obj); return obj;
  };
  const attr = (value, excluded = false) => {
    const a = { placeholder: value };
    const obj = { a, matches:()=>false, closest: selector => excluded && !selector.includes(".web-copy") && selector !== ".code-tools" ? {} : null, getAttribute: k => a[k] ?? null,
      setAttribute: (k, v) => { a[k] = v; }, removeAttribute: k => { delete a[k]; },
      hasAttribute: k => Object.hasOwn(a, k) };
    attrs.push(obj); return obj;
  };
  return { ctx, root, node, attr, nodes };
}

test("first paint honors the existing Hebrew and Chinese preference aliases, with valid English fallback", () => {
  for (const [key, tag, dir] of [["he", "he", "rtl"], ["zh", "zh-CN", "ltr"], ["zh-Hans", "zh-CN", "ltr"], ["en", "en", "ltr"], ["bad", "en", "ltr"]]) {
    const { root, ctx } = fixture(key);
    assert.equal(root.lang, tag); assert.equal(root.dir, dir);
    assert.equal(ctx.freehandI18n.translate("Settings", "en"), null);
    if (tag === "zh-CN") assert.equal(ctx.freehandI18n.translate("Settings", key), ctx.freehandI18n.zh.Settings);
  }
});

test("switches among non-English catalogs recover original text and attributes on missing keys", async () => {
  const { ctx, root, node, attr } = fixture("en", true);
  const settings = node("Settings"), search = node("Search"), dynamic = node("Synthetic 0042");
  const protectedText = node("Settings", true), protectedAttr = attr("Settings", true), tip = attr("Search");
  await ctx.freehandLanguage("de");
  assert.equal(settings.nodeValue, "Einstellungen"); assert.equal(search.nodeValue, "Suchen");
  assert.equal(dynamic.nodeValue, "DE 0042"); assert.equal(tip.a.placeholder, "Suchen");
  await ctx.freehandLanguage("ja");
  assert.equal(root.lang, "ja"); assert.equal(search.nodeValue, "Search"); assert.equal(tip.a.placeholder, "Search");
  assert.equal(dynamic.nodeValue, "Synthetic 0042"); assert.equal(settings.nodeValue, "\u8a2d\u5b9a");
  await ctx.freehandLanguage("he"); assert.equal(root.dir, "rtl");
  await ctx.freehandLanguage("zh-CN"); assert.equal(root.lang, "zh-CN"); assert.equal(root.dir, "ltr");
  await ctx.freehandLanguage("en");
  assert.deepEqual([settings.nodeValue, search.nodeValue, dynamic.nodeValue, tip.a.placeholder], ["Settings", "Search", "Synthetic 0042", "Search"]);
  assert.equal(protectedText.nodeValue, "Settings"); assert.equal(protectedAttr.a.placeholder, "Settings");
});

test("a newly rendered label replaces old source, and removed attributes are not resurrected", async () => {
  const { ctx, node, attr } = fixture("en", true);
  const text = node("Settings"), tip = attr("Settings");
  await ctx.freehandLanguage("de");
  text.nodeValue = "Search"; tip.removeAttribute("placeholder");
  await ctx.freehandLanguage("ja");
  assert.equal(text.nodeValue, "Search"); assert.equal(tip.a.placeholder, undefined);
  await ctx.freehandLanguage("de"); assert.equal(text.nodeValue, "Suchen");
  assert.equal(tip.a.placeholder, undefined);
});

test("the persisted Chinese locale now resolves native text; unknown locale still falls back", () => {
  const lang = require(path.join(DESK, "language.js"));
  assert.equal(lang.set("zh-Hans"), "zh");
  assert.equal(lang.t("File"), "文件");
  assert.equal(lang.nativeLocale().tag, "zh-CN");
  assert.equal(lang.set("he"), "he");
  assert.notEqual(lang.t("File"), "File");
  assert.equal(lang.set("not-a-locale"), "en");
});

test("baseline catalog inventory: values and translation patterns, not claims of full visible coverage", () => {
  const {ctx} = fixture("en");
  const {zh,hebrew,patterns} = ctx.freehandI18n;
  const he = Object.keys(hebrew.table), cn = Object.keys(zh);
  const native = Object.keys(require(path.join(DESK, "language.js")).HE);
  const union = new Set([...he, ...cn]);
  const counts={he:he.length,zh:cn.length,union:union.size,zhAbsentFromHe:cn.filter(k=>!Object.hasOwn(hebrew.table,k)).length,
    heAbsentFromZh:he.filter(k=>!Object.hasOwn(zh,k)).length,nativeHe:native.length,
    upstreamPatterns:patterns.length,hePatterns:Object.keys(hebrew.patterns).length,heExtra:(hebrew.extra||[]).length};
  console.log("# locale inventory " + JSON.stringify(counts));
  assert.ok(counts.he > 1000 && counts.zh > 500 && counts.nativeHe > 100);
  assert.equal(counts.zhAbsentFromHe, 0);
});
