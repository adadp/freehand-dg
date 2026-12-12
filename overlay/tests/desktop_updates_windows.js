// The unofficial Windows build's updates: its own repository's releases, -win.<n> versions, latest.yml only.
const assert = require("node:assert/strict");
const { test } = require("node:test");
const fs = require("node:fs");
const path = require("node:path");
const desktop = path.join(__dirname, "..", "desktop");

// updates.js as the Windows build packages it: its package.json names the update repository
function windowsUpdates() {
  const dir = fs.mkdtempSync(path.join(desktop, ".test-windows-updates-"));
  fs.copyFileSync(path.join(desktop, "updates.js"), path.join(dir, "updates.js"));
  fs.writeFileSync(path.join(dir, "package.json"), JSON.stringify({ freehandUpdateRepo: "saharben/freehand-windows" }));
  try { return require(path.join(dir, "updates.js")); } finally { fs.rmSync(dir, { recursive: true, force: true }); }
}
const release = (version, changes = {}) => ({ tag_name: `v${version}`, draft: false, prerelease: false,
  assets: [{ name: `Freehand-Unofficial-Windows-${version}-x64-Setup.exe`, browser_download_url:
    `https://github.com/saharben/freehand-windows/releases/download/v${version}/Freehand-Unofficial-Windows-${version}-x64-Setup.exe` }],
  ...changes });

test("the official build keeps Microsoft's releases", () => {
  const official = require("../desktop/updates");
  assert.equal(official.REPO, "microsoft/FreeHand");
  assert.equal(official.installerNames("0.2.0", "win32", "x64").length, 1);   // only the unofficial build runs here
});

test("the Windows build reads only its own repository", async () => {
  const updates = windowsUpdates();
  assert.equal(updates.RELEASES, "https://github.com/saharben/freehand-windows/releases");
  const asked = [];
  await updates.publishedReleases("preview", async (url) => { asked.push(url); return { ok: true, json: async () => [] }; });
  await updates.publishedReleases("stable", async (url) => { asked.push(url); return { ok: true, json: async () => ({}) }; });
  assert.deepEqual(asked, ["https://api.github.com/repos/saharben/freehand-windows/releases?per_page=100",
    "https://api.github.com/repos/saharben/freehand-windows/releases/latest"]);
  assert.ok(!asked.some((url) => /microsoft/i.test(url)));
});

test("-win.<n> versions order rebuilds and upstream versions", () => {
  const { latestRelease, windowsBuild } = windowsUpdates();
  const all = ["0.1.3-win.1", "0.1.3-win.2", "0.1.3-win.10", "0.2.0-beta.1.win.1", "0.2.0-win.1"].map((v) => release(v));
  assert.equal(latestRelease(all, "0.1.3-win.1", "preview").tag_name, "v0.2.0-win.1");
  assert.equal(latestRelease(all.slice(0, 3), "0.1.3-win.2", "preview").tag_name, "v0.1.3-win.10");
  assert.equal(latestRelease(all.slice(0, 3), "0.1.3-win.10", "preview"), null);
  // a stable upstream rebuilt for Windows is stable; an upstream prerelease is not
  assert.equal(windowsBuild("0.2.0-win.1"), true);
  assert.equal(windowsBuild("0.2.0-beta.1.win.1"), false);
  assert.equal(latestRelease([release("0.2.0-beta.1.win.1")], "0.1.3-win.1", "stable"), null);
  assert.equal(latestRelease([release("0.2.0-win.1")], "0.1.3-win.1", "stable").tag_name, "v0.2.0-win.1");
  assert.equal(latestRelease([release("0.2.0-win.1", { prerelease: true })], "0.1.3-win.1", "stable"), null);
});

test("the Windows installer is the in-place update for win32 x64", () => {
  const { installerNames, installerURL } = windowsUpdates();
  assert.deepEqual(installerNames("0.1.3-win.2", "win32", "x64"), ["Freehand-Unofficial-Windows-0.1.3-win.2-x64-Setup.exe"]);
  assert.deepEqual(installerNames("0.1.3-win.2", "win32", "arm64"), []);
  assert.ok(installerURL(release("0.1.3-win.2"), "win32", "x64").startsWith(
    "https://github.com/saharben/freehand-windows/releases/download/v0.1.3-win.2/"));
});

