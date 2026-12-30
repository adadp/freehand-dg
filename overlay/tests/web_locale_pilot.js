"use strict";
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const {test} = require("node:test");
const web = path.join(__dirname, "..", "src", "freehand", "web");
const desk = path.join(__dirname, "..", "desktop", "windows");
const load = (dir,file)=>fs.readFileSync(path.join(dir,file),"utf8");
// The 0.2.1 migration adds these existing-locale strings and upstream patterns; preserve all original coverage.
const migrationWebKeys = [
  "Starting the conversation…",
  "Go back",
  "Message not sent. It is kept as a draft where you wrote it.",
  "Continue from the last saved step",
  "Project name",
  "Use folder name",
  "Asked 1 question",
  "Waiting",
  "Skipped",
  "stopped",
  "no result",
  "Another session overlapped this turn in the same folder. Authorship is ambiguous; review the diff and restore individual changes in Git, or use separate worktrees for parallel work.",
  "1 question for you",
  "To answer",
  "Show question",
  "Question",
  "Questions already pending",
  "Not pending",
  "No longer waiting for this request",
  "Skip group",
  "Send group",
  "Configuration reference",
  "Open file",
  "Could not create config.json. Check the settings folder permissions.",
  "The settings path is not a regular file.",
  "All from the service",
  "Only chosen",
  "Models in the picker",
  "Search or add a model ID",
  "At most 1000 models can be chosen.",
  "Everything the service offers, asked each time the picker opens.",
  "Turn on the models to list. Until then the picker shows everything the service offers.",
  "in use",
  "The model in use is always listed",
  "Automatic updates",
  "Could not save update preference",
  "Download in the background. Install manually from Finder.",
  "Download in the background and install on quit when idle.",
  "The conversation took too long to open. Try again.",
  "Back to the question, before the model reads it",
  "Copy Markdown"
];
const migrationNativeKeys = [
  "Quit Freehand, then open the disk image and drag Freehand to Applications to finish installing.",
  "Show in Finder",
  "Open the downloaded disk image to install.",
  "Update downloaded. Quit Freehand when idle to install it.",
  "Drafts were not saved",
  "Invalid update preference",
  "Could not save update preference"
];
// R3: exact restore/refusal messages, including their explicit UI wrappers.
const r3SafetyKeys = [
  "Ambiguous saved checkout index. No files were restored.",
  "Cannot locate safe temporary storage outside the project. No files were restored.",
  "Cannot verify historical checkout attributes. No files were restored.",
  "Cannot verify historical checkout content. No files were restored.",
  "Could not prepare the saved merge inputs. No files were restored.",
  "Could not secure verified checkout content. No files were restored.",
  "Historical checkout requires an unverified custom filter. No files were restored.",
  "Insufficient temporary storage to prepare the restore. No files were restored.",
  "No saved file checkpoint for this message.",
  "Prepared checkout does not match the saved paths. No files were restored.",
  "Required historical saved content could not be prepared. No files were restored.",
  "Required historical saved path is unavailable. No files were restored.",
  "Required saved checkout content could not be prepared. No files were restored.",
  "Required saved checkout content is unavailable or corrupt. No files were restored.",
  "Required saved content could not be prepared in temporary storage. No files were restored.",
  "Required saved content could not be read. No files were restored.",
  "Required saved content has an invalid object identity.",
  "Required saved content is unavailable or corrupt. No files were restored.",
  "Required saved tree paths are unavailable. No files were restored.",
  "Unsupported prepared checkout path. No files were restored.",
  "Unsupported saved file mode. No files were restored.",
  "A later operation has no saved file checkpoint. File restoration across it is unavailable.",
  "These checkpoints have no recorded turn end. Use Git to restore reviewed files."
].flatMap(k => [k, 'The files could not be restored: '+k, 'File restoration unavailable: '+k]);
const migrationPatterns = [
  "^Asked (\\d+) questions$",
  "^(\\d+) questions for you$",
  "^Questions (\\d+–\\d+)$",
  "^Waiting for answers (\\d+–\\d+)$",
  "^(\\d+) to answer$"
];

