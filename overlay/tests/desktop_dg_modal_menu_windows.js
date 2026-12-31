"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const read=f=>fs.readFileSync(path.join(__dirname,"..",f),"utf8");
const source=read("desktop/main.js");
const menuSource=source.slice(source.indexOf("let dgModalMenuOpen = false;"),source.indexOf("// A hidden Electron window may have a ready DOM"));
const ipcSource=source.slice(source.indexOf('ipcMain.handle("set-dg-modal-open"'),source.indexOf('ipcMain.handle("open-manual"'));
function harness(platform="win32"){
  let menu,called=[],builds=0,handler;
  const frame={},sender={mainFrame:frame};
  const ctx={WINDOWS:platform==="win32",process:{platform},t:x=>x,
    readState:()=>({shortcuts:{new:"Mod+Shift+N"}}),quitLabel:()=>"Quit",
    quitFreehand:()=>called.push("quit"),tell:(...args)=>called.push(args),
    pickFolder:async()=>{called.push("picker");return "x";},openManual:()=>called.push("manual"),
    openUpdates:()=>called.push("updates"),openWhatsNew:()=>called.push("news"),openAbout:()=>called.push("about"),
    lang:{role:(role,label)=>({role,label}),hasCatalog:()=>true},
    Menu:{buildFromTemplate:x=>x,setApplicationMenu:x=>{menu=x;builds++;}},
    ipcMain:{handle:(name,fn)=>{assert.equal(name,"set-dg-modal-open");handler=fn;}},
    assertTrusted:e=>{if(e.sender!==sender)throw new Error("Untrusted window");},
  };
  vm.createContext(ctx);vm.runInContext(menuSource+ipcSource,ctx);vm.runInContext("buildMenu()",ctx);
  return {menu:()=>menu,find:label=>menu.flatMap(x=>x.submenu||[]).find(x=>x.label===label),
    role:role=>menu.flatMap(x=>x.submenu||[]).find(x=>x.role===role),called,builds:()=>builds,
    set:x=>handler({sender,senderFrame:frame},x),handler,frame,sender,rebuild:()=>vm.runInContext("buildMenu()",ctx)};
}
test("DG modal disables misleading native navigation and shortcuts, not app/window controls",()=>{
 const h=harness();
 const blocked=h.menu().flatMap(x=>x.submenu||[]).filter(i=>i.click&&i.label!=="Quit");
 const stale=h.find("New Session");
 assert.ok(blocked.length>=17);
 assert.equal(stale.accelerator,"CmdOrCtrl+Shift+N");
 assert.equal(h.set(true),true);
 for(const old of blocked){
   const item=h.find(old.label);assert.equal(item.enabled,false,old.label);assert.equal(item.registerAccelerator,false,old.label);
   item.click();
 }
 stale.click();
 assert.deepEqual(h.called,[]);
 for(const role of ["reload","toggleDevTools"])assert.equal(h.role(role).enabled,false);
 for(const role of ["undo","redo","cut","copy","paste","selectAll","zoomIn","zoomOut","togglefullscreen","minimize","close"])
   assert.notEqual(h.role(role).enabled,false,role);
 assert.notEqual(h.find("Quit").enabled,false);
 let count=h.builds();assert.equal(h.set(true),true);assert.equal(h.builds(),count);
 h.rebuild();assert.equal(h.find("New Session").enabled,false);
 assert.equal(h.set(false),false);
 for(const old of blocked)assert.notEqual(h.find(old.label).enabled,false,old.label);
 h.find("New Session").click();assert.deepEqual(h.called,[["new"]]);
});
test("IPC accepts only a trusted Windows main frame and an exact boolean",()=>{
 const h=harness();assert.throws(()=>h.handler({sender:{},senderFrame:{}},true),/Untrusted/);
 assert.throws(()=>h.handler({sender:h.sender,senderFrame:{}},true),/Untrusted/);
 assert.throws(()=>h.set("true"),/Invalid/);
 assert.equal(h.set(true),true);assert.equal(h.set(false),false);
 const other=harness("linux");assert.throws(()=>other.set(true),/Not available/);
});
test("renderer synchronizes modal class/open transitions and native resets on renderer lifecycle",()=>{
 const app=read("src/freehand/web/app.js"),pre=read("desktop/preload.js");
 assert.match(pre,/setDGModalOpen: process\.platform === "win32" \? \(open\) => ipcRenderer\.invoke\("set-dg-modal-open", open\)/);
 assert.match(app,/attributeFilter: \["open", "class"\]/);
 assert.match(app,/dialog\.showModal\(\);\s*syncDGNativeMenu\(\);/);
 assert.match(source,/render-process-gone", \(\) => setDGModalMenu\(false\)/);
 assert.match(source,/if \(main && !inPlace\) setDGModalMenu\(false\)/);
 assert.match(source,/win = null; setDGModalMenu\(false\); notices\.close\(\)/);
});
