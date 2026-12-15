// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
// Hebrew in the installed desktop app, driven through the DevTools protocol (the app runs with --remote-debugging-port):
// the page is switched to Hebrew and must read right to left (dir=rtl, the sidebar on the right, code left to right), the
// shell must record it (that is what rebuilds the menus), the manual viewer must open in the page's dark theme with no
// light first and show the Hebrew manual right to left with its diagrams drawn and its code left to right, and the About
// window must open in Hebrew, right to left, wide and without a Close button, and close with Esc. The model selector
// keeps a space after its icon; the update switches, the page's update notice and the update window (each state, en/he); the startup options and What's new. Then the two themes the Windows build adds
// (CAB Parchment, Omarchy) are put on the page and the windows. Saves pictures when SMOKE_SHOTS is set.
//   node scripts/smoke-hebrew-ui.js <debugging port> <state.json of the desktop app>
"use strict";
const fs = require("node:fs");
const path = require("node:path");

const [port, statePath] = process.argv.slice(2);
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let failures = 0;
const check = (what, ok, detail = "") => { console.log(`${ok ? "PASS" : "FAIL"} ${what}${detail ? `: ${detail}` : ""}`); if (!ok) failures += 1; };
async function target(match, tries = 60) {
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
// a call into a window that closes itself may never be answered: wait a little, then go on
const quick = (promise, ms = 2000) => Promise.race([Promise.resolve(promise).catch(() => {}), sleep(ms)]);
setTimeout(() => { console.error("FAIL: the Hebrew UI smoke test took more than 9 minutes"); process.exit(1); }, 540000);

async function shot(client, name) {
  if (!process.env.SMOKE_SHOTS) return;
  fs.mkdirSync(process.env.SMOKE_SHOTS, { recursive: true });
  const data = await client.send("Page.captureScreenshot", { format: "png" });
  fs.writeFileSync(path.join(process.env.SMOKE_SHOTS, name), Buffer.from(data.data, "base64"));
}
const HEBREW = "/[\\u0590-\\u05ff]/";

(async () => {
  const main = await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url));
  if (!main) { check("the app's page appeared", false); process.exit(1); }
  let page = await connect(main.webSocketDebuggerUrl);
  await page.evaluate(`localStorage.setItem("freehand.appearance", JSON.stringify({ language: "he", font: "system", size: 14, density: "comfortable" })); void location.reload(); 1`).catch(() => {});
  page.close();
  await sleep(3000);
  const again = await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url));
  page = await connect(again.webSocketDebuggerUrl);
  let lang = "";
  for (let i = 0; i < 30 && lang !== "he"; i++) { await sleep(1000); lang = await page.evaluate("document.documentElement.lang"); }
  check("the page is in Hebrew", lang === "he", lang);
  await sleep(1500);
  const text = await page.evaluate(`document.body.innerText`);
  check("the page shows Hebrew text", new RegExp(HEBREW.slice(1, -1)).test(text), text.slice(0, 60).replace(/\n/g, " | "));
  await shot(page, "hebrew-app.png");
  // the shell is told the language through freehandDesktop.setLanguage: it keeps it in state.json and rebuilds its menus
  let saved = "";
  for (let i = 0; i < 15 && saved !== "he"; i++) {
    try { saved = JSON.parse(fs.readFileSync(statePath, "utf8")).language || ""; } catch { /* not written yet */ }
    if (saved !== "he") await sleep(1000);
  }
  check("the shell recorded the language (its menus follow it)", saved === "he", saved);
  check("setLanguage is exposed to the page", await page.evaluate("typeof window.freehandDesktop.setLanguage") === "function");

  // right to left: dir on <html>, the sidebar on the right, and code still left to right
  const rtl = await page.evaluate(`(() => { const side = document.getElementById("side").getBoundingClientRect();
    const pre = document.createElement("pre"); pre.innerHTML = "<code>npm run build</code>";
    const say = document.createElement("div"); say.className = "say"; say.append(pre); document.getElementById("log").append(say);
    const code = getComputedStyle(pre).direction; say.remove();
    return { dir: document.documentElement.dir, sideRight: side.left > innerWidth / 2, code,
      input: getComputedStyle(document.getElementById("input")).unicodeBidi }; })()`);
  check("the page reads right to left (dir=rtl, the sidebar on the right)", rtl.dir === "rtl" && rtl.sideRight, JSON.stringify(rtl));
  check("code stays left to right, and the message box follows what is typed", rtl.code === "ltr" && rtl.input === "plaintext", JSON.stringify(rtl));
  await page.evaluate(`void openSettings("appearance"); 1`);
  await sleep(1500);
  const themes = await page.evaluate(`[...document.querySelectorAll("dialog.settings select option")].map((o) => o.value)`);
  check("Settings -> Appearance offers CAB Parchment and Omarchy", themes.includes("cab-parchment") && themes.includes("omarchy"), themes.join(","));
  await shot(page, "hebrew-settings.png");
  await page.evaluate(`document.querySelector("dialog.settings")?.close(); 1`);
  const setTheme = (name) => page.evaluate(`api("/api/settings", { key: "web_theme", value: ${JSON.stringify(name)} }).then(() => { applyTheme(${JSON.stringify(name)}); return document.documentElement.dataset.palette || document.documentElement.dataset.theme; })`);
  await setTheme("dark");

  // the manual: a new viewer, so it is made the way Help -> Freehand Manual makes it (in the theme, before its first paint)
  const open = await target((t) => /viewer\.html/.test(t.url), 1);
  if (open) { const old = await connect(open.webSocketDebuggerUrl); await quick(old.evaluate("window.close(); 1")); old.close(); await sleep(1500); }
  await page.evaluate("void window.freehandDesktop.openManual()");
  let viewer = await target((t) => /viewer\.html/.test(t.url));
  check("the manual window is open", Boolean(viewer));
  if (viewer) {
    const view = await connect(viewer.webSocketDebuggerUrl);
    let svgs = 0, errors = 0, total = 0;
    for (let i = 0; i < 60 && (total === 0 || svgs + errors < total); i++) {
      await sleep(1000);
      [svgs, errors, total] = await view.evaluate(`[document.querySelectorAll("div.mermaid svg").length, document.querySelectorAll(".diagram-error").length, document.querySelectorAll("div.mermaid").length]`);
    }
    const facts = await view.evaluate(`({ lang: document.documentElement.lang, dir: document.getElementById("doc").dir,
      htmlDir: document.documentElement.dir, query: location.search, theme: document.documentElement.dataset.theme,
      background: getComputedStyle(document.body).backgroundColor,
      h1: document.querySelector("main h1")?.textContent || "", toc: document.querySelectorAll("#toc a").length,
      preDir: getComputedStyle(document.querySelector("main code")).direction,
      diagramDir: getComputedStyle(document.querySelector("div.mermaid")).direction,
      tocTitle: document.querySelector(".toc-title").textContent, scripts: document.querySelectorAll("main script, main iframe").length })`);
    check("the Hebrew manual is shown (lang=he, right to left)", facts.lang === "he" && facts.dir === "rtl" && facts.htmlDir === "rtl" && new RegExp(HEBREW.slice(1, -1)).test(facts.h1), JSON.stringify(facts));
    check("the manual was opened dark, before its first paint (theme in its address, dark background)",
      /theme=dark/.test(facts.query) && /dir=rtl/.test(facts.query) && facts.theme === "dark" && facts.background === "rgb(15, 15, 17)", `${facts.query} ${facts.background}`);
    check("code and diagrams stay left to right", facts.preDir === "ltr" && facts.diagramDir === "ltr", `${facts.preDir}, ${facts.diagramDir}`);
    check("every Mermaid diagram of the Hebrew manual was drawn", total >= 5 && svgs === total && errors === 0, `${svgs}/${total}`);
    check("the Contents list and nothing active", facts.toc >= 10 && facts.scripts === 0, String(facts.toc));
    await shot(view, "hebrew-manual-top.png");
    await view.evaluate(`document.querySelector("div.mermaid").scrollIntoView({ block: "center" })`);
    await sleep(700);
    await shot(view, "hebrew-manual-diagram.png");
    await quick(view.evaluate("window.close(); 1"));
    view.close();
    await sleep(1000);
  }

  // Esc into a window of the Windows build's own; true once it has gone
  const escClose = async (win, pattern) => {
    await quick(win.send("Input.dispatchKeyEvent", { type: "keyDown", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }));
    await quick(win.send("Input.dispatchKeyEvent", { type: "keyUp", key: "Escape", code: "Escape", windowsVirtualKeyCode: 27 }), 500);
    win.close();
    let gone = false;
    for (let i = 0; i < 10 && !gone; i++) { await sleep(500); gone = !(await target((t) => pattern.test(t.url), 1)); }
    return gone;
  };

  // the model selector: a brand icon keeps its space from the model's name, in both directions
  const modelGap = async (name) => {
    const facts = await page.evaluate(`(() => { modelIcons.set("smoke-model", "openai");
      document.querySelector(".pop.models.smoke")?.remove();
      const pop = document.createElement("div"); pop.className = "pop models smoke";
      pop.style.cssText = "position: fixed; top: 120px; inset-inline-start: 50%; width: 300px; z-index: 50";
      pop.innerHTML = '<div class="model-list"><button type="button"></button><button type="button"></button></div>';
      const [one, two] = pop.querySelectorAll("button");
      one.append(modelName("smoke-model", "GPT-6.2 Sol")); two.append(modelName("smoke-model", "GPT-6.2 Sol Mini"));
      document.body.append(pop);
      const chip = document.getElementById("model");
      if (chip) { chip.hidden = false; chip.style.display = "inline-flex"; const effort = document.createElement("span"); effort.className = "effort";
        effort.textContent = document.documentElement.lang === "he" ? "בינוני" : "Medium"; chip.replaceChildren(modelName("smoke-model", "GPT-6.2 Sol"), effort); }
      const gap = (root) => { const logo = root.querySelector(".model-logo"); if (!logo) return null;
        const text = [...root.querySelector(".name").childNodes].find((n) => n.nodeType === 3); const r = document.createRange(); r.selectNodeContents(text);
        const a = logo.getBoundingClientRect(), b = r.getBoundingClientRect();
        return Math.round(a.left >= b.right ? a.left - b.right : b.left - a.right); };
      return { list: gap(one), chip: chip ? gap(chip) : null, dir: document.documentElement.dir }; })()`);
    await sleep(600);       // the icon itself is fetched
    check(`the model selector keeps a space between the icon and the name (${name})`, facts.list >= 4 && (facts.chip === null || facts.chip >= 4), JSON.stringify(facts));
    await shot(page, `${name}.png`);
    await page.evaluate(`document.querySelector(".pop.models.smoke")?.remove(); 1`);
  };
  await modelGap("hebrew-model-selector");

  // updates: Settings -> General's two switches (on by default, kept in state.json), the page's notice, and the update
  // window in every state; the real check runs first (this build is the newest, so it is up to date or says why not)
  const updatesPart = async (lang) => {
    if (lang === "he") {
      await page.evaluate(`void openSettings("defaults"); 1`);
      await sleep(1500);
      const rows = await page.evaluate(`[...document.querySelectorAll("dialog.settings .update-setting")].map((r) => [r.querySelector("b").textContent, r.querySelector(".switch").getAttribute("aria-checked")])`);
      check("Settings -> General has both update switches, on by default, in Hebrew", rows.length === 2 && rows.every((r) => r[1] === "true" && /[\u0590-\u05ff]/.test(r[0])), JSON.stringify(rows));
      await page.evaluate(`document.querySelector(".update-setting-slot")?.scrollIntoView({ block: "center" }); 1`);
      await sleep(400);
      await shot(page, "hebrew-settings-updates.png");
      await page.evaluate(`document.querySelectorAll("dialog.settings .update-setting .switch")[1].click(); 1`);
      await sleep(800);
      const saved = await page.evaluate("window.freehandDesktop.updateSettings()");
      let kept = null;
      try { kept = JSON.parse(fs.readFileSync(statePath, "utf8")).updates || null; } catch { /* checked below */ }
      check("turning off automatic downloads is kept (the shell and state.json)", saved.autoDownload === false && saved.autoCheck === true
        && kept && kept.autoDownload === false, `${JSON.stringify(saved)} ${JSON.stringify(kept)}`);
      await page.evaluate("window.freehandDesktop.setUpdateSettings({ autoDownload: true })");
      check("and turning it on again", (await page.evaluate("window.freehandDesktop.updateSettings()")).autoDownload === true);
      await page.evaluate(`document.querySelector("dialog.settings")?.close(); 1`);
      for (const [state, file] of [[{ phase: "ready", version: "0.1.6-win.1", settings: { autoDownload: true } }, "hebrew-update-notice.png"],
        [{ phase: "available", version: "0.1.6-win.1", settings: { autoDownload: false } }, "hebrew-update-notice-download.png"]]) {
        await page.evaluate(`window.freehandUpdateNotice.show(${JSON.stringify(state)}); 1`);
        await sleep(400);
        const notice = await page.evaluate(`document.querySelector(".update-notice")?.innerText || ""`);
        check(`the page's notice: ${state.phase}`, state.phase === "ready" ? /הפעלה מחדש לעדכון/.test(notice) : /הורדה/.test(notice), notice.replace(/\n/g, " | "));
        await shot(page, file);
      }
      await page.evaluate(`window.freehandUpdateNotice.show({ phase: "none" }); 1`);
    }
    check("the page can open the update window", await page.evaluate("typeof window.freehandDesktop.openUpdates") === "function");
    await page.evaluate("void window.freehandDesktop.openUpdates()");
    const found = await target((t) => /update\.html/.test(t.url));
    check(`the update window opened (${lang})`, Boolean(found));
    if (!found) return;
    const win = await connect(found.webSocketDebuggerUrl);
    let phase = "checking";
    for (let i = 0; i < 60 && /checking|idle/.test(phase); i++) { await sleep(500); phase = await quick(win.evaluate(`document.getElementById("update").dataset.phase`), 3000) || phase; }
    const real = await quick(win.evaluate(`({ dir: document.documentElement.dir, lang: document.documentElement.lang, query: location.search,
      heading: document.getElementById("heading").textContent, detail: document.getElementById("detail").textContent,
      background: getComputedStyle(document.body).backgroundColor })`), 5000) || {};
    console.log(`  update window (${lang}): ${phase} ${JSON.stringify(real)}`);
    check(`the update window is in ${lang === "he" ? "Hebrew, right to left" : "English"}, in the theme, and finished its check`,
      real.dir === (lang === "he" ? "rtl" : "ltr") && /theme=/.test(real.query || "") && ["none", "error", "available", "downloading", "ready"].includes(phase),
      `${phase} ${real.dir} ${real.query}`);
    await quick(shot(win, `update-${lang}-${phase}.png`), 8000);
    const NOTES = "## Added\n- Updates are checked and downloaded quietly, and installed when you restart or quit.\n- Settings -> General: two switches for them.\n## Fixed\n- The model selector keeps a space after its icon.";
    for (const s of [{ phase: "checking" }, { phase: "none" }, { phase: "available", version: "0.1.6-win.1", notes: NOTES },
      { phase: "downloading", version: "0.1.6-win.1", notes: NOTES, percent: 42, transferred: 62914560, total: 149711181 },
      { phase: "ready", version: "0.1.6-win.1", notes: NOTES }, { phase: "error", reason: "download", detail: "net::ERR_CONNECTION_RESET", version: "0.1.6-win.1" }]) {
      await quick(win.evaluate(`window.freehandUpdateRender(${JSON.stringify({ ...s, current: "0.1.5-win.3" })}); 1`), 3000);
      await sleep(500);
      const fits = await quick(win.evaluate(`document.documentElement.scrollHeight <= innerHeight + 2 && Boolean(document.getElementById("heading").textContent)`), 3000);
      check(`the update window draws "${s.phase}" and it fits (${lang})`, fits === true);
      await quick(shot(win, `update-${lang}-${s.phase}.png`), 8000);
    }
    const longNotes = Array.from({ length: 30 }, (_, i) => `- Release note ${i + 1}`).join("\n");
    const download = { phase: "downloading", version: "0.1.6-win.1", notes: longNotes, percent: 20 };
    const scroll = await quick(win.evaluate(`(() => {
      window.freehandUpdateRender(${JSON.stringify(download)});
      const pane = document.querySelector("#notes-scroll");
      const first = document.querySelector("#notes > p");
      pane.scrollTop = 80;
      const before = pane.scrollTop;
      window.freehandUpdateRender(${JSON.stringify({ ...download, percent: 42 })});
      const css = getComputedStyle(pane, "::-webkit-scrollbar");
      return { before, after: pane.scrollTop, focusable: pane.tabIndex === 0,
        same: first === document.querySelector("#notes > p"), dir: getComputedStyle(pane).direction,
        progress: document.querySelector("#amount").textContent.includes("42%"),
        themed: css.width === "5px" && getComputedStyle(pane, "::-webkit-scrollbar-button").display === "none" };
    })()`), 3000) || {};
    check(`long update notes keep their ${lang === "he" ? "RTL" : "LTR"} scrollbar and reading position during download`,
      scroll.before > 0 && scroll.before === scroll.after && scroll.same && scroll.focusable && scroll.progress && scroll.themed
      && scroll.dir === (lang === "he" ? "rtl" : "ltr"), JSON.stringify(scroll));
    check(`the update window closes with Escape (${lang})`, await escClose(win, /update\.html/));
  };
  await updatesPart("he");

  // Settings -> General -> Startup: both options off by default, never both, kept in state.json; What's new (Help ->
  // What's new) lists every release in two sections, in the page's language, and closes with Esc
  const startupPart = async (lang) => {
    await page.evaluate(`void openSettings("defaults"); 1`);
    await sleep(1500);
    const rows = await page.evaluate(`[...document.querySelectorAll("dialog.settings .startup-setting")].map((r) => [r.querySelector("b").textContent, r.querySelector(".switch").getAttribute("aria-checked")])`);
    check(`Settings -> General has both startup options, off by default (${lang})`, rows.length === 2 && rows.every((r) => r[1] === "false")
      && (lang === "he" ? rows.every((r) => /[\u0590-\u05ff]/.test(r[0])) : /maximized/.test(rows[0][0]) && /full screen/.test(rows[1][0])), JSON.stringify(rows));
    await page.evaluate(`document.querySelector(".startup-setting-slot")?.scrollIntoView({ block: "center" }); 1`);
    await sleep(400);
    await shot(page, lang === "he" ? "hebrew-settings-startup.png" : "settings-startup-en.png");
    const kept = () => { try { return JSON.parse(fs.readFileSync(statePath, "utf8")).startup || null; } catch { return null; } };
    const switches = `document.querySelectorAll("dialog.settings .startup-setting .switch")`;
    const click = async (i) => { await page.evaluate(`${switches}[${i}].click(); 1`); await sleep(700); return page.evaluate(`[...${switches}].map((b) => b.getAttribute("aria-checked"))`); };
    let now = await click(0);
    check(`turning on "maximized" is kept (${lang})`, now.join() === "true,false" && kept() && kept().maximized === true && kept().fullscreen === false, `${now} ${JSON.stringify(kept())}`);
    now = await click(1);
    check(`turning on "full screen" turns "maximized" off (${lang})`, now.join() === "false,true" && kept().fullscreen === true && kept().maximized === false, `${now} ${JSON.stringify(kept())}`);
    now = await click(1);
    check(`and both are off again (${lang})`, now.join() === "false,false" && kept().fullscreen === false && kept().maximized === false, `${now} ${JSON.stringify(kept())}`);
    await page.evaluate(`document.querySelector("dialog.settings")?.close(); 1`);
  };
  await startupPart("he");

  const whatsNewPart = async (lang) => {
    check("the page can open What's new", await page.evaluate("typeof window.freehandDesktop.openWhatsNew") === "function");
    // as if an older version had been the last one seen, so that closing visibly records this one
    try { const kept = JSON.parse(fs.readFileSync(statePath, "utf8")); fs.writeFileSync(statePath, JSON.stringify({ ...kept, whatsNew: { lastSeen: "0.1.5-win.3", showNextLaunch: false } }) + "\n"); } catch { /* the check below says */ }
    await page.evaluate("void window.freehandDesktop.openWhatsNew()");
    const found = await target((t) => /whatsnew\.html/.test(t.url));
    check(`What's new opened (${lang})`, Boolean(found));
    if (!found) return;
    const win = await connect(found.webSocketDebuggerUrl);
    await sleep(1000);
    const facts = await quick(win.evaluate(`({ dir: document.documentElement.dir, lang: document.documentElement.lang, query: location.search,
      heading: document.getElementById("heading").textContent, versions: document.querySelectorAll("#versions button").length,
      sections: document.querySelectorAll("#article section").length, again: document.getElementById("again").checked,
      label: document.getElementById("again-label").textContent, buttons: [...document.querySelectorAll("button")].filter((b) => !b.closest("#versions")).length,
      background: getComputedStyle(document.body).backgroundColor, flat: document.querySelectorAll("#article li").length })`), 5000) || {};
    console.log(`  What's new (${lang}): ${JSON.stringify(facts)}`);
    check(`What's new lists every release with two sections, in ${lang === "he" ? "Hebrew, right to left" : "English"}, its box off, no Close button`,
      facts.versions >= 10 && facts.sections === 2 && facts.again === false && facts.buttons === 0 && /theme=/.test(facts.query || "")
      && facts.dir === (lang === "he" ? "rtl" : "ltr") && (lang === "he" ? /[\u0590-\u05ff]/.test(facts.heading + facts.label) : /Show again on next launch/.test(facts.label)), JSON.stringify(facts));
    await quick(shot(win, `whatsnew-${lang}-all.png`), 8000);
    // a release based on a new upstream version shows the original Freehand's changes as well
    const upstream = await quick(win.evaluate(`(() => { const b = [...document.querySelectorAll("#versions button")].find((x) => x.dataset.version === "0.1.5-win.1"); if (!b) return null;
      b.click(); return new Promise((r) => setTimeout(() => r({ items: document.querySelectorAll("#article section:first-of-type li").length, text: document.querySelector("#article section:first-of-type").innerText.slice(0, 200) }), 300)); })()`), 5000);
    check(`the first release based on a new upstream version lists the original Freehand's changes (${lang})`, upstream && upstream.items >= 2, JSON.stringify(upstream));
    await quick(shot(win, `whatsnew-${lang}-upstream.png`), 8000);
    check(`What's new closes with Escape (${lang})`, await escClose(win, /whatsnew\.html/));
    const seen = (() => { try { return JSON.parse(fs.readFileSync(statePath, "utf8")).whatsNew || null; } catch { return null; } })();
    check(`closing it records the version as seen, without asking for it again (${lang})`, seen && /^\d+\.\d+\.\d+-win\.\d+$/.test(seen.lastSeen) && seen.lastSeen !== "0.1.5-win.3" && seen.showNextLaunch === false, JSON.stringify(seen));
  };
  await whatsNewPart("he");

  // About: its own window, in Hebrew, right to left, in the page's theme; Esc closes it
  const about = async (name, closeWith) => {
    check("the page can open About", await page.evaluate("typeof window.freehandDesktop.openAbout") === "function");
    await page.evaluate("void window.freehandDesktop.openAbout()");
    const found = await target((t) => /about\.html/.test(t.url));
    check(`the About window opened (${name})`, Boolean(found));
    if (!found) return null;
    const win = await connect(found.webSocketDebuggerUrl);
    await sleep(1200);
    const facts = await quick(win.evaluate(`({ dir: document.documentElement.dir, lang: document.documentElement.lang, query: location.search,
      text: document.body.innerText, background: getComputedStyle(document.body).backgroundColor,
      fits: document.documentElement.scrollHeight <= innerHeight + 1, width: innerWidth,
      closeButton: Boolean(document.querySelector("#close, [data-action=close]")),
      lines: [...document.querySelectorAll("#built, #note .sentence, #copyright p")].map((p) => {
        const r = document.createRange(); r.selectNodeContents(p.firstChild || p);
        return new Set([...r.getClientRects()].filter((x) => x.width > 0).map((x) => Math.round(x.top))).size; }) })`), 8000) || {};
    console.log(`  ${name}: ${JSON.stringify(facts).slice(0, 200)}`);
    await quick(shot(win, `${name}.png`), 8000);
    check(`About has no Close button and is wide (${name})`, facts.closeButton === false && facts.width >= 700, `${facts.closeButton} ${facts.width}`);
    // no paragraph wraps for a word or two: each is one line, or the disclaimer two
    // every sentence on a line of its own: none breaks for a word or two
    check(`About's lines do not break for a word or two (${name})`, Array.isArray(facts.lines) && facts.lines.length >= 6
      && facts.lines.every((n) => n === 1), JSON.stringify(facts.lines));
    check(`About closes with ${closeWith}`, await escClose(win, /about\.html/));
    return facts;
  };
  const aboutHe = await about("hebrew-about-window", "Escape");
  if (aboutHe) {
    check("About is in Hebrew, right to left, with the version, the upstream and ADADP AI LTD",
      aboutHe.dir === "rtl" && aboutHe.lang === "he" && /אודות|גרסה/.test(aboutHe.text) && /-win\.\d+/.test(aboutHe.text)
        && /microsoft\/FreeHand v/.test(aboutHe.text) && /ADADP AI LTD/.test(aboutHe.text), JSON.stringify(aboutHe).slice(0, 300));
    check("About opened in the page's dark theme and fits its window", aboutHe.background === "rgb(15, 15, 17)" && aboutHe.fits, `${aboutHe.background} ${aboutHe.fits}`);
  }

  // the two themes the Windows build adds, on the page
  for (const [name, background] of [["cab-parchment", "rgb(238, 229, 213)"], ["omarchy", "rgb(26, 27, 38)"]]) {
    const now = await setTheme(name);
    await sleep(800);
    const bg = await page.evaluate(`getComputedStyle(document.body).backgroundColor`);
    check(`the ${name} theme is on the page`, now === name && bg === background, `${now} ${bg}`);
    await shot(page, `theme-${name}.png`);
    await page.evaluate(`void openSettings("appearance"); 1`);
    await sleep(1200);
    await shot(page, `theme-${name}-settings.png`);
    await page.evaluate(`document.querySelector("dialog.settings")?.close(); 1`);
  }
  // About in English, in CAB Parchment; Esc closes it (there is no Close button)
  await setTheme("cab-parchment");
  await page.evaluate(`localStorage.setItem("freehand.appearance", JSON.stringify({ language: "en", font: "system", size: 14, density: "comfortable" })); void location.reload(); 1`).catch(() => {});
  page.close();
  await sleep(3000);
  page = await connect((await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url))).webSocketDebuggerUrl);
  for (let i = 0; i < 20 && (await page.evaluate("document.documentElement.lang")) !== "en"; i++) await sleep(500);
  await sleep(1500);
  check("back in English, the page reads left to right", await page.evaluate("document.documentElement.dir") === "ltr");
  const aboutEn = await about("about-en", "Escape");
  await modelGap("model-selector-en");
  await updatesPart("en");
  await startupPart("en");
  await whatsNewPart("en");
  if (aboutEn) {
    check("About in English, left to right, in CAB Parchment", aboutEn.dir === "ltr" && /About Freehand|Version/.test(aboutEn.text)
      && /ADADP AI LTD/.test(aboutEn.text) && aboutEn.background === "rgb(238, 229, 213)", `${aboutEn.dir} ${aboutEn.background}`);
  }
  await setTheme("omarchy");
  await sleep(800);
  await shot(page, "theme-omarchy-en.png");
  await setTheme("dark");
  // Hebrew again, for the pictures of the native menu bar that Test-Installer.ps1 takes next
  await page.evaluate(`localStorage.setItem("freehand.appearance", JSON.stringify({ language: "he", font: "system", size: 14, density: "comfortable" })); void location.reload(); 1`).catch(() => {});
  page.close();
  await sleep(3000);
  page = await connect((await target((t) => /^http:\/\/127\.0\.0\.1:\d+\//.test(t.url))).webSocketDebuggerUrl);
  for (let i = 0; i < 20 && (await page.evaluate("document.documentElement.lang")) !== "he"; i++) await sleep(500);
  page.close();
  process.exit(failures ? 1 : 0);
})().catch((error) => { console.error(error.stack || error.message); process.exit(1); });
