// Small pure helpers of the manual viewer, also loaded by the Node tests.
"use strict";
(function (root, factory) {
  if (typeof module === "object" && module.exports) module.exports = factory();
  else root.manualLib = factory();
})(typeof self !== "undefined" ? self : this, function () {
  // GitHub's heading ids, so the Contents list's own links (#1-what-freehand-is) work: lower case, punctuation
  // dropped, spaces to hyphens, a repeated heading gets -1, -2.
  function slug(text) {
    return String(text).trim().toLowerCase().replace(/[^\p{L}\p{N}\s_-]/gu, "").replace(/\s/g, "-");
  }
  function slugger() {
    const seen = new Map();
    return (text) => {
      const base = slug(text) || "section";
      const n = seen.get(base) || 0;
      seen.set(base, n + 1);
      return n ? `${base}-${n}` : base;
    };
  }
  // How a link inside the document is handled: "anchor" (scroll there), "external" (default browser), or "none".
  function linkKind(href) {
    if (typeof href !== "string" || !href) return "none";
    if (href[0] === "#") return "anchor";
    return /^(https?:|mailto:)/i.test(href) ? "external" : "none";
  }
  return { slug, slugger, linkKind };
});
