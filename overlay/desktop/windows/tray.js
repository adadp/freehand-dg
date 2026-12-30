// Minimize to tray on close, in the unofficial Windows build only (desktop/electron-builder.win.js ships this file).
// With the setting on (the default), closing the window hides it behind a notification-area icon instead of
// quitting; the icon's menu shows it again, checks for updates, or quits. Every real quit still quits: Quit in the
// tray menu, File -> Quit or Ctrl+Q, Windows shutting down or signing out, and an update's quit-and-install all set
// app.isQuitting first (the app's before-quit), and a window being closed while quitting is let go.
"use strict";

const TOOLTIP = "Freehand DG";
const NOTICE = { title: "Freehand DG is still running",
  body: "Freehand DG is still running in the tray. Click its icon to open it, or choose Quit from its menu to exit." };

// the setting, kept with the other desktop preferences (state.json): on unless turned off
function trayOnClose(state) {
  return !state || state.minimizeToTray !== false;
}

function createTray({ app, Tray, Menu, Notification, image, readState, remember, checkUpdates, getWindow,
  onUpdateQuit = null, onQuit = null, t = (text) => text }) {
  let tray = null;

  const show = () => {
    const win = getWindow();
    if (!win || win.isDestroyed()) return false;
    if (win.isMinimized()) win.restore();
    win.show();
    win.focus();
    return true;
  };
  const menu = () => Menu.buildFromTemplate([
    { label: t("Show Freehand DG"), click: () => show() },
    { label: t("Check for Updates…"), click: () => checkUpdates() },
    { type: "separator" },
    { label: t(onQuit ? "Quit Freehand completely" : "Quit"), click: () => { if (onQuit) return onQuit(); app.isQuitting = true; app.quit(); } },
  ]);
  const ensure = () => {
    if (tray && !tray.isDestroyed()) return tray;
    tray = new Tray(image);
    tray.setToolTip(TOOLTIP);
    tray.setContextMenu(menu());
    tray.on("click", () => show());
    tray.on("double-click", () => show());
    return tray;
  };
  const drop = () => {
    if (tray && !tray.isDestroyed()) tray.destroy();
    tray = null;
  };
  const enabled = () => trayOnClose(readState());
  const set = (on) => {
    remember({ minimizeToTray: Boolean(on) });
    if (on) ensure();
    else {
      const win = getWindow();
      if (win && !win.isDestroyed() && !win.isVisible()) show();   // never leave a hidden window without its icon
      drop();
    }
    return enabled();
  };
  const noticeOnce = () => {
    if (readState().trayNoticeShown) return false;
    remember({ trayNoticeShown: true });
    if (Notification && (!Notification.isSupported || Notification.isSupported())) {
      const notice = new Notification({ title: t(NOTICE.title), body: t(NOTICE.body), icon: image, silent: true });
      notice.on("click", () => show());
      notice.show();
    }
    return true;
  };

  // the window's close: hidden while the setting is on and nothing is quitting
  const attach = (win) => {
    if (enabled()) ensure();
    win.on("session-end", () => { app.isQuitting = true; });       // Windows is shutting down or signing out
    win.on("close", (event) => {
      if (app.isQuitting || !enabled()) return;
      event.preventDefault();
      ensure();
      win.hide();
      noticeOnce();
    });
  };
  app.on("before-quit", () => { app.isQuitting = true; });
  if (onUpdateQuit) onUpdateQuit(() => { app.isQuitting = true; });
  app.on("will-quit", () => drop());

  // the language changed: the menu is built again with its words
  const rebuild = () => { if (tray && !tray.isDestroyed()) tray.setContextMenu(menu()); };
  return { attach, show, rebuild, enabled, set, get tray() { return tray; } };
}

module.exports = { createTray, trayOnClose, TOOLTIP, NOTICE };
