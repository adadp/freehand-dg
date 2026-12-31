"use strict";
const assert = require("node:assert/strict"), fs = require("node:fs"), vm = require("node:vm"), path = require("node:path");
const {test} = require("node:test");
const web = path.join(__dirname,"..","src","freehand","web");
const read = f => fs.readFileSync(path.join(web,f),"utf8");
// Load pinned base packs from the exact packaged sources, and execute the actual translation functions.
function fixture() {
 const root = {lang:"en",dir:"ltr"}, title = {dataset:{}};
 const ctx={document:{documentElement:root,body:{},querySelectorAll:()=>[],createTreeWalker:()=>({nextNode:()=>false})},
  MutationObserver:class{observe(){} takeRecords(){return []}},NodeFilter:{SHOW_TEXT:4},requestAnimationFrame:f=>f(),
  view:{state:{}},$:()=>title,Event:class{},dispatchEvent(){},loadLocale:async tag=>({default:vm.runInNewContext(read("locale-"+tag+".js").replace(/^export default /,"(" ).replace(/;\s*$/, ")"))})};
 ctx.window=ctx;vm.createContext(ctx);
 for(const f of ["locale-registry.js","i18n-pilot.js","i18n-he.js","i18n-v022-locales.js","i18n-dg-legacy.js"])vm.runInContext(read(f),ctx);
 vm.runInContext(read("i18n.js").replace('import("./locale-" + packIds.get(code) + ".js")','loadLocale(packIds.get(code))'),ctx);
 return ctx;
}
const fields=s=>[...s.matchAll(/\$\d+|\{\w+\}/g)].map(m=>m[0]).sort();
test("all 19 translated locales cover the complete combined base and DG inventory",async()=>{
 const ctx=fixture();
 const base=vm.runInNewContext(read("locale-fr.js").replace(/^export default /,"(").replace(/;\s*$/, ")"));
 const keys=[...new Set([...Object.keys(base),...JSON.parse(read("dg-catalog-contract.json"))])];
 assert.equal(keys.length,2171);
 const missing=[],bad=[];
 for(const {id,tag} of ctx.freehandLocales.enabled){
   if(id==="en")continue;
   await ctx.freehandLanguage(id);
   assert.equal(ctx.document.documentElement.lang,tag);
   for(const k of keys){
      const value=ctx.freehandI18n.translate(k,id);
      if(typeof value!=="string"||!value.trim()||value.includes("\ufffd")){missing.push([id,k]);continue;}
      if(JSON.stringify(fields(k))!==JSON.stringify(fields(value)))bad.push([id,k,value]);
   }
 }
 console.log("Catalog admission",keys.length,"source keys",missing.length,"missing",bad.length,"placeholder differences");
 assert.deepEqual(missing,[]); assert.deepEqual(bad,[]);
});
test("Arabic and Hindi preserve full pattern inventories and mixed-direction technical values",async()=>{
 const ctx=fixture(), catalog=ctx.freehandLocaleCatalogs;
 const ref=catalog.id;
 for (const id of ["ar","hi"]) {
   const data=catalog[id]; assert.ok(data,id);
   assert.deepEqual(Object.keys(data.patterns).sort(),Object.keys(ref.patterns).sort(),id);
   assert.equal(data.extra.length,102,id);
   for (const key of Object.keys(ref.patterns)) assert.deepEqual(fields(data.patterns[key]),fields(ref.patterns[key]),id+":"+key);
   assert.deepEqual(data.extra.map(x=>x[0]),ref.extra.map(x=>x[0]),id);
   for(let i=0;i<data.extra.length;i++)assert.deepEqual(fields(data.extra[i][1]),fields(ref.extra[i][1]),id+":"+i);
   await ctx.freehandLanguage(id);
   const t=ctx.freehandI18n.translate;
   for (const [sample,marker] of [["Unexpected interface error: E-0042","E-0042"],["The model looked at C:\\work\\0042.txt","C:\\work\\0042.txt"],["3 of 12","3"]]) {
     const value=t(sample,id);
     assert.ok(value && value!==sample && value.includes(marker), id+":"+sample);
     if(id==="ar")assert.ok(value.includes("\u2068"+marker+"\u2069"),value);
   }
   assert.equal(ctx.document.documentElement.dir,id==="ar"?"rtl":"ltr");
 }
});
