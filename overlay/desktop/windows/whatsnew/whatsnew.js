// The What's new window's page: the releases since the version the person came from (or all of them, from Help), each
// with two sections, the original Freehand DG's changes and this Windows build's. Esc or the title bar's close button closes
// the window; the main process then remembers that the notes were seen and the "Show again on next launch" box
// (desktop/windows/whatsnew.js). Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  let words = null, view = null, selected = "";
  const SPARK = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3l1.9 5.1L19 10l-5.1 1.9L12 17l-1.9-5.1L5 10l5.1-1.9z"/><path d="M19 15l.7 1.8 1.8.7-1.8.7L19 20l-.7-1.8-1.8-.7 1.8-.7z"/></svg>';
  const fill = (text, values) => text.replace(/\{(\w)\}/g, (_, k) => {
    const v = values[k] == null ? "" : String(values[k]);
    return words.dir === "rtl" ? `\u2066${v}\u2069` : v;
  });
  const node = (tag, className, text) => {
    const e = document.createElement(tag);
    if (className) e.className = className;
    if (text != null) e.textContent = text;
    return e;
  };
  const list = (items) => {
    const ul = node("ul");
    for (const item of items) {
      const li = node("li");
      const text = node("span", "text", item.text);
      if (item.lang) { text.lang = item.lang; text.dir = "ltr"; }
      li.append(node("span", `kind ${item.kind}`, words[item.kind] || item.kind), text);
      ul.append(li);
    }
    return ul;
  };

  function drawArticle() {
    const release = view.releases.find((r) => r.version === selected);
    const article = $("article");
    if (!release) { article.replaceChildren(node("p", "detail", words.unavailable)); return; }
    const title = node("h2", "", `Freehand DG ${release.version}`);
    const up = node("section"), port = node("section");
    up.append(node("h3", "", words.upstream));
    if (release.upstream.isNew) {
      up.append(node("p", "sub", fill(words.upstreamNew, { v: release.upstream.base, d: release.upstream.date })), list(release.upstream.items));
    } else up.append(node("p", "sub", fill(words.upstreamNone, { v: release.base })));
    port.append(node("h3", "", words.port));
    if (release.port.length) port.append(list(release.port)); else port.append(node("p", "sub", words.portNone));
    article.replaceChildren(title, node("p", "date", release.date), up, port);
    article.scrollTop = 0;
  }

  function drawVersions() {
    const nav = $("versions");
    nav.hidden = view.releases.length < 2;
    $("body").classList.toggle("single", nav.hidden);
    nav.replaceChildren(...view.releases.map((r) => {
      const b = node("button");
      b.type = "button"; b.setAttribute("aria-pressed", String(r.version === selected)); b.dataset.version = r.version;
      b.insertAdjacentHTML("afterbegin", SPARK);
      const label = node("span"); label.append(node("b", "", `v${r.version}`), node("small", "", r.date));
      b.append(label);
      b.addEventListener("click", () => { selected = r.version; drawVersions(); drawArticle(); });
      return b;
    }));
  }

  function render() {
    $("heading").textContent = words.title;
    $("subtitle").textContent = words.subtitleAll;
    $("versions").setAttribute("aria-label", words.versions);
    $("again-label").textContent = words.showAgain;
    $("anytime").textContent = words.anytime;
    selected = view.releases[0] ? view.releases[0].version : "";
    drawVersions(); drawArticle();
  }
  window.freehandWhatsNewRender = (next) => { if (words && next) { view = next; render(); } };   // the smoke test draws with it

  document.addEventListener("keydown", (event) => { if (event.key === "Escape") window.freehandWhatsNew.close().catch(() => window.close()); });
  $("again").addEventListener("change", (event) => window.freehandWhatsNew.again(event.target.checked).catch(() => {}));
  window.freehandWhatsNew.load().then((info) => {
    words = info.words; view = info.view || { mode: "all", releases: [] };
    const root = document.documentElement;
    root.lang = words.lang; root.dir = words.dir; root.dataset.dir = words.dir;
    document.title = words.windowTitle;
    if (info.icon) { $("icon").src = info.icon; $("icon").hidden = false; }
    render();
    requestAnimationFrame(() => requestAnimationFrame(() => window.freehandWhatsNew.ready().catch(() => {})));
  });
})();
