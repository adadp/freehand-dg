// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
// Smoke test for the in-app manual in the installed desktop app, driven through the DevTools protocol (the app is started
// with --remote-debugging-port): Settings lists "Freehand DG Manual", its button opens the viewer window, and the viewer has
// drawn every Mermaid diagram offline. Exits 1 when a check fails.
//   node scripts/smoke-manual-ui.js <debugging port>
"use strict";
const fs = require("node:fs");
const path = require("node:path");

const [port] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let failures = 0;
function check(what, ok, detail = "") {
  console.log(`${ok ? "PASS" : "FAIL"} ${what}${detail ? `: ${detail}` : ""}`);
  if (!ok) failures += 1;
}
async function target(match) {
  for (let i = 0; i < 60; i++) {
    try {
      const list = await (await fetch(`http://127.0.0.1:${port}/json/list`)).json();
      const page = list.find((t) => t.type === "page" && match(t));
      if (page) return page;
    } catch { /* not listening yet */ }
    await sleep(1000);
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

(async () => {
  const main = await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url));
  if (!main) { check("the app's page appeared", false); process.exit(1); }
  const page = await connect(main.webSocketDebuggerUrl);
  void page.evaluate("void openSettings('about')");                       // openSettings waits for the dialog to close
  await sleep(2500);
  const entry = await page.evaluate(`[...document.querySelectorAll("dialog[open] nav button")].map((b) => b.textContent)`);
  check("Settings lists Freehand DG Manual under the Freehand group, after About",
    entry.indexOf("Freehand DG Manual") === entry.indexOf("About") + 1 && entry.includes("About"), entry.join(", "));
  check("the page can open the manual", await page.evaluate("typeof window.freehandDesktop.openManual") === "function");
  await page.evaluate("void window.freehandDesktop.openManual()");
  const viewer = await target((t) => /viewer\.html/.test(t.url));
  check("the manual window opened", Boolean(viewer));
  if (viewer) {
    const view = await connect(viewer.webSocketDebuggerUrl);
    let svgs = 0, errors = 0, total = 0;
    for (let i = 0; i < 60 && (total === 0 || svgs + errors < total); i++) {
      await sleep(1000);
      [svgs, errors, total] = await view.evaluate(`[document.querySelectorAll("div.mermaid svg").length, document.querySelectorAll(".diagram-error").length, document.querySelectorAll("div.mermaid").length]`);
    }
    const facts = await view.evaluate(`({ title: document.title, tables: document.querySelectorAll("main table").length,
      toc: document.querySelectorAll("#toc a").length, scripts: document.querySelectorAll("main script, main iframe").length })`);
    check("every Mermaid diagram was drawn as SVG", total >= 5 && svgs === total && errors === 0, `${svgs}/${total}`);
    check("the page, tables and Contents list rendered", /manual/i.test(facts.title) && facts.tables >= 5 && facts.toc >= 10, JSON.stringify(facts));
    check("nothing active got through the sanitizer", facts.scripts === 0);
    if (process.env.SMOKE_SHOTS) {
      fs.mkdirSync(process.env.SMOKE_SHOTS, { recursive: true });
      await view.evaluate(`(document.querySelector("div.mermaid") || document.body).scrollIntoView()`);
      await sleep(500);
      const shot = await view.send("Page.captureScreenshot", { format: "png" });
      fs.writeFileSync(path.join(process.env.SMOKE_SHOTS, "manual-viewer.png"), Buffer.from(shot.data, "base64"));
    }
    view.close();
  }
  page.close();
  process.exit(failures ? 1 : 0);
})().catch((error) => { console.error(error.stack || error.message); process.exit(1); });
