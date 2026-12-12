// The About window's only way out: ask what to show, open the repository or a notice file, close, and take the height
// of what it shows.
"use strict";
const { contextBridge, ipcRenderer } = require("electron");
contextBridge.exposeInMainWorld("freehandAbout", {
  load: () => ipcRenderer.invoke("about-load"),
  action: (name) => ipcRenderer.invoke("about-action", String(name)),
  fit: (height) => ipcRenderer.invoke("about-fit", Number(height) || 0),
});
