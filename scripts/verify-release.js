#!/usr/bin/env node
// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// Checks a built release folder before it is published: latest.yml names this version and this installer, with its
// real size and SHA-512; the .blockmap is there; SHA256SUMS.txt matches every file.
//   node scripts/verify-release.js <folder> <version>
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");

function hash(file, algorithm, encoding) {
  return crypto.createHash(algorithm).update(fs.readFileSync(file)).digest(encoding);
}

// Deliberately accept only the simple format emitted by electron-builder for our single NSIS installer.
function parseMetadata(text) {
  const top = Object.create(null), file = Object.create(null);
  let inFiles = false, entries = 0;
  for (const line of text.split(/\r?\n/)) {
    if (!line.trim()) continue;
    if (line === "files:") {
      if (inFiles || entries) throw new Error("Duplicate files field");
      inFiles = true; continue;
    }
    let match;
    if (inFiles && (match = /^  - url: ([A-Za-z0-9.-]+)$/.exec(line))) {
      if (++entries !== 1) throw new Error("Expected one installer entry");
      file.url = match[1]; continue;
    }
    if (inFiles && (match = /^    (sha512|size|blockMapSize): ([A-Za-z0-9+/=]+)$/.exec(line))) {
      if (!entries || Object.hasOwn(file, match[1])) throw new Error("Invalid installer entry");
      file[match[1]] = match[2]; continue;
    }
    inFiles = false;
    match = /^(version|path|sha512|releaseDate): (.+)$/.exec(line);
    if (!match || Object.hasOwn(top, match[1])) throw new Error("Unexpected or duplicate metadata field");
    const val = match[2];
    top[match[1]] = /^'[^']+'$/.test(val) ? val.slice(1,-1) : val;
  }
  if (entries !== 1 || !file.url || !file.sha512 || !/^[1-9]\d*$/.test(file.size || "")) throw new Error("Missing installer entry");
  if (file.blockMapSize !== undefined && !/^[1-9]\d*$/.test(file.blockMapSize)) throw new Error("Invalid blockmap size");
  return {...top, url:file.url, fileHash:file.sha512, size:file.size};
}

function verify(folder, version) {
  const exe = `Freehand-Unofficial-Windows-${version}-x64-Setup.exe`;
  const need = [exe, `${exe}.blockmap`, "latest.yml", "SHA256SUMS.txt"];
  for (const name of need) {
    if (!fs.existsSync(path.join(folder, name)) || !fs.statSync(path.join(folder, name)).size) throw new Error(`Missing ${name}`);
  }
  const yml = fs.readFileSync(path.join(folder, "latest.yml"), "utf8");
  const info = parseMetadata(yml);
  const sha512 = hash(path.join(folder, exe), "sha512", "base64");
  const size = fs.statSync(path.join(folder, exe)).size;
  if (info.version !== version || info.path !== exe || info.sha512 !== sha512 ||
      info.url !== exe || info.fileHash !== sha512 || info.size !== String(size)) {
    throw new Error("latest.yml does not match the expected installer");
  }
  const sums = fs.readFileSync(path.join(folder, "SHA256SUMS.txt"), "utf8").trim().split(/\r?\n/);
  const listed = new Map();
  for (const line of sums) {
    const match = /^([a-f0-9]{64})\s+\*?([^\s]+)$/.exec(line);
    if (!match || listed.has(match[2])) throw new Error("Invalid or duplicate SHA256SUMS entry");
    listed.set(match[2], match[1]);
  }
  if (listed.size !== 3) throw new Error("Expected exactly three checksums");
  for (const name of [exe, `${exe}.blockmap`, "latest.yml"]) {
    if (listed.get(name) !== hash(path.join(folder, name), "sha256", "hex")) throw new Error(`SHA256SUMS.txt is wrong for ${name}`);
  }
  return { exe, size: fs.statSync(path.join(folder, exe)).size, sha256: listed.get(exe) };
}

module.exports = { verify, parseMetadata };
if (require.main === module) {
  const result = verify(process.argv[2], process.argv[3]);
  console.log(JSON.stringify(result));
}
