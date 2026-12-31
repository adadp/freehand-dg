"use strict";
const assert=require("node:assert/strict");
const fs=require("node:fs");
const vm=require("node:vm");
const path=require("node:path");
const {createRequire}=require("node:module");
const {test}=require("node:test");
const desk=path.join(__dirname,"..","desktop","windows");
const original=require(path.join(desk,"locale-pilot.js"));
const migration=require(path.join(desk,"locale-v022.js"));
const data={...Object.fromEntries(Object.entries(original).map(([id,cat])=>[id,{...cat,table:{...cat.table,...migration.extra[id]}}])),...migration.new};
const realRegistry=require(path.join(desk,"locales.js"));
const context={module:{exports:{}}};
vm.runInNewContext(fs.readFileSync(path.join(desk,"locales.js"),"utf8"),context);
const registry=context.module.exports;
function load(name, overrides={}){
  const file=path.join(desk,name), realRequire=createRequire(file), module={exports:{}};
  vm.runInNewContext(fs.readFileSync(file,"utf8"),{module,__dirname:desk,require:k=>Object.hasOwn(overrides,k)?overrides[k]:realRequire(k)});
  return module.exports;
}
const language=load("language.js",{"./locales":registry});
const update=load("updatewindow.js",{"./language":language});
const news=load("whatsnew.js",{"./language":language,"./locales":registry});
const about=load("about.js",{"./language":language});
const placeholders=s=>[...s.matchAll(/\{\w+\}|\$\d+/g)].map(m=>m[0]).sort();
const samples=[
  "Freehand DG 0.2.0-win.2 is available",
  "Freehand DG 0.2.0-win.2 is ready",
  "You're up to date on the stable channel.",
  "Built from microsoft/FreeHand v0.2.0 (commit 0042abcd) with the Windows port patch.",
  "Built from microsoft/FreeHand v0.2.0 with the Windows port patch.",
  "Repository and updates: https://github.com/adadp/freehand-dg"
];

test("all active and proposed native catalogs cover all 189 source keys and six dynamic patterns",()=>{
  const keys=[...new Set([...Object.keys(language.HE),...Object.keys(migration.extra.he)])].sort();
  assert.equal(keys.length,189);
  for(const {id,tag,dir} of registry.entries){
    assert.equal(language.set(id),id);
    assert.equal(language.nativeLocale().tag,tag);
    assert.equal(language.nativeLocale().dir,dir);
    if(id==="en"||id==="he")continue;
    const cat=data[id];
    assert.deepEqual(Object.keys(cat.table).sort(),keys,id);
    for(const key of keys){
      const value=cat.table[key];
      assert.ok(typeof value==="string"&&value.trim(),id+":"+key);
      assert.deepEqual(placeholders(value),placeholders(key),id+":"+key);
      assert.equal(language.t(key,id),value);
    }
    assert.equal(cat.patterns.length,6);
    for(let i=0;i<samples.length;i++){
      const [source,value]=cat.patterns[i], re=new RegExp(source), sample=samples[i];
      const match=sample.match(re);
      assert.ok(match,id+":"+source);
      assert.deepEqual(placeholders(value),match.slice(1).map((_,i)=>"$"+(i+1)));
      const expected=value.replace(/\$(\d)/g,(_,n)=>id==="ar" ? "\u2068"+match[Number(n)]+"\u2069" : match[Number(n)]);
      assert.equal(language.t(sample,id),expected);
      for(const capture of match.slice(1)) assert.ok(expected.includes(capture),id+":"+source);
    }
    assert.equal(language.t("unknown 0042",id),"unknown 0042");
    assert.equal(language.t("Delivery Guard",id),"Delivery Guard");
    assert.equal(language.t("Git",id),"Git");
  }
  assert.equal(language.set("../invalid"),"en");
  assert.equal(language.t("File"),"File");
  assert.deepEqual(Array.from(realRegistry.enabled,x=>x.id),["en","zh","he","fr","de","it","ja","ru","es","ko","pt","pl","nl","zh-TW","id","tr","uk","vi", "ar", "hi"],"all twenty production locales enabled");
});

test("native dialogs and updater/What's New/About messages use the selected locale without changing technical data",()=>{
  for(const {id,tag,dir} of registry.entries){
    const w=update.updateWords(id),n=news.whatsNewWords(id);
    assert.equal(w.lang,tag);assert.equal(w.dir,dir);
    assert.equal(n.lang,tag);assert.equal(n.dir,dir);
    if(id==="en"||id==="he")continue;
    const cat=data[id].table;
    for(const [field,source] of Object.entries(update.WORDS))assert.equal(w[field],cat[source],id+":"+source);
    for(const [field,source] of Object.entries(news.WORDS))assert.equal(n[field],cat[source],id+":"+source);
    const dialog=language.dialogOptions({type:"info",message:"Update verification or installation failed. No automatic update was installed.",detail:"Unknown E-0042",buttons:["Retry","Later"],cancelId:1},id);
    assert.equal(dialog.message,cat["Update verification or installation failed. No automatic update was installed."]);
    assert.equal(dialog.detail,"Unknown E-0042");
    assert.equal(dialog.cancelId,1);assert.equal(dialog.buttons[0],cat.Retry);assert.equal(dialog.buttons[1],cat.Later);
    const content=about.aboutContent({freehandDisplayName:"Freehand DG",freehandUpdateRepo:"adadp/freehand-dg",freehandUpstream:{tag:"v0.2.0",commit:"0042abcd"}}, "0.2.0-win.1", {electron:"42",chrome:"42",node:"42"}, id);
    assert.equal(content.lang,tag);assert.equal(content.dir,dir);
    assert.equal(content.title,cat["About Freehand DG"]); assert.equal(content.product,"Freehand DG");
    assert.equal(content.version,"0.2.0-win.1");assert.equal(content.repoUrl,"https://github.com/adadp/freehand-dg");
    assert.ok(content.built.replace(/[\u2068\u2069]/g,"").includes("microsoft/FreeHand v0.2.0")&&content.built.includes("0042abcd"));
    assert.equal(content.note,cat["Freehand DG is an independent Windows edition based on Microsoft FreeHand, maintained by ADADP AI LTD. It is not affiliated with, sponsored by, or endorsed by Microsoft."]);
  }
});

test("the Windows package explicitly includes the migration locale module",()=>{
  const config=require(path.join(desk,"..","electron-builder.win.js"));
  for(const name of ["windows/language.js","windows/locale-pilot.js","windows/locale-v022.js","windows/locales.js"])assert.ok(config.files.includes(name),name);
});
test("About attribution is localized in all twenty locales, including the fallback message box",()=>{
  const pkg={freehandDisplayName:"Freehand DG"};
  for(const {id} of realRegistry.enabled){
    const note=about.aboutContent(pkg,"0.2.2-win.3",{},id).note;
    assert.equal(note,language.t(about.DISCLAIMER,id));
    assert.ok(note.includes("ADADP AI LTD")&&note.includes("Microsoft FreeHand")&&note.includes("Freehand DG"),id);
    assert.equal(note===about.DISCLAIMER,id==="en",id);
    assert.ok(language.dialogOptions(about.aboutInfo(pkg,"0.2.2-win.3",{}),id).detail.includes(note),id);
  }
});