test("actual pilot catalogs preserve identity, placeholders and English fallback",()=>{
  const root={lang:"en",dir:"ltr"};
  const ctx={document:{documentElement:root,body:{},querySelectorAll:()=>[],createTreeWalker:()=>({nextNode:()=>false})},
    MutationObserver:class{observe(){} takeRecords(){return []}},NodeFilter:{SHOW_TEXT:4},requestAnimationFrame:f=>f()};
  ctx.window=ctx;vm.createContext(ctx);
  vm.runInContext(load(web,"locale-registry.js"),ctx);
  for(const file of ["i18n-he.js","i18n-pilot.js","i18n-v022-locales.js","i18n-dg-legacy.js","i18n.js"])vm.runInContext(load(web,file),ctx);
  const c=ctx.freehandLocaleCatalogs, t=ctx.freehandI18n.translate;
  assert.equal(Object.keys(c.de.table).length,Object.keys(c.ja.table).length);
  assert.ok(Object.keys(c.de.table).length>=140);
  for(const key of Object.keys(c.de.table)){
    assert.ok(c.ja.table[key],key);
    assert.ok(Object.hasOwn(ctx.freehandI18n.hebrew.table,key), "unregistered English source: "+key);
    const placeholders=s=>[...s.matchAll(/\{\w+\}|\$\d+/g)].map(m=>m[0]).sort();
    for(const locale of ["de","ja"])assert.deepEqual(placeholders(c[locale].table[key]),placeholders(key),key);
  }
  assert.equal(t("Settings","de"),"Einstellungen");
  assert.equal(t("Settings","ja"),"設定");
  assert.equal(t("3 of 12","de"),"3 von 12");
  assert.equal(t("3 of 12","ja"),"3 / 12");
  for(const locale of ["de","ja"])for(const key of ["Delivery Guard","Probe","Review","Work","Verify"])assert.equal(t(key,locale),key);
  assert.equal(t("unknown 0042","de"),null);
  const registryModule={exports:{}};
  vm.runInNewContext(load(desk,"locales.js"),{module:registryModule});
  const lang={exports:{}};
  vm.runInNewContext(load(desk,"language.js"),{module:lang,require:id=>id==="./locales"?registryModule.exports:require(path.join(desk,id))});
  const l=lang.exports;
  const nativeCatalogs=require(path.join(desk,"locale-pilot.js"));
  for(const key of migrationNativeKeys){
    assert.ok(Object.hasOwn(l.HE,key),"missing migrated Hebrew native key: "+key);
    for(const locale of ["de","ja","fr","it","ru","es","zh"])assert.ok(nativeCatalogs[locale].table[key],locale+": "+key);
  }
  for(const locale of ["de","ja"])for(const key of Object.keys(nativeCatalogs[locale].table))assert.ok(Object.hasOwn(l.HE,key),"unregistered native source: "+key);
  assert.equal(l.set("de"),"de");assert.equal(l.t("File"),"Datei");
  assert.equal(l.set("ja"),"ja");assert.equal(l.t("File"),"ファイル");
  assert.equal(l.t("Freehand DG {v} is available"),"Freehand DG {v} が利用可能です");
  assert.equal(l.t("unknown 0042"),"unknown 0042");
  assert.equal(l.nativeLocale("ja").tag,"ja"); assert.equal(l.nativeLocale("ja").dir,"ltr");
  assert.equal(l.nativeLocale("zh").tag,"zh-CN");
  assert.equal(l.nativeLocale("he").dir,"rtl");
  assert.match(l.t("Built from microsoft/FreeHand v0.2.0 (commit 0042) with the Windows port patch."),/microsoft\/FreeHand v0\.2\.0 .*0042/);
  assert.equal(l.t("Freehand DG 0.2.0-win.1 is available"),"Freehand DG 0.2.0-win.1 が利用可能です");
  assert.equal(l.dialogOptions({buttons:["Cancel","Copy","Quit"]}).buttons[1],"コピー");
  assert.equal(require(path.join(desk,"locales.js")).find("de").id,"de");
  assert.equal(require(path.join(desk,"locales.js")).find("ja").id,"ja");
});

