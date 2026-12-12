// The viewer's only way out: ask for the manual and open a web link in the default browser.
"use strict";
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("freehandManual", {
  load: () => ipcRenderer.invoke("manual-load"),
  openExternal: (url) => ipcRenderer.invoke("manual-open-external", String(url)),
});
