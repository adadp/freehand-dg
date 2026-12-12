// How the Windows build's main window starts: the two options of Settings -> General -> Startup (Start Freehand
// maximized, Start Freehand in full screen; both off by default, kept in state.json as `startup`), and the window's
// place from the last time. Full screen wins when both are on (the settings page also turns one off when the other is
// turned on), so a hand-edited state.json cannot ask for both.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";

const MIN_WIDTH = 420, MIN_HEIGHT = 480;                 // the main window's own minimum size (main.js)
const DEFAULT_SIZE = { width: 1280, height: 860 };
const VISIBLE = { width: 120, height: 60 };              // how much of the title bar must still be on a screen

// the two options as saved: off unless true, and never both
function startupSettings(state) {
  const saved = state && state.startup && typeof state.startup === "object" ? state.startup : {};
  const fullscreen = saved.fullscreen === true;
  return { maximized: saved.maximized === true && !fullscreen, fullscreen };
}

// a change from the page: the one turned on turns the other off; full screen wins if both are asked for
function changeStartup(current, changes) {
  const next = { ...startupSettings({ startup: current }) };
  const c = changes && typeof changes === "object" ? changes : {};
  if (typeof c.maximized === "boolean") { next.maximized = c.maximized; if (c.maximized) next.fullscreen = false; }
  if (typeof c.fullscreen === "boolean") { next.fullscreen = c.fullscreen; if (c.fullscreen) next.maximized = false; }
  return startupSettings({ startup: next });
}

const startupMode = (settings) => settings.fullscreen ? "fullscreen" : settings.maximized ? "maximized" : "normal";

const finite = (n) => typeof n === "number" && Number.isFinite(n);

// the saved bounds, made safe: sizes within the screens' work areas and above the window's minimum, and a place only if
// the title bar is still on some screen (a screen may have been unplugged since); otherwise the system places it
function usableBounds(saved, workAreas) {
  const areas = (Array.isArray(workAreas) ? workAreas : []).filter((a) => a && finite(a.width) && finite(a.height));
  const bounds = saved && typeof saved === "object" ? saved : {};
  const biggest = areas.reduce((m, a) => ({ width: Math.max(m.width, a.width), height: Math.max(m.height, a.height) }),
    { width: 0, height: 0 });
  const clamp = (value, fallback, min, max) => {
    const n = finite(value) && value > 0 ? Math.round(value) : fallback;
    return Math.max(min, max > 0 ? Math.min(n, Math.max(min, max)) : n);
  };
  const result = { width: clamp(bounds.width, DEFAULT_SIZE.width, MIN_WIDTH, biggest.width),
    height: clamp(bounds.height, DEFAULT_SIZE.height, MIN_HEIGHT, biggest.height) };
  if (finite(bounds.x) && finite(bounds.y)) {
    const onScreen = areas.length === 0 || areas.some((a) => bounds.x + result.width > a.x + VISIBLE.width
      && bounds.x < a.x + a.width - VISIBLE.width && bounds.y >= a.y - 8 && bounds.y < a.y + a.height - VISIBLE.height);
    if (onScreen) { result.x = Math.round(bounds.x); result.y = Math.round(bounds.y); }
  }
  return result;
}

// what to remember when the window closes: where it is while it is an ordinary window, and where it was before it was
// maximized, minimized or made full screen otherwise, so leaving those puts it back where the person had it
function boundsToRemember({ maximized, fullscreen, minimized, bounds, normalBounds, tracked }) {
  if (maximized || fullscreen || minimized) return tracked || normalBounds || null;
  return bounds || tracked || null;
}

module.exports = { startupSettings, changeStartup, startupMode, usableBounds, boundsToRemember, MIN_WIDTH, MIN_HEIGHT, DEFAULT_SIZE };
