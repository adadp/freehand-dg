#!/usr/bin/env node
// Stage the exact supported manual filenames. Validate the complete set before copying any document.
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const { entries } = require("../overlay/desktop/windows/locales");
const { manualFileName } = require("../overlay/desktop/windows/manual");

function stageManuals(docs, destination) {
  const files = entries.map(({ id }) => {
    const name = manualFileName(id);
    const source = path.join(docs, name);
    const bytes = fs.readFileSync(source);
    if (!new TextDecoder("utf-8", { fatal: true }).decode(bytes).trim()) throw new Error("Empty manual: " + name);
    return { name, bytes };
  });
  fs.mkdirSync(destination, { recursive: true });
  for (const { name, bytes } of files) fs.writeFileSync(path.join(destination, name), bytes);
  return files.map(({ name }) => name);
}

module.exports = { stageManuals };
if (require.main === module) {
  const [docs, destination] = process.argv.slice(2);
  if (!docs || !destination) throw new Error("Usage: stage-manuals.js <docs> <manual-directory>");
  console.log("Staged manuals: " + stageManuals(docs, destination).join(", "));
}
