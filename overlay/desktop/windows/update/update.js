// The update window's page: shows what the updater says (desktop/windows/updater.js) in the page's language and sends
// its buttons back. Esc (or the title bar's close button) closes the window; closing it never stops a download.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
(() => {
  const $ = (id) => document.getElementById(id);
  let words = null, shownNotes, shownVersion, shownNotesVersion;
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

  // Recognize our multilingual release format only when every peer section under
  // "## Changes" has a unique known native-language heading. Keep the shared
  // description, warnings, metadata and any later top-level sections intact.
  // For other formats (or an absent selected language), retain the complete body.
  function relevantNotes(text) {
    const lines = text.split("\n");
    const starts = lines.flatMap((line, i) => /^##[ \t]+Changes[ \t]*$/.test(line) ? [i] : []);
    if (!starts.length) return { lines };
    const fallback = { lines, fallback: true };
    if (starts.length !== 1) return fallback;
    const start = starts[0];
    let end = lines.length;
    for (let i = start + 1; i < lines.length; i++) {
      if (/^#{1,2}[ \t]+/.test(lines[i])) { end = i; break; }
    }
    const sections = [];
    for (let i = start + 1; i < end; i++) {
      // Unknown or fenced Markdown structure is not a safe language boundary.
      if (/^\s*(?:`{3,}|~{3,})/.test(lines[i])) return fallback;
      const heading = /^###[ \t]+(.+?)\s*$/.exec(lines[i]);
      if (!heading) continue;
      if (!words.notesLanguages.includes(heading[1]) || sections.some(section => section.name === heading[1])) return fallback;
      sections.push({ name: heading[1], start: i });
    }
    const selected = sections.findIndex(section => section.name === words.notesLanguage);
    if (selected < 0) return fallback;
    const selectedStart = sections[selected].start;
    const selectedEnd = sections[selected + 1]?.start ?? end;
    if (!lines.slice(selectedStart + 1, selectedEnd).some(line => line.trim())) return fallback;
    return { lines: [...lines.slice(0, sections[0].start),
      ...lines.slice(selectedStart, selectedEnd), ...lines.slice(end)] };
  }

  // Render recognized Markdown structure as inert text. Do not interpret any
  // remote HTML, create links or images, or assign untrusted strings to innerHTML.
  // Strip markup tokens without removing their textual contents (including unsafe
  // tags, whose contents remain plain text). Keep literal comparisons/identifiers.
  function notesLines(text) {
    const plain = t => t.replace(/!?\[([^\[\]\n]*)\]\([^()\n]*\)/g, "$1")
      .replace(/<\/?[a-z][a-z0-9:-]*(?:[ \t][^<>]*)?\/?>/gi, "")
      .replace(/\*\*([^*]+)\*\*|__([^_]+)__|`([^`]+)`/g, (_, a, b, c) => a ?? b ?? c)
      .replace(/&(?:amp|lt|gt|quot|apos|#39);/g, entity => ({
        "&amp;": "&", "&lt;": "<", "&gt;": ">", "&quot;": '"', "&apos;": "'", "&#39;": "'",
      })[entity]);
    const out = [], directions = [];
    const relevant = relevantNotes(text);
    if (relevant.fallback) {
      const p = document.createElement("p");
      p.className = "note";
      p.dir = words.dir;
      p.textContent = words.notesComplete;
      out.push(p);
    }
    for (let line of relevant.lines) {
      line = line.trim();
      if (!line) continue;
      const wrapper = /^<div\s+dir=["'](rtl|ltr|auto)["']\s*>$/i.exec(line);
      if (wrapper) { directions.push(wrapper[1].toLowerCase()); continue; }
      if (/^<\/div\s*>$/i.test(line)) { directions.pop(); continue; }
      let kind = "", m;
      if ((m = /^>\s*\[!(NOTE|TIP|IMPORTANT|WARNING|CAUTION)\]\s*$/i.exec(line))) {
        kind = "alert-head"; line = m[1].toUpperCase();
      } else if ((m = /^>+\s*(.*)$/.exec(line))) {
        kind = "quote"; line = m[1];
      } else if ((m = /^#{1,6}\s+(.*)$/.exec(line))) {
        kind = "head"; line = m[1].replace(/\s+#+\s*$/, "");
      } else if ((m = /^[-*+]\s+(.*)$/.exec(line))) {
        kind = "item"; line = "• " + m[1];
      }
      const content = plain(line).trim();
      if (!content) continue;
      const p = document.createElement("p");
      p.className = kind;
      p.dir = directions.at(-1) || "auto";
      p.textContent = content;
      out.push(p);
    }
    return out;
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
    const hasNotes = Boolean(s.version) && s.version !== s.current && ["available", "downloading", "ready"].includes(phase);
    // Installed version and target are distinct labels even when downloading or ready.
    const installed = Boolean(s.current) && ["downloading", "ready", "installing"].includes(phase);
    $("installed-version").textContent = installed ? fill(words.availableDetail, { v: s.current }) : "";
    show("installed-version", installed);
    show("notes-box", hasNotes);
    // Do not render text from a different release; a missing or over-limit
    // description leaves the target's release-notes button available.
    const boundNotes = s.notesVersion === s.version ? s.notes : "";
    if (!hasNotes) {
      $("notes").replaceChildren();
      shownNotes = shownVersion = shownNotesVersion = undefined;
    }
    if (hasNotes && (s.notes !== shownNotes || s.version !== shownVersion || s.notesVersion !== shownNotesVersion)) {
      $("notes-title").textContent = words.notes + " · " + fill("{v}", { v: s.version });
      const lines = typeof boundNotes === "string" && boundNotes ? notesLines(boundNotes) : [];
      if (!lines.length) {
        const p = document.createElement("p");
        p.textContent = boundNotes === null ? words.notesTooLarge : words.notesMissing;
        lines.push(p);
      }
      $("notes").replaceChildren(...lines);
      $("notes-scroll").scrollTop = 0;
      shownNotes = s.notes;
      shownVersion = s.version;
      shownNotesVersion = s.notesVersion;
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
