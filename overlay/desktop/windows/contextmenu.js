// Windows desktop fallback for surfaces that do not already have a Freehand context menu.
"use strict";

const { t } = require("./language");

function registerContextMenus(app, Menu) {
  app.on("browser-window-created", (_event, win) => {
    const contents = win.webContents;
    const canToggle = () => !win.isDestroyed() && (win.isFullScreen() || win.isFullScreenable());
    const toggle = () => { if (canToggle()) win.setFullScreen(!win.isFullScreen()); };

    // Utility windows without an application menu still need the same shortcut.
    contents.on("before-input-event", (event, input) => {
      if (input.type !== "keyDown" || input.key !== "F11" || input.control ||
          input.alt || input.shift || input.meta || !canToggle()) return;
      event.preventDefault();
      if (!input.isAutoRepeat) toggle();
    });

    // Chromium only requests its default menu if the page didn't cancel the DOM contextmenu event.
    // Keep Freehand's existing project, session and file menus in charge of their own rows.
    contents.on("context-menu", (_event, { isEditable, editFlags, x, y }) => {
      const action = (command, label, accelerator, enabled) => ({
        label: t(label), accelerator, enabled: Boolean(enabled), registerAccelerator: false,
        click: () => { if (!contents.isDestroyed()) contents[command](); },
      });
      const items = [
        ...(isEditable ? [action("cut", "Cut", "Ctrl+X", editFlags.canCut)] : []),
        action("copy", "Copy", "Ctrl+C", editFlags.canCopy),
        ...(isEditable ? [action("paste", "Paste", "Ctrl+V", editFlags.canPaste)] : []),
        action("selectAll", "Select All", "Ctrl+A", editFlags.canSelectAll),
      ];
      if (canToggle()) {
        items.push({ type: "separator" }, {
          label: t(win.isFullScreen() ? "Exit Full Screen" : "Enter Full Screen"),
          accelerator: "F11", registerAccelerator: false, click: toggle,
        });
      }
      Menu.buildFromTemplate(items).popup({ window: win, x, y });
    });
  });
}

module.exports = { registerContextMenus };
