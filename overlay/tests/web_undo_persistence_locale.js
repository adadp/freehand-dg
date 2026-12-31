"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {test} = require("node:test");
const web = path.join(__dirname,"..","src","freehand","web");
const keys = [
  "Undo recovery history cannot be read. File restoration is unavailable.",
  "Undo recovery history is invalid. File restoration is unavailable.",
  "A prior file restore could not be finalized. The workspace or conversation may already have changed. Inspect the files and history before further Undo.",
  "Undo recovery history could not be saved. No files were restored.",
  "File restoration did not finish reliably. Files may already have changed; inspect the workspace before further Undo.",
  "File restoration did not reach verified preparation.",
  "Files were restored, but Undo history could not be finalized. Inspect the workspace before further Undo; do not repeat the restore.",
  "File restoration completion cannot be verified.",
  "Files and conversation were restored, but Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "Files were restored, but conversation or Undo history could not be finalized. Inspect the workspace and history before further Undo."
];
test("all nineteen localized Undo persistence messages and exact wrappers resolve through the actual renderer",()=>{
  const root={lang:"en",dir:"ltr"};
  const ctx={document:{documentElement:root,body:{},querySelectorAll:()=>[],createTreeWalker:()=>({nextNode:()=>false})},
    MutationObserver:class{observe(){} takeRecords(){return []}},NodeFilter:{SHOW_TEXT:4},requestAnimationFrame:f=>f()};
  ctx.window=ctx;vm.createContext(ctx);
  for(const file of ["locale-registry.js","i18n-he.js","i18n-pilot.js","i18n-v022-locales.js","i18n-dg-legacy.js","i18n.js"])vm.runInContext(fs.readFileSync(path.join(web,file),"utf8"),ctx);
  const t=ctx.freehandI18n.translate;
  let count=0;
  for(const id of ["he","zh","fr","de","it","ja","ru","es","ko","pt","pl","nl","zh-TW","id","tr","uk","vi", "ar", "hi"]){
    for(const key of keys){
      const catalog=id==="he"?ctx.freehandHebrew.table:ctx.freehandLocaleCatalogs[id].table;
      for(const prefix of ["","The files could not be restored: ","File restoration unavailable: "]){
        const full=prefix+key, actual=t(full,id);
        assert.ok(typeof actual==="string"&&actual!==full&&actual.trim()&&!actual.includes("\ufffd"),id+":"+full);
        assert.equal(actual,catalog[full],id+":"+full);
        count++;
      }
      assert.equal(t(key,"en"),null);
    }
  }
  assert.equal(count,570);
  console.log("570 renderer catalog entries resolved; English remains the source fallback");
});
