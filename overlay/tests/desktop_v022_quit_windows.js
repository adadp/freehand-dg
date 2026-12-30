"use strict";
const {test}=require("node:test"), assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path"), vm=require("node:vm");
const code=fs.readFileSync(path.join(__dirname,"../desktop/main.js"),"utf8");
const begin=code.indexOf("async function quitFreehand()"), end=code.indexOf("\nfunction createWindow(", begin);
assert.ok(begin>=0&&end>begin);
for(const scenario of ["idle","busy","draft-failed","shutdown-refused","service-unavailable"]){
 test("explicit fully quit: "+scenario,async()=>{
  const events=[],flags={quittingFully:false,serviceStoppedForQuit:false,restarting:false,applyingUpdate:false};
  const ctx={...flags,win:{setEnabled:v=>events.push(["enabled",v])},showWindow:()=>events.push(["show"]),t:s=>s,
   lang:{dialogOptions:s=>s},dialog:{showMessageBox:async(_win,m)=>events.push(["warning",m.message])},
   app:{quit:()=>events.push(["quit"])}, saveWindowDrafts:async()=>{events.push(["save"]); if(scenario==="draft-failed")throw Error("save")},
   callService:async(url,payload)=>{events.push([url,payload]); if(scenario==="service-unavailable")throw Error("unreachable");
    if(url==="/api/ping")return {busy:scenario==="busy"};
    if(scenario==="shutdown-refused")throw Error("late busy");return {ok:true};}
  };
  vm.createContext(ctx);vm.runInContext(code.slice(begin,end),ctx);await ctx.quitFreehand();
  const steps=events.map(e=>e[0]);
  if(scenario==="idle"){
    assert.deepEqual(steps,["enabled","/api/ping","save","/api/shutdown","quit"]);
    assert.deepEqual({...events[3][1]},{only_if_idle:true});assert.equal(ctx.serviceStoppedForQuit,true);
  }else{
    assert.equal(ctx.serviceStoppedForQuit,false);assert.equal(ctx.quittingFully,false);
    assert.equal(steps.includes("quit"),false);assert.equal(steps.at(-1),"warning");
    assert.deepEqual(events.filter(e=>e[0]==="enabled").map(e=>e[1]),[false,true]);
    if(scenario==="service-unavailable"||scenario==="busy")assert.equal(steps.includes("save"),false);
    if(scenario!=="shutdown-refused")assert.equal(steps.includes("/api/shutdown"),false);
  }
 });
}