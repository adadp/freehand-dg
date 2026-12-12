// The update window's only way out: what to show, the updater's news, and its buttons (desktop/windows/updatewindow.js).
"use strict";
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("freehandUpdate", {
  load: () => ipcRenderer.invoke("update-load"),
  action: (name) => ipcRenderer.invoke("update-action", String(name)),
  fit: (height) => ipcRenderer.invoke("update-fit", Number(height) || 0),
  onState: (listener) => ipcRenderer.on("update-state", (event, state) => listener(state)),
});
