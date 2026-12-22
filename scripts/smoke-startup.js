// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// The installed app started the way an update leaves it: with the startup option set in state.json (maximized, full
// screen or neither) and, when `expect` is 1, with an earlier version recorded, so What's new must open by itself.
// Checks the window state, What's new (themed, in the page's language, two sections, its box off), the box when it is
// ticked, and what closing it records in state.json. Saves pictures when SMOKE_SHOTS is set.
//   node scripts/smoke-startup.js <debugging port> <mode: maximized|fullscreen|normal> <IsZoomed: 1|0> <state.json> <expect: 1|0> <tick: 1|0>
"use strict";
const fs = require("node:fs");
const path = require("node:path");

const [port, mode, zoomed, statePath, expect, tick] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let failures = 0;
const check = (what, ok, detail = "") => { console.log(`${ok ? "PASS" : "FAIL"} ${what}${detail ? `: ${detail}` : ""}`); if (!ok) failures += 1; };
async function target(match, tries = 40) {
  for (let i = 0; i < tries; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find((t) => t.type === "page" && match(t));
      if (page) return page;
    } catch { /* not listening yet */ }
    if (i + 1 < tries) await sleep(1000);
  }
  return null;
}
async function connect(url) {
  const ws = new WebSocket(url);
  await new Promise((resolve, reject) => { ws.onopen = resolve; ws.onerror = reject; });
  let id = 0; const pending = new Map();
  ws.onmessage = (event) => {
    const m = JSON.parse(event.data);
    if (m.id && pending.has(m.id)) { const { resolve, reject } = pending.get(m.id); pending.delete(m.id);
      if (m.error) reject(new Error(m.error.message)); else resolve(m.result); }
  };
  const send = (method, params = {}) => new Promise((resolve, reject) => { const n = ++id; pending.set(n, { resolve, reject });
    ws.send(JSON.stringify({ id: n, method, params })); });
  const evaluate = async (expression) => {
    const r = await send("Runtime.evaluate", { expression, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  return { send, evaluate, close: () => ws.close() };
}
const quick = (promise, ms = 3000) => Promise.race([Promise.resolve(promise).catch(() => {}), sleep(ms)]);
setTimeout(() => { console.error("FAIL: the startup smoke test took more than 4 minutes"); process.exit(1); }, 240000);
async function shot(client, name) {
  if (!process.env.SMOKE_SHOTS) return;
  fs.mkdirSync(process.env.SMOKE_SHOTS, { recursive: true });
  const data = await quick(client.send("Page.captureScreenshot", { format: "png" }), 8000);
  if (data) fs.writeFileSync(path.join(process.env.SMOKE_SHOTS, name), Buffer.from(data.data, "base64"));
}
const saved = () => { try { return JSON.parse(fs.readFileSync(statePath, "utf8")); } catch { return {}; } };

(async () => {
  const found = await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url));
  check("the main window opened", Boolean(found));
  if (!found) process.exit(1);
  const page = await connect(found.webSocketDebuggerUrl);
  await sleep(2500);
  const facts = await page.evaluate(`({ iw: innerWidth, ih: innerHeight, sw: screen.width, sh: screen.height, ow: outerWidth, oh: outerHeight, aw: screen.availWidth, ah: screen.availHeight })`);
  const placed = await quick(page.send("Browser.getWindowForTarget"), 3000);
  const state = placed && placed.bounds ? placed.bounds.windowState : "unknown";
  console.log(`  window (${mode}): ${JSON.stringify(facts)} state=${state} IsZoomed=${zoomed}`);
  if (mode === "maximized") check("it started maximized", zoomed === "1" || state === "maximized", `IsZoomed=${zoomed} state=${state}`);
  else if (mode === "fullscreen") check("it started in full screen", state === "fullscreen" || (facts.iw === facts.sw && facts.ih === facts.sh), `state=${state} ${facts.iw}x${facts.ih} of ${facts.sw}x${facts.sh}`);
  else check("it started as an ordinary window", zoomed !== "1" && state !== "fullscreen" && !(facts.iw === facts.sw && facts.ih === facts.sh), `IsZoomed=${zoomed} state=${state}`);
  const theme = await page.evaluate(`getComputedStyle(document.body).backgroundColor`);
  await shot(page, `startup-${mode}.png`);

  const news = await target((t) => /whatsnew\.html/.test(t.url), expect === "1" ? 30 : 12);
  check(expect === "1" ? "What's new opened by itself after the update" : "What's new did not open again", expect === "1" ? Boolean(news) : !news);
  if (news) {
    const win = await connect(news.webSocketDebuggerUrl);
    await sleep(800);
    const w = await quick(win.evaluate(`({ dir: document.documentElement.dir, lang: document.documentElement.lang, query: location.search,
      heading: document.getElementById("heading").textContent, title: document.querySelector("#article h2")?.textContent || "",
      sections: document.querySelectorAll("#article section").length, nav: !document.getElementById("versions").hidden,
      items: document.querySelectorAll("#article li").length, again: document.getElementById("again").checked,
      background: getComputedStyle(document.body).backgroundColor, buttons: [...document.querySelectorAll("button")].filter((b) => !b.closest("#versions")).length,
      fits: document.documentElement.scrollHeight <= innerHeight + 2 })`), 5000) || {};
    console.log(`  What's new: ${JSON.stringify(w)}`);
    check("What's new has two sections, its releases and its box off", w.sections === 2 && w.items > 0 && w.again === false && /^Freehand DG \d+\.\d+\.\d+-win\.\d+$/.test(w.title), JSON.stringify(w));
    check("What's new is themed and in the page's language, with no Close button", /theme=/.test(w.query || "") && w.buttons === 0 && w.fits === true
      && (w.lang === "he" ? w.dir === "rtl" && /[\u0590-\u05ff]/.test(w.heading) : w.dir === "ltr" && /What's new/.test(w.heading)), `${w.lang} ${w.dir} ${w.heading}`);
    check("What's new is in the page's colour, not white first", w.background === theme || /rgb\((15, 15, 17|26, 27, 38|238, 229, 213)\)/.test(w.background || ""), `${w.background} / ${theme}`);
    await quick(shot(win, `whatsnew-auto-${w.lang}-${mode}.png`), 8000);
    if (tick === "1") { await quick(win.evaluate(`document.getElementById("again").click(); 1`)); await sleep(300);
      check("the box can be ticked", await quick(win.evaluate(`document.getElementById("again").checked`)) === true); await quick(shot(win, `whatsnew-auto-ticked-${w.lang}.png`), 8000); }
    await quick(win.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }));
    await quick(win.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }), 500);
    win.close();
    let gone = false;
    for (let i = 0; i < 10 && !gone; i++) { await sleep(500); gone = !(await target((t) => /whatsnew\.html/.test(t.url), 1)); }
    check("Esc closes What's new", gone);
    let kept = saved().whatsNew || {};
    console.log(`  state.json whatsNew: ${JSON.stringify(kept)}`);
    if (kept.lastSeen === "0.1.5-win.3") { await sleep(3000); const all = saved(); kept = all.whatsNew || {}; console.log(`  3 s later: ${JSON.stringify(kept)} error=${JSON.stringify(all.whatsNewError || null)} debug=${JSON.stringify(all.whatsNewDebug || null)} keys=${Object.keys(all).join(",")}`); }
    check(tick === "1" ? "closing it with the box ticked keeps it for the next launch" : "closing it records that these notes were seen, once",
      /^\d+\.\d+\.\d+-win\.\d+$/.test(kept.lastSeen || "") && kept.lastSeen !== "0.1.5-win.3" && kept.showNextLaunch === (tick === "1")
      && (tick !== "1" || kept.from === "0.1.5-win.3"), JSON.stringify(kept));
  }
  page.close();
  process.exit(failures ? 1 : 0);
})().catch((error) => { console.error(error.stack || error.message); process.exit(1); });
