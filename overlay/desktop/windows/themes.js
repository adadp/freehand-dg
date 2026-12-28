// The themes of the unofficial Windows build's own windows (the main window's first colour, the manual viewer, About),
// matching the page's Settings -> Appearance -> Theme: System, Light, Dark, and the two the Windows build adds, CAB
// Parchment and Omarchy (Tokyo Night), whose palettes come from ADADP CAB (src/freehand/web/themes.css says which files).
// A window is given its theme before its first paint: its background colour here, and the rest in the address it loads
// (shared/boot.js reads it), so it never opens light and turns dark a moment later.
"use strict";
const { nativeLocale } = require("./language");

const THEMES = {
  light: { base: "light", background: "#ffffff" },
  dark: { base: "dark", background: "#0f0f11" },
  "cab-parchment": { base: "light", background: "#eee5d5" },
  omarchy: { base: "dark", background: "#1a1b26" },
};

// "system", "", or anything unknown follows the system; the rest are the theme itself.
function themeName(value) {
  return Object.prototype.hasOwnProperty.call(THEMES, value) ? value : "system";
}

function resolveTheme(value, systemDark) {
  const name = themeName(value);
  const chosen = name === "system" ? THEMES[systemDark ? "dark" : "light"] : THEMES[name];
  return { name, base: chosen.base, palette: name === "cab-parchment" || name === "omarchy" ? name : "",
    background: chosen.background, followSystem: name === "system" };
}

// What a window's address carries, for shared/boot.js: the theme, its palette, and the language and direction.
function themeQuery(look, language = "en") {
  const locale = nativeLocale(language);
  return { theme: look.base, palette: look.palette, lang: locale.tag, dir: locale.dir };
}

module.exports = { THEMES, themeName, resolveTheme, themeQuery };