const recoveryPersistenceKeys = [
  "Undo recovery history cannot be read. File restoration is unavailable.",
  "The files could not be restored: Undo recovery history cannot be read. File restoration is unavailable.",
  "File restoration unavailable: Undo recovery history cannot be read. File restoration is unavailable.",
  "Undo recovery history is invalid. File restoration is unavailable.",
  "The files could not be restored: Undo recovery history is invalid. File restoration is unavailable.",
  "File restoration unavailable: Undo recovery history is invalid. File restoration is unavailable.",
  "A prior file restore could not be finalized. The workspace or conversation may already have changed. Inspect the files and history before further Undo.",
  "The files could not be restored: A prior file restore could not be finalized. The workspace or conversation may already have changed. Inspect the files and history before further Undo.",
  "File restoration unavailable: A prior file restore could not be finalized. The workspace or conversation may already have changed. Inspect the files and history before further Undo.",
  "Undo recovery history could not be saved. No files were restored.",
  "The files could not be restored: Undo recovery history could not be saved. No files were restored.",
  "File restoration unavailable: Undo recovery history could not be saved. No files were restored.",
  "File restoration did not finish reliably. Files may already have changed; inspect the workspace before further Undo.",
  "The files could not be restored: File restoration did not finish reliably. Files may already have changed; inspect the workspace before further Undo.",
  "File restoration unavailable: File restoration did not finish reliably. Files may already have changed; inspect the workspace before further Undo.",
  "File restoration did not reach verified preparation.",
  "The files could not be restored: File restoration did not reach verified preparation.",
  "File restoration unavailable: File restoration did not reach verified preparation.",
  "Files were restored, but Undo history could not be finalized. Inspect the workspace before further Undo; do not repeat the restore.",
  "The files could not be restored: Files were restored, but Undo history could not be finalized. Inspect the workspace before further Undo; do not repeat the restore.",
  "File restoration unavailable: Files were restored, but Undo history could not be finalized. Inspect the workspace before further Undo; do not repeat the restore.",
  "File restoration completion cannot be verified.",
  "The files could not be restored: File restoration completion cannot be verified.",
  "File restoration unavailable: File restoration completion cannot be verified.",
  "Files and conversation were restored, but Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "The files could not be restored: Files and conversation were restored, but Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "File restoration unavailable: Files and conversation were restored, but Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "Files were restored, but conversation or Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "The files could not be restored: Files were restored, but conversation or Undo history could not be finalized. Inspect the workspace and history before further Undo.",
  "File restoration unavailable: Files were restored, but conversation or Undo history could not be finalized. Inspect the workspace and history before further Undo."
];

