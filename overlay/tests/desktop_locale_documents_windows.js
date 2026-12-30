"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { createRequire } = require("node:module");
const { test } = require("node:test");
const desk = path.join(__dirname, "..", "desktop", "windows");

// Test-only enablement: exercise the actual selection code without making unfinished locales selectable.
const registrySrc = fs.readFileSync(path.join(desk, "locales.js"), "utf8");
const registryContext = { module: { exports: {} } };
vm.runInNewContext(registrySrc, registryContext);
const registry = registryContext.module.exports;
function load(filename) {
  const file = path.join(desk, filename), realRequire = createRequire(file);
  const module = { exports: {} };
  vm.runInNewContext(fs.readFileSync(file,"utf8"), {
    __dirname: desk, module, require: name => name === "./locales" ? registry : realRequire(name)
  });
  return module.exports;
}
test("manual loader reads exact thirteen allowlisted paths and declares the actual language", () => {
  const { manualPayload, manualFileName } = load("manual.js");
  for (const locale of registry.entries) {
    const calls = [];
    const content = "# " + locale.id;
    const found = manualPayload(file => { calls.push(path.basename(file)); return content; }, "omarchy", false, locale.tag);
    assert.deepEqual(calls, [manualFileName(locale.id)]);
    assert.equal(found.markdown, content);
    assert.equal(found.lang, locale.tag);
    assert.equal(found.rtl, locale.dir === "rtl");
    assert.equal(found.requestedLang, locale.tag);
    assert.equal(found.fallback, "");
    for (const field of ["contents","diagram","missing","failed","title"]) assert.ok(found.words[field]);
    if (locale.id !== "en") {
      assert.notEqual(found.words.contents, "Contents");
      const missed = manualPayload(file => {
        if (path.basename(file) === "FREEHAND-MANUAL.md") return "# English";
        throw new Error("gone");
      }, "omarchy", false, locale.id);
      assert.equal(missed.lang,"en");
      assert.equal(missed.rtl,false);
      assert.equal(missed.requestedLang,locale.tag);
      assert.equal(missed.requestedDir,locale.dir);
      assert.equal(missed.markdown,"# English");
      assert.ok(missed.fallback);
    }
  }
  const invalid = manualPayload(file => { assert.equal(path.basename(file), "FREEHAND-MANUAL.md"); return "# English"; }, "dark", false, "../secret");
  assert.equal(invalid.lang, "en");
});
test("What's New selects current, older and upstream note text in each locale", () => {
  const { viewFor } = load("whatsnew.js");
  const item = (prefix) => ({kind:"added", ...Object.fromEntries(registry.entries.map(x => [x.id, prefix+"-"+x.id])) });
  const data = {
    releases:[
      {version:"0.2.0-win.2", base:"0.2.0", date:"2026-12-28",items:[item("current")]},
      {version:"0.2.0-win.1", base:"0.2.0", date:"2026-12-27",baseIsNew:true,items:[item("older")]}
    ],
    upstream:{"0.2.0":{date:"2026-12-26",items:[item("upstream")]}}
  };
  for (const locale of registry.entries) {
    const results = viewFor(data,{language:locale.tag,current:"0.2.0-win.2",mode:"all"}).releases;
    assert.equal(results[0].port[0].text,"current-"+locale.id);
    assert.equal(results[1].port[0].text,"older-"+locale.id);
    assert.equal(results[1].upstream.items[0].text,"upstream-"+locale.id);
    assert.equal(results[0].port[0].lang,undefined);
  }
  delete data.releases[1].items[0].ja;
  const fallback = viewFor(data,{language:"ja",current:"0.2.0-win.2",mode:"all"}).releases[1].port[0];
  assert.equal(fallback.text,"older-en");
  assert.equal(fallback.lang,"en");
});