test("a Windows update installs from latest.yml of the chosen release", async () => {
  const { createUpdates } = windowsUpdates();
  const calls = [], answers = [0, 0];
  const engine = { on() {}, setFeedURL: (feed) => calls.push(["feed", feed]),
    checkForUpdates: async () => ({ isUpdateAvailable: true, updateInfo: { version: "0.1.3-win.2",
      files: [{ url: "Freehand-Unofficial-Windows-0.1.3-win.2-x64-Setup.exe", sha512: "x" }] } }),
    downloadUpdate: async () => calls.push(["download"]), quitAndInstall: (...a) => calls.push(["quit", ...a]) };
  const check = createUpdates({ currentVersion: "0.1.3-win.1", channel: "preview", platform: "win32", arch: "x64",
    packageType: "", macSigned: false, getUpdater: () => engine,
    showDialog: async () => ({ response: answers.shift() ?? 1 }), openExternal: async () => {},
    callService: async (route) => (route === "/api/ping" ? { busy: false } : {}), saveDrafts: async () => {},
    prepareInstall: async () => {}, recoverService: async () => {},
    releases: async () => [release("0.1.3-win.2")] });
  const result = await check();
  assert.equal(result.message, "Restarting to install the update.");
  assert.deepEqual(calls[0], ["feed", { provider: "generic", channel: "latest", useMultipleRangeRequest: false,
    url: "https://github.com/saharben/freehand-windows/releases/download/v0.1.3-win.2/" }]);
  assert.deepEqual(calls.slice(1), [["download"], ["quit", false, true]]);
});

test("the Windows build configuration publishes to its own repository, unsigned, latest.yml", () => {
  process.env.FREEHAND_WIN_VERSION = "0.1.3-win.7";
  try {
    delete require.cache[require.resolve("../desktop/electron-builder.win.js")];
    const config = require("../desktop/electron-builder.win.js");
    assert.deepEqual(config.publish, [{ provider: "github", owner: "saharben", repo: "freehand-windows",
      releaseType: "release" }]);
    assert.equal(config.extraMetadata.version, "0.1.3-win.7");
    assert.equal(config.extraMetadata.freehandUpdateRepo, "saharben/freehand-windows");
    assert.equal(config.win.detectUpdateChannel, false);
    assert.equal(config.win.publisherName, undefined);
    assert.notEqual(config.appId, require("../desktop/package.json").build.appId);
    assert.equal(config.mac, undefined);
    assert.equal(config.linux, undefined);
    process.env.FREEHAND_WIN_VERSION = "0.1.3+win.1";
    delete require.cache[require.resolve("../desktop/electron-builder.win.js")];
    assert.throws(() => require("../desktop/electron-builder.win.js"), /must look like/);
  } finally { delete process.env.FREEHAND_WIN_VERSION; }
});

// No console window flashes: every child process the desktop app starts is hidden on Windows (libuv then creates it
// with CREATE_NO_WINDOW and SW_HIDE), including freehand.exe, which is a console program.
test("every child process the desktop app starts is hidden on Windows", () => {
  const launch = /\b(spawn|spawnSync|exec|execSync|execFile|execFileSync|fork)\(/g;
  const found = [];
  for (const file of fs.readdirSync(desktop).filter((name) => name.endsWith(".js"))) {
    const source = fs.readFileSync(path.join(desktop, file), "utf8");
    const imports = /require\(["'](?:node:)?child_process["']\)/.test(source);
    for (const match of source.matchAll(launch)) {
      if (!imports || /\.(exec|spawn)\(/.test(source.slice(match.index - 1, match.index + 1))) continue;   // regex.exec, not a process
      let depth = 0, end = match.index + match[0].length - 1;
      for (; end < source.length; end++) {
        if (source[end] === "(") depth++;
        if (source[end] === ")" && --depth === 0) break;
      }
      found.push({ file, call: source.slice(match.index, end + 1) });
    }
  }
  assert.ok(found.some((entry) => entry.file === "main.js"), "the audit must see the server start in main.js");
  for (const { file, call } of found) assert.match(call, /windowsHide:\s*true/, `${file}: ${call.slice(0, 80)}`);
});
