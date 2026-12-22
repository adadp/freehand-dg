// The unofficial Windows build: a small notice above the sidebar's footer when an update needs the person — one that
// is ready ("Restart to update"), or, with automatic downloads off, one that can be downloaded. Nothing shows while
// the app checks or downloads on its own. The desktop shell says what the updater is doing (desktop/windows/updater.js);
// clicking the notice's text opens the update window. Nothing here runs in a browser.
"use strict";
(() => {
  const desktop = window.freehandDesktop;
  if (!desktop || !desktop.onUpdateState) return;
  const tr = (en) => document.documentElement.lang === "he" ? window.freehandI18n?.translate(en, "he") || en : en;
  let last = null, hidden = "", asked = false, box = null;

  function make(tag, cls = "", text = "") {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text) node.textContent = text;
    return node;
  }

  function draw() {
    const s = last;
    const foot = document.querySelector("#side .side-foot");
    if (!foot) return;
    const key = s ? `${s.phase}:${s.version || ""}` : "";
    let title = "", action = null, label = "", progress = null;
    if (s && s.phase === "ready") { title = tr("Update ready"); label = tr("Restart to update"); action = () => desktop.restartToUpdate(); }
    else if (s && s.phase === "available" && !s.settings?.autoDownload) {
      title = tr("Update available"); label = tr("Download");
      action = () => { asked = true; desktop.downloadUpdate(); };
    } else if (s && s.phase === "downloading" && asked) { title = tr("Downloading update…"); progress = Math.max(2, s.percent || 0); }
    if (!title || hidden === key) { if (box) box.remove(); box = null; return; }
    if (!box) { box = make("div", "update-notice"); box.setAttribute("role", "status"); }
    const text = make("button", "update-text");
    text.type = "button";
    text.append(make("b", "", title), make("span", "update-version", `Freehand DG ${s.version || ""}`));
    text.addEventListener("click", () => desktop.openUpdates());
    const parts = [text];
    if (action) {
      const go = make("button", "update-go", label);
      go.type = "button";
      go.addEventListener("click", action);
      parts.push(go);
    }
    if (progress !== null) {
      const bar = make("div", "update-bar"), fill = make("span");
      fill.style.width = `${progress}%`;
      bar.append(fill);
      parts.push(bar);
    }
    const close = make("button", "update-hide", "×");
    close.type = "button";
    close.setAttribute("aria-label", tr("Hide until the next update"));
    close.title = tr("Hide until the next update");
    close.addEventListener("click", () => { hidden = key; draw(); });
    parts.push(close);
    box.replaceChildren(...parts);
    if (!box.isConnected) foot.before(box);
  }

  function show(state) {
    if (!state || typeof state !== "object") return;
    if (state.phase !== "downloading" && state.phase !== "available") asked = state.phase === "error" ? false : asked;
    last = state;
    draw();
  }
  window.freehandUpdateNotice = { show };                  // the smoke test draws each state with it
  desktop.onUpdateState(show);
  desktop.updateState?.().then(show).catch(() => {});
  new MutationObserver(draw).observe(document.documentElement, { attributes: true, attributeFilter: ["lang"] });
})();