test("L3 core catalogs preserve matching source keys, placeholders, canonical names and Chinese precedence",()=>{
  function runtime(supplement, conflict=false) {
    const root={lang:"en",dir:"ltr"};
    const ctx={document:{documentElement:root,body:{},querySelectorAll:()=>[],createTreeWalker:()=>({nextNode:()=>false})},MutationObserver:class{observe(){} takeRecords(){return []}},NodeFilter:{SHOW_TEXT:4},requestAnimationFrame:f=>f()};
    ctx.window=ctx;vm.createContext(ctx);
    vm.runInContext(load(web,"locale-registry.js"),ctx);
    for(const f of ["i18n-he.js", "i18n-pilot.js"])vm.runInContext(load(web,f),ctx);
    if(!supplement)delete ctx.freehandLocaleCatalogs.zh;
    if(conflict){ctx.freehandLocaleCatalogs.zh.table["No conversations yet"]="FORBIDDEN OVERRIDE";ctx.freehandLocaleCatalogs.zh.table.Pending="FORBIDDEN OVERRIDE";}
    for(const f of ["i18n-dg-legacy.js","i18n.js"])vm.runInContext(load(web,f),ctx);
    return ctx;
  }
  const ctx=runtime(true), baseline=runtime(false), c=ctx.freehandLocaleCatalogs, t=ctx.freehandI18n.translate;
  const keys=Object.keys(c.fr.table).sort(), placeholders=s=>[...s.matchAll(/\{\w+\}|\$\d+/g)].map(m=>m[0]).sort();
  assert.equal(keys.length,1600+migrationWebKeys.length+r3SafetyKeys.length+recoveryPersistenceKeys.length-1);
  for (const key of [...r3SafetyKeys,...recoveryPersistenceKeys]) assert.ok(keys.includes(key), 'missing R3 safety text: '+key);
  for(const key of migrationWebKeys)assert.ok(keys.includes(key),"missing migrated key: "+key);
  assert.deepEqual(keys,Object.keys(c.de.table).sort());
  assert.deepEqual(keys,Object.keys(c.ja.table).sort());
  const canonical=["Delivery Guard","Probe","Review","Work","Verify","CAB Parchment","Omarchy (Tokyo Night)"];
  for(const lang of ["fr","it","ru","es","ko","pt","pl","nl"]){
    assert.deepEqual(Object.keys(c[lang].table).sort(),keys);
    for(const key of keys){
      const value=c[lang].table[key];
      assert.ok(Object.hasOwn(ctx.freehandI18n.hebrew.table,key),"unregistered source: "+key);
      assert.ok(typeof value==="string" && value.trim(),lang+": "+key);
      assert.deepEqual(placeholders(value),placeholders(key),lang+": "+key);
      assert.equal(t(key,lang),value);
    }
    for(const key of canonical)assert.equal(t(key,lang),key);
    for(const key of ["calls=1","calls=0"])assert.ok(t("Review makes at most one attempt. Use calls=1 for review and calls=0 for inline operations.",lang).includes(key));
    assert.match(t("Acceptance: HOLD",lang),/HOLD/);
    assert.equal(t("unknown 0042",lang),null);
  }
  const migratedZhSupplement=migrationWebKeys.filter(k=>!Object.hasOwn(baseline.freehandI18n.zh,k));
  assert.equal(migratedZhSupplement.length,16);
  assert.equal(Object.keys(c.zh.table).length,908+migratedZhSupplement.length+r3SafetyKeys.length+recoveryPersistenceKeys.length);
  for(const key of migratedZhSupplement)assert.ok(Object.hasOwn(c.zh.table,key),"missing Chinese supplement: "+key);
  for(const key of migrationWebKeys)assert.ok(t(key,"zh"),"missing migrated Chinese text: "+key);
  for(const [key,value] of Object.entries(c.zh.table)) {
    assert.ok(keys.includes(key));
    assert.deepEqual(placeholders(value),placeholders(key));
    assert.equal(t(key,"zh"),value);
  }
  for(const key of keys.filter(k=>!Object.hasOwn(c.zh.table,k)))assert.equal(t(key,"zh"),baseline.freehandI18n.translate(key,"zh"));
  assert.equal(t("No conversations yet","zh"),"还没有会话");
  assert.equal(runtime(true,true).freehandI18n.translate("No conversations yet","zh"),"还没有会话");
  assert.equal(t("No saved file checkpoint for this message.","zh"),"此消息没有已保存的文件检查点。");
  assert.equal(t("Pending","zh"),"待处理"); // DG deliberately uses a neutral pending state in both review and question UI
  assert.equal(runtime(true,true).freehandI18n.translate("Pending","zh"),"待处理");
  for(const [lang,git,pin] of [
    ["fr","Examiner le diff sélectionné","Épingler en haut"],
    ["de","Ausgewählten Diff prüfen","Oben anheften"],
    ["it","Esamina diff selezionato","Fissa in alto"],
    ["ja","選択した差分をレビュー","上部にピン留め"],
    ["ru","Проверить выбранную разницу","Закрепить вверху"],
    ["es","Revisar diff seleccionado","Fijar arriba"],
  ]){
    assert.equal(t("Review selected diff",lang),git);
    assert.equal(t("Pin to the top",lang),pin);
    assert.notEqual(t("Delete permanently",lang),t("Archive",lang));
    assert.notEqual(t("Discard unstaged changes?",lang),t("Discard unsaved changes?",lang));
  }
  const patterns=Object.keys(c.de.patterns).sort();
  assert.equal(patterns.length,79+migrationPatterns.length);
  for(const source of migrationPatterns)assert.ok(patterns.includes(source),"missing migrated pattern: "+source);
  assert.deepEqual(patterns,Array.from(ctx.freehandI18n.patterns,([re])=>re.source).sort());
  for(const lang of ["fr","de","it","ja","ru","es","ko","pt","pl","nl"]){
    assert.deepEqual(Object.keys(c[lang].patterns).sort(),patterns);
    for(const source of patterns){
      assert.doesNotThrow(()=>new RegExp(source));
      assert.deepEqual(placeholders(c[lang].patterns[source]),placeholders(c.de.patterns[source]),source);
      const upstream=ctx.freehandI18n.patterns.find(([re])=>re.source===source)[1];
      assert.deepEqual(placeholders(c[lang].patterns[source]),placeholders(upstream),source);
    }
    assert.ok(t("New conversation in Search",lang).includes("Search"));
    assert.ok(t("Delete “Settings”?",lang).includes("Settings"));
    assert.ok(t("Changes since “Archive”",lang).includes("Archive"));
    assert.ok(t("12 files changed",lang).includes("12"));
    assert.ok(t("Reverted 0042 files",lang).includes("0042"));
    assert.ok(t("Retrying request 1/2",lang).includes("1/2"));
    assert.ok(t("$12.34 estimated · 3 sessions",lang).includes("$12.34"));
    assert.ok(t("The OpenAI API, at https://example.invalid/v1",lang).includes("https://example.invalid/v1"));
    assert.ok(t("Search\nEither way, commands run with your permissions: Freehand DG has no sandbox. Use a container for code you do not trust.",lang).startsWith("Search\n"));

  }
  for(const [sample,capture] of [["Asked 42 questions","42"],["42 questions for you","42"],["Questions 42–43","42–43"],["Waiting for answers 42–43","42–43"],["42 to answer","42"]]){
    for(const lang of ["he","de","ja","fr","it","ru","es","zh"]){
      assert.ok(t(sample,lang)?.includes(capture),lang+": "+sample);
      // French uses the same word for “Questions”; the localized phrase is legitimately identical.
      if(lang==="fr" && sample==="Questions 42–43")assert.equal(t(sample,lang),sample);
      else assert.notEqual(t(sample,lang),sample);
    }
    assert.equal(t(sample,"en"),null);
  }
  for(const [lang,add,others] of [
    ["fr","Ajouter une connexion","Autre modèle…"],["de","Verbindung hinzufügen","Anderes Modell…"],
    ["it","Aggiungi una connessione","Altro modello…"],["ja","接続を追加","その他のモデル…"],
    ["ru","Добавить подключение","Другая модель…"],["es","Añadir una conexión","Otro modelo…"],
  ]){
    assert.equal(t("Add a connection",lang),add);
    assert.equal(t("Other model…",lang),others);
    for(const key of ["Anthropic","OpenAI Chat Completions","OpenAI Responses","ChatGPT","GitHub Copilot"])assert.equal(t(key,lang),key);
    for(const key of ["context_window","max_output_tokens","reasoning_effort","request_extra","service_tier"])assert.ok(t("Override "+key,lang).includes(key));
    assert.ok(t("Persistent can run for up to 24 hours and may cost more.",lang).includes("24"));
    for(const key of ["tools=0","agents=0","tools=1"])assert.ok(t("For review use tools=0 agents=0. For inline Work or Verify use tools=1 agents=0.",lang).includes(key));
    assert.ok(t("Delivery Guard host | HOLD. Add probe or a mode after DG/1. Start at the first character of the first line. Your input was not sent.",lang).includes("DG/1"));
    assert.ok(t("This records your decision for the selected seal, not a PASS from the host. No merge, publish or model call.",lang).includes("PASS"));
    assert.ok(t("OffScript artifact SHA-256",lang).includes("SHA-256"));
    assert.ok(t("Use mode=review and put the task on the next line. Do not attach files.",lang).includes("mode=review"));
    assert.equal(t("Delivery Guard 0.3.0",lang),"Delivery Guard 0.3.0");
    assert.equal(t("OffScript",lang),"OffScript");
    assert.ok(t("Monthly budget (USD, informational; does not stop models)",lang).includes("USD"));
    assert.ok(t("A suggested next message after a reply. Tab or → accepts; nothing is sent automatically. Off by default.",lang).includes("Tab"));
    assert.ok(t("Restart the local service to use next-question suggestions. Reloading the window only refreshes the interface. Stop and restart freehand web, then reopen its address.",lang).includes("freehand web"));
    assert.notEqual(t("Stopped mid-reply: the model does not keep this part, and it is gone on a reload.",lang),t("Stopped mid-reply: the model has what it wrote so far.",lang));
    assert.notEqual(t("Spent this month",lang),t("Covered by your plan this month, at API prices",lang));
    for(const key of ["SKILL.md",".zip","GitHub"])assert.ok(t("No skills yet. Write one, import a SKILL.md, or use Install… for a .zip or a GitHub repository.",lang).includes(key));
    assert.ok(t("Authorize with a GitHub device code. Requires freehand-ai[copilot].",lang).includes("freehand-ai[copilot]"));
    assert.ok(t("Run `gcloud auth application-default login`, and install freehand-ai[vertex].",lang).includes("gcloud auth application-default login"));
    assert.ok(t("Tools from MCP servers. The model reaches them from bash with freehand mcp.",lang).includes("freehand mcp"));
    assert.ok(t("Use a different local development port, not Freehand DG's own service. Example: http://localhost:3000",lang).includes("http://localhost:3000"));



    assert.notEqual(t("Zoom in",lang),t("Zoom out",lang));
    assert.ok(t("Closing the window keeps Freehand DG running in the notification area: click its icon to open it again, or choose Quit from its menu (or File → Quit, Ctrl+Q) to exit. On by default.",lang).includes(lang==="de" ? "Strg+Q" : "Ctrl+Q"));
    assert.ok(t("The window opens in full screen; F11 leaves it. Turning this on turns off the maximized option. Off by default.",lang).includes("F11"));
    assert.notEqual(t("Update check failed. Check your connection and try again; no update was installed.",lang),t("Update ready",lang));
    assert.notEqual(t("Show rendered HTML",lang),t("Show HTML source",lang));
    assert.equal(t("Git",lang),"Git");
    assert.equal(t("Freehand DG",lang),"Freehand DG");
    assert.equal(t("AGENTS.md",lang),"AGENTS.md");
    assert.notEqual(t("Nothing running",lang),t("Nothing failed",lang));
    assert.notEqual(t("No file changes to revert.",lang),t("The files could not be restored: The selected files changed. Review the latest changes and try again.",lang));
    for(const key of ["Scope: ","Exclusions: ","Review receipt: "," · replaces the installed one"]){
      assert.equal(t(key,lang),c[lang].table[key]);
      assert.equal(t(key,"zh"),c.zh.table[key]);
      assert.equal(t(key,"en"),null);
      if(key.endsWith(" "))assert.ok(t(key,lang).endsWith(" "));
      if(key.startsWith(" "))assert.ok(t(key,lang).startsWith(" "));
    }
    assert.ok(t("Change the supplied text from state=draft to state=ready. No project files are changed.",lang).includes("state=draft"));
    assert.ok(t("Change the supplied text from state=draft to state=ready. No project files are changed.",lang).includes("state=ready"));
    assert.ok(t('Chat Completions only. For example: {"temperature": 0.7}. Not applied to Responses or Anthropic.',lang).includes('{"temperature": 0.7}'));
    assert.ok(t("Optional replacement. Stored in auth.json, not config.json. A key from the environment takes priority.",lang).includes("auth.json"));
    assert.ok(t("Optional replacement. Stored in auth.json, not config.json. A key from the environment takes priority.",lang).includes("config.json"));
    assert.ok(t("Use an uppercase key variable, such as CUSTOM_API_KEY.",lang).includes("CUSTOM_API_KEY"));
  }
  assert.equal(t("Settings","fr"),"Paramètres");
  assert.equal(t("Settings","it"),"Impostazioni");
  assert.equal(t("Settings","ru"),"Настройки");
  assert.equal(t("Settings","es"),"Configuración");
  assert.equal(t("3 of 12","fr"),"3 sur 12");
  assert.equal(t("3 of 12","it"),"3 di 12");
  assert.equal(t("3 of 12","ru"),"3 из 12");
  assert.equal(t("3 of 12","es"),"3 de 12");
  for(const lang of ["fr","it","ru","es","de","ja"])assert.equal(require(path.join(desk,"locales.js")).find(lang).id,lang);
});

