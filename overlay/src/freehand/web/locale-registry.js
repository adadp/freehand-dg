// SPDX-FileCopyrightText: 2026 ADADP AI LTD (ADADP original localization contributions; upstream and third-party rights retained)
// SPDX-License-Identifier: MIT
// Shared locale contract. The desktop copy is byte-checked against the renderer copy.
// Twenty production locale identifiers; admission requires complete catalogs.
(function (factory) {
  "use strict";
  const registry = factory();
  if (typeof module === "object" && module.exports) module.exports = registry;
  else window.freehandLocales = registry;
})(function () {
  "use strict";
  const entries = Object.freeze([
    { id: "en", tag: "en", name: "English", englishName: "English", dir: "ltr", enabled: true },
    { id: "zh", tag: "zh-CN", name: "\u7b80\u4f53\u4e2d\u6587", englishName: "Simplified Chinese", dir: "ltr", enabled: true, aliases: ["zh-Hans", "zh-CN"] },
    { id: "he", tag: "he", name: "\u05e2\u05d1\u05e8\u05d9\u05ea", englishName: "Hebrew", dir: "rtl", enabled: true },
    { id: "fr", tag: "fr", name: "Fran\u00e7ais", englishName: "French", dir: "ltr", enabled: true },
    { id: "de", tag: "de", name: "Deutsch", englishName: "German", dir: "ltr", enabled: true },
    { id: "it", tag: "it", name: "Italiano", englishName: "Italian", dir: "ltr", enabled: true },
    { id: "ja", tag: "ja", name: "\u65e5\u672c\u8a9e", englishName: "Japanese", dir: "ltr", enabled: true },
    { id: "ru", tag: "ru", name: "\u0420\u0443\u0441\u0441\u043a\u0438\u0439", englishName: "Russian", dir: "ltr", enabled: true },
    { id: "es", tag: "es", name: "Espa\u00f1ol", englishName: "Spanish", dir: "ltr", enabled: true },
    { id: "ko", tag: "ko", name: "한국어", englishName: "Korean", dir: "ltr", enabled: true },
    { id: "pt", tag: "pt-BR", name: "Português", englishName: "Portuguese", dir: "ltr", enabled: true },
    { id: "pl", tag: "pl", name: "Polski", englishName: "Polish", dir: "ltr", enabled: true },
    { id: "nl", tag: "nl", name: "Nederlands", englishName: "Dutch", dir: "ltr", enabled: true },
    { id: "zh-TW", tag: "zh-TW", name: "繁體中文", englishName: "Traditional Chinese", dir: "ltr", enabled: true, aliases: ["zh-Hant", "zh-HK", "zh-MO"] },
    { id: "id", tag: "id", name: "Bahasa Indonesia", englishName: "Indonesian", dir: "ltr", enabled: true },
    { id: "tr", tag: "tr", name: "Türkçe", englishName: "Turkish", dir: "ltr", enabled: true },
    { id: "uk", tag: "uk", name: "Українська", englishName: "Ukrainian", dir: "ltr", enabled: true },
    { id: "vi", tag: "vi", name: "Tiếng Việt", englishName: "Vietnamese", dir: "ltr", enabled: true },
    { id: "ar", tag: "ar", name: "\u0627\u0644\u0639\u0631\u0628\u064a\u0629", englishName: "Arabic", dir: "rtl", enabled: true },
    { id: "hi", tag: "hi", name: "\u0939\u093f\u0928\u094d\u0926\u0940", englishName: "Hindi", dir: "ltr", enabled: true },
  ].map((entry) => Object.freeze({ ...entry, aliases: Object.freeze(entry.aliases || []) })));
  const enabled = Object.freeze(entries.filter((entry) => entry.enabled));
  function find(value) {
    if (typeof value !== "string") return null;
    const key = value.toLowerCase();
    return enabled.find((entry) => [entry.id, entry.tag, ...entry.aliases].some((name) => name.toLowerCase() === key)) || null;
  }
  const resolve = (value) => find(value) || entries[0];
  function apply(root, value) {
    const locale = resolve(value);
    root.lang = locale.tag;
    root.dir = locale.dir;
    return locale;
  }
  const choices = () => enabled.map(({ id, name, englishName }) => [id, name === englishName ? name : name + " \u00b7 " + englishName]);
  return Object.freeze({ entries, enabled, find, resolve, apply, choices });
});
