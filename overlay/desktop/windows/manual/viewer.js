// The manual viewer: Markdown -> HTML -> sanitized HTML, then Mermaid diagrams, all from files bundled with the app.
// The pipeline (marked, then DOMPurify, then Mermaid with securityLevel "strict", with each mermaid code block swapped for a
// diagram node) follows the Markdown viewer in saharben/adadp-kanban-roadmap (public/app.js).
// Copyright (c) 2026 ADADP AI LTD, MIT License. Nothing is loaded from the network: the three libraries are in ./vendor.
"use strict";
(() => {
  const doc = document.getElementById("doc");
  const tocList = document.getElementById("toc-list");
  const lib = window.manualLib;
  let payload = null;
  // the viewer's own few words, in the manual's language
  const WORDS = { he: { contents: "תוכן העניינים", loading: "טוען את המדריך…", diagram: "לא ניתן היה לצייר את התרשים הזה.",
    missing: "קובץ המדריך חסר בהתקנה הזאת. התקינו מחדש את Freehand DG, או קראו את docs/FREEHAND-MANUAL.he.md במאגר.",
    failed: "לא ניתן היה לפתוח את המדריך: ", title: "המדריך של Freehand DG" } };
  const word = (key, english) => (payload && payload.rtl && WORDS.he[key]) || english;
  let sources = [];                                  // the Mermaid text of each diagram, to draw it again after a theme change
  let drawing = 0;

  const dark = () => payload && (payload.followSystem ? matchMedia("(prefers-color-scheme: dark)").matches
    : payload.theme === "dark");

  // Mermaid's own light and dark themes, or, for CAB Parchment and Omarchy, its "base" theme in their colours
  // (../shared/palette.css), so a diagram looks like the page around it
  function diagramTheme() {
    if (!(payload && payload.palette)) return { theme: dark() ? "dark" : "default" };
    const css = getComputedStyle(document.documentElement), v = (name) => css.getPropertyValue(name).trim();
    return { theme: "base", themeVariables: { darkMode: dark(), background: v("--bg"), fontFamily: "Segoe UI, system-ui, sans-serif",
      primaryColor: v("--soft"), primaryTextColor: v("--fg"), primaryBorderColor: v("--accent"),
      secondaryColor: v("--toc-bg"), secondaryTextColor: v("--fg"), secondaryBorderColor: v("--accent-2"),
      tertiaryColor: v("--code-bg"), tertiaryTextColor: v("--fg"), tertiaryBorderColor: v("--line"),
      lineColor: v("--muted"), textColor: v("--fg"), mainBkg: v("--soft"), nodeBorder: v("--accent"),
      clusterBkg: v("--toc-bg"), clusterBorder: v("--line"), titleColor: v("--fg"), edgeLabelBackground: v("--bg"),
      actorBkg: v("--soft"), actorBorder: v("--accent"), actorTextColor: v("--fg"), actorLineColor: v("--muted"),
      signalColor: v("--fg"), signalTextColor: v("--fg"), labelBoxBkgColor: v("--soft"), labelBoxBorderColor: v("--line"),
      labelTextColor: v("--fg"), loopTextColor: v("--fg"), noteBkgColor: v("--code-bg"), noteTextColor: v("--fg"),
      noteBorderColor: v("--accent-2") } };
  }

  function sanitize(html) {
    // no scripts, no event handlers, no frames or forms: DOMPurify's default profile for HTML; links keep their href only
    return DOMPurify.sanitize(html, { USE_PROFILES: { html: true }, FORBID_TAGS: ["style", "form", "input", "button"],
      FORBID_ATTR: ["style"] });
  }

  async function drawDiagrams() {
    const run = ++drawing;
    mermaid.initialize({ startOnLoad: false, securityLevel: "strict", ...diagramTheme(),
      fontFamily: "Segoe UI, system-ui, sans-serif" });
    const nodes = [...doc.querySelectorAll("div.mermaid")];
    nodes.forEach((node, i) => { node.removeAttribute("data-processed"); node.textContent = sources[i]; });
    try { await mermaid.run({ nodes }); } catch (error) {
      if (run !== drawing) return;
      for (const node of nodes) if (!node.querySelector("svg")) {
        node.className = "diagram-error";
        node.textContent = word("diagram", "This diagram could not be drawn.");
      }
    }
  }

  function buildToc() {
    tocList.replaceChildren();
    for (const heading of doc.querySelectorAll("h2, h3")) {
      const link = document.createElement("a");
      link.href = "#" + heading.id;
      link.textContent = heading.textContent;
      link.className = heading.tagName === "H3" ? "sub" : "";
      tocList.append(link);
    }
  }

  async function render() {
    const raw = payload.markdown;
    if (raw === null) {
      const missing = document.createElement("p");
      missing.className = "status";
      missing.textContent = word("missing", "The manual file is missing from this installation. Reinstall Freehand DG, or read "
        + "docs/FREEHAND-MANUAL.md in the repository.");
      doc.replaceChildren(missing);
      return;
    }
    // the Hebrew manual reads right to left in this window only; code and diagrams stay left to right (viewer.css)
    document.documentElement.lang = payload.rtl ? "he" : "en";
    for (const node of [doc, document.getElementById("toc")]) node.dir = payload.rtl ? "rtl" : "ltr";
    document.documentElement.dataset.dir = payload.rtl ? "rtl" : "ltr";
    document.documentElement.dir = payload.rtl ? "rtl" : "ltr";
    document.querySelector(".toc-title").textContent = word("contents", "Contents");
    marked.setOptions({ async: false, breaks: false, gfm: true });
    doc.innerHTML = sanitize(marked.parse(raw.replace(/^[\u200B\u200C\u200D\u200E\u200F\uFEFF]/, "")));
    const next = lib.slugger();
    for (const heading of doc.querySelectorAll("h1, h2, h3, h4, h5, h6")) heading.id = next(heading.textContent);
    sources = [];
    for (const code of doc.querySelectorAll("pre > code.language-mermaid")) {
      const diagram = document.createElement("div");
      diagram.className = "mermaid";
      sources.push(code.textContent);
      code.closest("pre").replaceWith(diagram);
    }
    for (const table of doc.querySelectorAll("table")) {
      const wrap = document.createElement("div");
      wrap.className = "table-wrap";
      table.replaceWith(wrap);
      wrap.append(table);
    }
    buildToc();
    await drawDiagrams();
    document.title = doc.querySelector("h1")?.textContent || word("title", "Freehand DG Manual");
  }

  function applyTheme() {
    const root = document.documentElement;
    root.dataset.theme = dark() ? "dark" : "light";
    if (payload && payload.palette) root.dataset.palette = payload.palette;
    else delete root.dataset.palette;
  }

  // links: #anchors scroll inside the page, web links go to the default browser, anything else does nothing
  document.addEventListener("click", (event) => {
    const link = event.target.closest && event.target.closest("a[href]");
    if (!link) return;
    event.preventDefault();
    const href = link.getAttribute("href");
    const kind = lib.linkKind(href);
    if (kind === "anchor") {
      const id = decodeURIComponent(href.slice(1));
      const target = id && document.getElementById(id);
      if (target) { target.scrollIntoView({ block: "start" }); history.replaceState(null, "", "#" + encodeURIComponent(id)); }
    } else if (kind === "external") window.freehandManual.openExternal(link.href);
  });

  matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => {
    if (payload && payload.followSystem) { applyTheme(); drawDiagrams(); }
  });

  window.freehandManual.load().then((value) => { payload = value; applyTheme(); return render(); }).catch((error) => {
    doc.innerHTML = "";
    const message = document.createElement("p");
    message.className = "status";
    message.textContent = word("failed", "The manual could not be opened: ") + error.message;
    doc.append(message);
  });
})();