test("All 102 Windows dynamic locale patterns preserve captures and respect prior lookups",()=>{
  function run(withExtra){
    const root={lang:"en",dir:"ltr"};
    const ctx={document:{documentElement:root,body:{},querySelectorAll:()=>[],createTreeWalker:()=>({nextNode:()=>false})},MutationObserver:class{observe(){} takeRecords(){return []}},NodeFilter:{SHOW_TEXT:4},requestAnimationFrame:f=>f()};
    ctx.window=ctx;vm.createContext(ctx);
    vm.runInContext(load(web,"locale-registry.js"),ctx);
    for(const file of ["i18n-he.js","i18n-pilot.js"])vm.runInContext(load(web,file),ctx);
    if(!withExtra)for(const data of Object.values(ctx.freehandLocaleCatalogs))data.extra=[];
    for(const f of ["i18n-dg-legacy.js","i18n.js"])vm.runInContext(load(web,f),ctx);
    return ctx;
  }
  const current=run(true), baseline=run(false), t=current.freehandDGLegacyI18n.translate, before=baseline.freehandDGLegacyI18n.translate;
  const samples=["The server answered 409.","Unexpected interface error: E-0042","Unexpected error: E-0042","Running git status in your shell · Esc stops it","you ran this · exit -42","The model looked at C:\\work\\0042.txt","Show rendered HTML","Show SVG source","Enter steers · Ctrl+Enter queues · Esc stops","Enter sends for the next step · Ctrl+Enter queues · Esc stops","Enter sends · Ctrl+Enter queues · Shift+Enter new line","Menu of example 0042","Archived sessions (42)…","1 conversation finished since you last looked","42 conversations finished since you last looked","Only archived conversations","Only archived sessions","Only archived projects","No conversations yet","No projects yet","Archived in C:\\test\\0042","“example 0042”\nIt is moved to the trash folder in Freehand DG's home, not erased. The files it changed stay as they are.","sample.txt · 4,042 characters, sent with the message","Remove the image 0042.png","Too large · limit 42 MB","sample.md (sent to the model)","The reasoning effort of Model 0042 is set by the model","Back as it was since your last message. The other files keep their changes; the model is told with your next message.","Back as they were since your last message. The other files keep their changes; the model is told with your next message.","Back as it was since “example 0042”. The other files keep their changes; the model is told with your next message.","Back as they were since “example 0042”. The other files keep their changes; the model is told with your next message.","No file has changed since your last message. What the model edits shows up here, to review before you keep it.","No file has changed in that turn.","Put every file back as it was since your last message","The files go back to how they were before “example 0042”. The model is told with your next message.","1 file also changed after the agent edited it, in the same places. Reverting replaces those changes; you can put them back afterwards.","42 files also changed after the agent edited them, in the same places. Reverting replaces those changes; you can put them back afterwards.","1 file put back","42 files put back","42 of 100 tokens in context","What the files changed since your last message","What the files changed since “example 0042”","Open in Editor 0042","Commit all 42 changed files on branch-0042","Commit all changes and push to origin/branch-0042","Commit, push to origin/branch-0042 and open a pull request into main","Push 42 commits to origin/branch-0042","Push and open a pull request into main","Open a pull request into main","Pull 42 commits from origin/branch-0042","All changes are committed on branch-0042 and pushed to origin/branch-0042.","branch-0042 is pushed to origin/branch-0042 and a pull request into main is opened #42.","42 commits on branch-0042 go to origin/branch-0042.","Fast-forward branch-0042 to origin/branch-0042.","The commits of branch-0042 are merged into the branch checked out in C:\\test\\0042. A merge that conflicts is undone.","Merged into branch-0042","The conversation starts in a new folder on branch branch-0042, from main","A worktree of branch-0042","Switch to branch-0042","New worktree from branch-0042…","The conversation gets a folder of its own and a new branch from main, so it can work beside others without touching your checkout. Name the branch:","42 models found.","Example Service reports what is left of a plan only through the Example CLI, which is not installed on this computer. Install it and sign in to see your limits here.","The Example CLI is installed but not signed in.","The Example CLI could not report your limits. E-0042","Freehand DG will run “npm install -g @openai/codex” on this computer. That downloads OpenAI's Codex command-line program from the npm registry and installs it for your user account, next to your other global npm programs. Nothing else is changed, and Freehand DG does not read Codex's sign-in. Afterwards, run “codex login” in a terminal to sign in. You can remove it later with “npm uninstall -g @openai/codex”.","Reported by the Example CLI for the account it is signed in to.","More for Example 0042","42 min ago","42 h ago","42 d ago","42 marked as reviewed","42 GB free on this disk","42 GB free","“example 0042” and its history cannot be brought back. The files it changed stay as they are.","Service default (model-0042)","Saved list: 42 models — pickers use it without asking the service","From your Example 0042 account.","Freehand DG runs the official Copilot runtime with its system keychain turned off, so your GitHub sign-in is kept in a file under C:\\test\\0042 instead of the keychain.","Enter code AB42 on GitHub.","settings-0042 must be a JSON object.","Install example-0042?","Add example-0042?","Get example-0042","Signed in as example-0042","github.com · Git over HTTPS · gh keeps the token, Freehand DG does not","github.com · gh keeps the token, Freehand DG does not","gh forgets the sign-in of example-0042 on this computer.","Another server is named example-0042; remove it under MCP servers first.","github as \"example-0042\". Its token is asked of gh each time it is called and never written to Freehand DG's settings. New conversations see it.","found: example-0042","example-0042 was not found: it is needed to start this server.","From: example-0042 (guessed from the repository, not from the MCP Registry)","From: example-0042","This replaces the server named example-0042.","example-0042 is not a text file. Import… takes one SKILL.md; for a .zip, use Install….","example-0042 42 files are deleted.","Cannot be installed: E-0042","example-0042 will be replaced.","Installed example-0042","42 MB of interface data · 3 terminals","Started example-0042"];
  const langs=["fr","de","it","ja","ru","es","zh","ko","pt","pl","nl"];
  const counters={new:0,previous:0};
  const upstream=current.freehandI18n.patterns.map(([re])=>re.source);
  assert.equal(upstream.length,79+migrationPatterns.length);
  // This old Hebrew main-pattern entry has no runtime source in v0.2.0; preserve it, but do not count it as reachable.
  assert.equal(Object.keys(current.freehandI18n.hebrew.patterns).filter(k=>!upstream.includes(k)).join(","),"^Show (\\d+) more$");
  for(const lang of langs){
    const catalog=current.freehandLocaleCatalogs[lang];
    if(lang!=="zh") {
      assert.equal(Object.keys(catalog.patterns).length,79+migrationPatterns.length);
      for(const key of upstream)assert.ok(catalog.patterns[key], lang+":"+key);
    }
    const extra=catalog.extra;
    assert.equal(extra.length,102);
    assert.equal(extra.length,samples.length);
    for(let i=0;i<samples.length;i++){
      const [source,replacement]=extra[i], sample=samples[i], re=new RegExp(source);
      assert.equal(re.source,new RegExp(current.freehandI18n.hebrew.extra[i][0]).source);
      const fields=s=>[...s.matchAll(/\$(\d)/g)].map(m=>m[1]).sort();
      assert.deepEqual(fields(replacement),fields(current.freehandI18n.hebrew.extra[i][1]));
      assert.ok(re.test(sample),source+" sample "+sample);
      const old=before(sample,lang), expected=sample.replace(re,replacement), actual=t(sample,lang);
      if(old!==null){assert.equal(actual,old,lang+":"+sample);counters.previous++;}
      else {assert.equal(actual,expected,lang+":"+sample);counters.new++;}
      for(const capture of sample.match(re).slice(1)) assert.ok(expected.includes(capture),lang+":"+source);
      assert.equal(t(sample,"en"),null);
      assert.equal(t(sample,"he"),before(sample,"he"));
    }
    for(const key of Object.keys(current.freehandI18n.hebrew.table))assert.equal(t(key,lang),before(key,lang),lang+":"+key);
  }
  assert.ok(counters.new>500,JSON.stringify(counters));
  console.log("Windows dynamic pattern lookups: "+JSON.stringify(counters));
});
