// What's new's only way out: the notes to show and the "Show again on next launch" box (desktop/windows/whatsnew.js).
"use strict";
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("freehandWhatsNew", {
  load: () => ipcRenderer.invoke("whatsnew-load"),
  again: (value) => ipcRenderer.invoke("whatsnew-again", value === true),
  ready: () => ipcRenderer.invoke("whatsnew-ready"),
  close: () => ipcRenderer.invoke("whatsnew-close"),
});
