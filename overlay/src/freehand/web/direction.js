// The page's direction before its first paint (the unofficial Windows build, 0.1.5-win.2): Hebrew reads right to left.
// The language is the one Settings -> Appearance kept in this browser; workbench.js sets it again whenever it changes.
(() => {
  "use strict";
  let language = "en";
  try { language = (JSON.parse(localStorage.getItem("freehand.appearance") || "{}") || {}).language || "en"; }
  catch { /* nothing kept yet */ }
  const root = document.documentElement;
  root.lang = language === "zh" ? "zh-CN" : language === "he" ? "he" : "en";
  root.dir = language === "he" ? "rtl" : "ltr";
})();
