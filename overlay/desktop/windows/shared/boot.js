// Runs in the <head> of the Windows build's own windows (the manual viewer, About), before anything is drawn: the
// theme, its palette, the language and the direction the window was opened with (desktop/windows/themes.js).
"use strict";
(() => {
  const query = new URLSearchParams(location.search), root = document.documentElement;
  const theme = query.get("theme"), palette = query.get("palette");
  if (theme === "light" || theme === "dark") root.dataset.theme = theme;
  if (palette === "cab-parchment" || palette === "omarchy") root.dataset.palette = palette;
  const language = query.get("lang");
  if (language && /^[a-z]{2}(?:-[A-Z]{2})?$/.test(language)) root.lang = language;
  if (query.get("dir") === "rtl") { root.dir = "rtl"; root.dataset.dir = "rtl"; }
})();
