// SPDX-FileCopyrightText: 2026 ADADP AI LTD
"use strict";

const assert = require("node:assert/strict");
const { EventEmitter } = require("node:events");
const { test } = require("node:test");
const { registerContextMenus } = require("../desktop/windows/contextmenu");
const lang = require("../desktop/windows/language");

function fixture() {
  const app = new EventEmitter();
  const contents = new EventEmitter();
  const actions = [];
  let full = false, destroyed = false, menu, popup;
  const win = {
    webContents: contents, isDestroyed: () => destroyed, isFullScreenable: () => true,
    isFullScreen: () => full, setFullScreen: (value) => { full = value; },
  };
  contents.isDestroyed = () => destroyed;
  for (const name of ["cut", "copy", "paste", "selectAll"]) contents[name] = () => actions.push(name);
  registerContextMenus(app, {
    buildFromTemplate: (items) => { menu = items; return { popup: (options) => { popup = options; } }; },
  });
  app.emit("browser-window-created", {}, win);
  return {
    win, actions, destroy: () => { destroyed = true; },
    invoke(isEditable, editFlags = {}) {
      contents.emit("context-menu", {}, { isEditable, editFlags, x: 15, y: 30 });
      assert.deepEqual(popup, { window: win, x: 15, y: 30 });
      return menu;
    },
    key(input) {
      let stopped = false;
      contents.emit("before-input-event", { preventDefault: () => { stopped = true; } },
        { type: "keyDown", key: "F11", ...input });
      return stopped;
    },
  };
}

test("reading surface offers copy and select all, not editing actions", () => {
  const w = fixture();
  const items = w.invoke(false, { canSelectAll: true });
  assert.deepEqual(items.map((i) => i.label ?? i.type), ["Copy", "Select All", "separator", "Enter Full Screen"]);
  assert.deepEqual(items.slice(0, 2).map((i) => i.enabled), [false, true]);
  w.invoke(false, { canCopy: true })[0].click();
  items[1].click();
  assert.deepEqual(w.actions, ["copy", "selectAll"]);
});

test("edit actions follow Chromium flags and are handled by the originating webContents", () => {
  const w = fixture();
  const items = w.invoke(true, { canCut: true, canCopy: true, canPaste: false, canSelectAll: true });
  assert.deepEqual(items.slice(0, 4).map((i) => i.label), ["Cut", "Copy", "Paste", "Select All"]);
  assert.deepEqual(items.slice(0, 4).map((i) => i.enabled), [true, true, false, true]);
  items[0].click();
  w.invoke(true, { canPaste: true })[2].click();
  w.destroy();
  items[1].click();
  assert.deepEqual(w.actions, ["cut", "paste"]);
});

test("full screen toggles only this window, including keyboard exit; fixed dialogs stay fixed", () => {
  const w = fixture();
  const dialog = fixture();
  dialog.win.isFullScreenable = () => false;
  assert.equal(dialog.invoke(false).length, 2);
  assert.equal(dialog.key(), false);
  w.invoke(false).at(-1).click();
  assert.equal(w.invoke(false).at(-1).label, "Exit Full Screen");
  assert.equal(w.key({ control: true }), false);
  assert.equal(w.key({ isAutoRepeat: true }), true);
  assert.equal(w.win.isFullScreen(), true);
  assert.equal(dialog.win.isFullScreen(), false);
  assert.equal(w.key(), true);
  assert.equal(w.win.isFullScreen(), false);
});

test("context menu follows the current desktop language", () => {
  const w = fixture();
  lang.set("he");
  try {
    const items = w.invoke(true);
    assert.equal(items[0].label, "גזירה");
    assert.equal(items.at(-1).label, "כניסה למסך מלא");
    items.at(-1).click();
    assert.equal(w.invoke(true).at(-1).label, "יציאה ממסך מלא");
  } finally {
    lang.set("en");
  }
});
