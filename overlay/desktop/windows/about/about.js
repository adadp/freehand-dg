// The About window's page: fills in what the main process says (desktop/windows/about.js aboutContent), in the page's
// language, and sends the links back to it. Esc (or the title bar's close button) closes the window.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  const act = (name) => window.freehandAbout.action(name).catch(() => {});
  document.addEventListener("click", (event) => {
    const button = event.target.closest && event.target.closest("[data-action]");
    if (button) act(button.dataset.action);
  });
  document.addEventListener("keydown", (event) => { if (event.key === "Escape") act("close"); });
  window.freehandAbout.load().then((info) => {
    const root = document.documentElement;
    root.lang = info.lang; root.dir = info.dir; root.dataset.dir = info.dir;
    document.title = info.title;
    if (info.icon) { $("icon").src = info.icon; $("icon").hidden = false; }
    $("product").textContent = info.product;
    $("version").textContent = info.version;
    const rows = $("rows");
    rows.replaceChildren();
    for (const [name, value] of info.rows) {
      const dt = document.createElement("dt"), dd = document.createElement("dd");
      dt.textContent = name; dd.textContent = value;
      rows.append(dt, dd);
    }
    $("built").textContent = info.built;
    // a sentence per line, so the notice never ends on a line of its own for a word or two
    $("note").replaceChildren(...info.note.split(/(?<=\.)\s+/).map((sentence) => {
      const line = document.createElement("span"); line.className = "sentence"; line.textContent = sentence; return line;
    }));
    $("copyright").replaceChildren(...info.copyright.map((line) => {
      const p = document.createElement("p"); p.textContent = line; return p;
    }));
    $("repo").textContent = info.links.repo;
    $("repo").title = info.repoUrl;
    $("license").textContent = info.links.license;
    $("third-party").textContent = info.links.thirdParty;
    $("repo").focus({ focusVisible: false });
    // the window takes the height of what it shows (its width is set so that no line breaks for a word or two)
    window.freehandAbout.fit(Math.ceil(document.getElementById("about").getBoundingClientRect().height)).catch(() => {});
  });
})();
