// The update window's page: shows what the updater says (desktop/windows/updater.js) in the page's language and sends
// its buttons back. Esc (or the title bar's close button) closes the window; closing it never stops a download.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  let words = null, shownNotes, shownVersion;
  const act = (name) => window.freehandUpdate.action(name).catch(() => {});
  document.addEventListener("keydown", (event) => { if (event.key === "Escape") act("close"); });
  // a version or an amount inside a right-to-left sentence keeps its own order
  const fill = (text, values) => text.replace(/\{(\w)\}/g, (_, k) => {
    const v = values[k] == null ? "" : String(values[k]);
    return words.dir === "rtl" ? `\u2066${v}\u2069` : v;
  });
  const size = (n) => n >= 1048576 ? `${(n / 1048576).toFixed(1)} MB` : `${Math.max(0, Math.round(n / 1024))} KB`;
  const button = (key, action, kind = "") => {
    const b = document.createElement("button");
    b.type = "button"; b.textContent = words[key]; b.dataset.action = action; if (kind) b.className = kind;
    b.addEventListener("click", () => act(action));
    return b;
  };

  // a release's Markdown notes as plain lines: headings in bold, list items with a bullet, links as their text
  function notesLines(text) {
    return String(text).split("\n").map((line) => line.trim()).filter(Boolean).slice(0, 80).map((line) => {
      const p = document.createElement("p");
      const plain = (t) => t.replace(/!?\[([^\]]*)\]\([^)]*\)/g, "$1").replace(/\*\*|__|`/g, "");
      let m;
      if ((m = line.match(/^#{1,6}\s+(.*)$/))) { p.className = "head"; p.textContent = plain(m[1]); }
      else if ((m = line.match(/^[-*+]\s+(.*)$/))) { p.className = "item"; p.textContent = `• ${plain(m[1])}`; }
      else p.textContent = plain(line);
      return p;
    });
  }

  function render(s) {
    if (!words || !s) return;
    const phase = s.phase === "idle" ? "checking" : s.phase;
    $("update").dataset.phase = phase;
    const show = (id, on) => { $(id).hidden = !on; };
    let heading = "", detail = "", note = "", buttons = [];
    show("progress", false); show("spinner", false); show("error-detail", false);
    if (phase === "checking") {
      heading = words.checking; detail = words.checkingDetail; show("spinner", true);
    } else if (phase === "none") {
      heading = words.none; detail = fill(words.noneDetail, { v: s.current });
    } else if (phase === "available") {
      heading = fill(words.available, { v: s.version }); detail = fill(words.availableDetail, { v: s.current });
      buttons = [button("releaseNotes", "notes", "link"), button("later", "later"), button("download", "download", "primary")];
    } else if (phase === "downloading") {
      heading = fill(words.downloading, { v: s.version });
      show("progress", true);
      $("bar").style.width = `${Math.max(2, s.percent || 0)}%`;
      const pct = fill("{p}", { p: `${s.percent || 0}%` });
      $("amount").textContent = s.total ? `${pct} · ${fill(words.progress, { a: size(s.transferred || 0), b: size(s.total) })}` : pct;
      buttons = [button("releaseNotes", "notes", "link")];
    } else if (phase === "ready") {
      heading = words.ready; detail = fill(words.readyDetail, { v: s.version });
      if (s.busy) note = words.busy; else if (s.failedToStart) note = words.failedToStart;
      buttons = [button("releaseNotes", "notes", "link"), button("later", "later"), button("restart", "restart", "primary")];
    } else if (phase === "installing") {
      heading = words.installing; detail = words.installingDetail; show("spinner", true);
    } else {
      heading = words.error; detail = s.reason === "download" ? words.errorDownload : words.errorCheck;
      if (s.detail) { $("error-detail").textContent = s.detail; show("error-detail", true); }
      buttons = [button("openDownload", "open-download", "link"), button("retry", s.reason === "download" ? "download" : "check", "primary")];
    }
    const hasNotes = Boolean(s.notes) && ["available", "downloading", "ready"].includes(phase);
    show("notes-box", hasNotes);
    // Progress events carry the same notes. Keep their DOM and scroll position while reading.
    if (hasNotes && (s.notes !== shownNotes || s.version !== shownVersion)) {
      $("notes").replaceChildren(...notesLines(s.notes));
      $("notes-scroll").scrollTop = 0;
      shownNotes = s.notes;
      shownVersion = s.version;
    }
    $("heading").textContent = heading;
    $("detail").textContent = detail; show("detail", Boolean(detail));
    $("note").textContent = note; show("note", Boolean(note));
    $("buttons").replaceChildren(...buttons);
    // the window takes the height of what this state shows
    window.freehandUpdate.fit(Math.ceil($("update").getBoundingClientRect().height)).catch(() => {});
    const primary = $("buttons").querySelector(".primary");
    if (primary && document.activeElement?.tagName !== "BUTTON") primary.focus({ focusVisible: false });
  }
  window.freehandUpdateRender = render;                   // the smoke test draws each state with it

  window.freehandUpdate.onState(render);
  window.freehandUpdate.load().then((info) => {
    words = info.words;
    const root = document.documentElement;
    root.lang = words.lang; root.dir = words.dir; root.dataset.dir = words.dir;
    document.title = words.title;
    $("notes-title").textContent = words.notes;
    if (info.icon) { $("icon").src = info.icon; $("icon").hidden = false; }
    render(info.state);
  });
})();
