// Updates for the unofficial Windows build, the way desktop apps do it: a quiet check 15 seconds after startup and then
// every hour while the app stays open (and when the computer wakes from sleep), a silent download, then a small notice in
// the page ("Restart to update"); the update is installed when Freehand is restarted from that notice or quit.
// The periodic check never overlaps a check or a download, stops for good once an update is downloaded and waiting,
// follows the "automatic checks" switch, fails silently (the next hour tries again) and its timers never keep the
// app alive. Help -> Check for Updates… opens the update window (windows/update/) instead.
// Settings -> General has the two switches (on by default); they are kept in the app's state.json as `updates`.
//
// Releases are found the same way as before (the GitHub API's latest release of this repository, desktop/updates.js),
// and electron-updater reads latest.yml from that release's downloads and checks the installer's SHA-512, so an older
// build that still has the old flow (0.1.5-win.2) gets this one the way it always did. The local service outlives the
// app (main.js); it is stopped, once it is idle, before the installer runs, or the installer could not replace it.
// Copyright (c) 2026 ADADP AI LTD, MIT License.
"use strict";
const { publishedReleases, latestRelease, installerNames, installerURL, RELEASES } = require("../updates");

const EVERY_MS = 60 * 60 * 1000;                         // every hour while the app is open (tests pass their own)
const FIRST_MS = 15 * 1000;                              // and 15 seconds after it starts
const PHASES = ["idle", "checking", "none", "available", "downloading", "ready", "installing", "error"];
// Refuse pathological external descriptions rather than silently truncating legitimate notes.
const MAX_NOTES_CHARS = 256 * 1024;
const MAX_NOTES_LINES = 8192;

// the two switches, on unless turned off
function updateSettings(state) {
  const saved = state && state.updates && typeof state.updates === "object" ? state.updates : {};
  return { autoCheck: saved.autoCheck !== false, autoDownload: saved.autoDownload !== false };
}

// Keep the full selected release description. Null is an explicit "too large" state.
// Remove HTML comments with an advancing cursor (preserve text after a malformed unterminated opener).
function releaseNotes(body) {
  if (typeof body !== "string") return "";
  if (body.length > MAX_NOTES_CHARS) return null;
  const lines = body.replace(/\r\n?/g, "\n").split("\n");
  if (lines.length > MAX_NOTES_LINES) return null;
  let text = lines.join("\n"), clean = "", start = 0;
  for (;;) {
    const open = text.indexOf("<!--", start);
    if (open < 0) { clean += text.slice(start); break; }
    clean += text.slice(start, open);
    const close = text.indexOf("-->", open + 4);
    if (close < 0) { clean += text.slice(open + 4); break; }
    start = close + 3;
  }
  return clean.replace(/\n{3,}/g, "\n\n").trim();
}

const within = (promise, ms, what) => Promise.race([promise,
  new Promise((_, reject) => setTimeout(() => reject(new Error(`${what} timed out`)), ms))]);

// expected is one installer file name or the list of accepted names (installerNames: the legacy
// Freehand-Unofficial-Windows-...-Setup.exe and the Freehand-DG-Windows-...-Setup.exe name). Any other name is rejected.
function validMetadata(info, version, expected) {
  const allowed = Array.isArray(expected) ? expected : [expected];
  const file = info?.files?.[0];
  const validHash = typeof file?.sha512 === "string" && /^[A-Za-z0-9+/]{86}==$/.test(file.sha512)
    && Buffer.from(file.sha512, "base64").toString("base64") === file.sha512;
  return info?.version === version && info.files?.length === 1 && allowed.includes(file.url) &&
    Number.isSafeInteger(file.size) && file.size > 0 && validHash &&
    (info.path === undefined || info.path === file.url) &&
    (info.sha512 === undefined || info.sha512 === file.sha512);
}

function createWindowsUpdates({ currentVersion, channel = "stable", getUpdater, releases = publishedReleases,
  readState, remember, callService, saveDrafts, recoverService = async () => {}, onState = () => {},
  timers = { setTimeout, clearTimeout, setInterval, clearInterval }, everyMs = EVERY_MS, firstMs = FIRST_MS,
  scheduled = true, clock = Date.now }) {
  let state = { phase: "idle" }, engine = null, failed = null, checking = null, downloading = null;
  let first = null, every = null, quitHandled = false, lastCheckAt = 0;
  // the version whose metadata electron-updater holds and that passed validMetadata; only that one can be downloaded
  let validated = null;

  const settings = () => updateSettings(readState());
  const view = () => ({ ...state, current: currentVersion, settings: settings() });
  const about = (s = state) => s.version ? {
    version: s.version, notes: s.notes, notesVersion: s.notesVersion, url: s.url, download: s.download,
  } : {};
  // once an update is downloaded and waiting (or installing) there is nothing left to look for: the timers go
  const waiting = () => state.phase === "ready" || state.phase === "installing";
  function set(next) { state = next; if (waiting()) stopTimers(); onState(view()); return view(); }
  // a timer that never keeps the app alive (Electron's own windows decide that; a plain Node timer would hold a process)
  const light = (timer) => { if (timer && typeof timer.unref === "function") timer.unref(); return timer; };
  function stopTimers() {
    if (first) timers.clearTimeout(first);
    if (every) timers.clearInterval(every);
    first = every = null;
  }

  function updater() {
    if (!engine) {
      engine = getUpdater();
      engine.logger = null;
      engine.autoDownload = false;
      // on while it downloads, so electron-updater adds its quit handler when the download is done; off once it is,
      // and on again only when the service has been stopped for the installer (beforeQuit)
      engine.autoInstallOnAppQuit = true;
      engine.allowPrerelease = channel === "preview";
      engine.channel = "latest";
      engine.allowDowngrade = false;                      // setting channel allows downgrades in electron-updater
      engine.on("error", (error) => { failed = error || new Error("Update failed"); });
      engine.on("download-progress", (p) => {
        if (state.phase !== "downloading") return;
        set({ ...state, percent: Math.max(0, Math.min(100, Math.round(Number(p.percent) || 0))),
          transferred: Number(p.transferred) || 0, total: Number(p.total) || 0 });
      });
    }
    return engine;
  }

  // interactive: asked for (the window, Help, the tray); otherwise the quiet check, which never interrupts
  function check({ interactive = false } = {}) {
    if (["downloading", "ready", "installing"].includes(state.phase)) return Promise.resolve(view());
    if (checking) return checking;
    checking = (async () => {
      lastCheckAt = clock();
      const kept = state.phase === "available" ? state : null;
      // the quiet check of an update that is already offered changes nothing on screen unless it finds something new
      // or the person asked
      const silent = !interactive && kept;
      if (!silent) set({ phase: "checking", interactive, ...about(kept || {}) });
      try {
        const release = latestRelease(await releases(channel), currentVersion, channel);
        // A quiet discovery may have started while an offered update was on screen.
        // If the operator began downloading it during the await, never replace its
        // feed/metadata or description with a newer discovery.
        if (["downloading", "ready", "installing"].includes(state.phase)) return view();
        if (!release) return silent ? view() : set({ phase: "none", interactive });
        const version = release.tag_name.slice(1);
        if (silent && kept.version === version) return view();
        const info = { version, notes: releaseNotes(release.body), notesVersion: version, url: `${RELEASES}/tag/${release.tag_name}`,
          download: installerURL(release, "win32", "x64", "") || `${RELEASES}/tag/${release.tag_name}` };
        try {
          failed = null;
          validated = null;                                // the engine is about to hold new, unchecked metadata
          const eng = updater();
          // the metadata and the download come from this release, not GitHub's stable-only /latest redirect
          eng.setFeedURL({ provider: "generic", url: `${RELEASES}/download/${release.tag_name}/`, channel: "latest",
            useMultipleRangeRequest: false });
          const found = await eng.checkForUpdates();
          if (!found || found.updateInfo.version !== version) throw new Error("Missing update metadata");
          const expected = installerNames(version, "win32", "x64", "");
          if (!validMetadata(found.updateInfo, version, expected)) {
            throw new Error("Missing update for this computer");
          }
          if (found.isUpdateAvailable === false) throw new Error("This update cannot be installed automatically");
          validated = version;
        } catch (error) {
          // an update offered earlier is no longer backed by checked metadata, so it stops being offered for download
          if (silent) return set({ phase: "error", interactive: false, reason: "check", detail: String(error.message || error), ...info });
          return silent ? view() : set({ phase: "error", interactive, reason: "check", detail: String(error.message || error), ...info });
        }
        set({ phase: "available", interactive, ...info });
        if (settings().autoDownload) download();
        return view();
      } catch (error) {
        // offline or GitHub unreachable: a quiet check says nothing and the next one tries again
        return silent ? view() : set({ phase: "error", interactive, reason: "check", detail: String(error.message || error), ...about(kept || {}) });
      } finally { checking = null; }
    })();
    return checking;
  }

  function download() {
    if (["ready", "installing"].includes(state.phase)) return Promise.resolve(view());
    if (downloading) return downloading;
    if (state.phase !== "available" || validated !== state.version) return check({ interactive: true });
    const info = about();
    set({ phase: "downloading", ...info, percent: 0, transferred: 0, total: 0 });
    downloading = (async () => {
      try {
        failed = null;
        const eng = updater();
        eng.autoInstallOnAppQuit = true;
        await eng.downloadUpdate();
        if (failed) throw failed;
        eng.autoInstallOnAppQuit = false;
        quitHandled = false;
        return set({ phase: "ready", ...info });
      } catch (error) {
        return set({ phase: "error", reason: "download", detail: String(error.message || error), ...info });
      } finally { downloading = null; }
    })();
    return downloading;
  }

  // the service must be idle and stopped before the installer replaces it; drafts are saved first
  async function stopService() {
    const health = await within(callService("/api/ping"), 5000, "The service check");
    if (health.busy !== false) return false;
    await within(saveDrafts(), 5000, "Saving drafts").catch(() => {});
    await within(callService("/api/shutdown", { only_if_idle: true }), 10000, "Stopping the service");
    return true;
  }

  // Restart to update: install now (silently) and open Freehand again
  async function restart() {
    if (state.phase !== "ready") return view();
    const info = about();
    let stopped = false;
    try {
      if (!(await stopService())) return set({ phase: "ready", ...info, busy: true });
      stopped = true;
      set({ phase: "installing", ...info });
      quitHandled = true;
      updater().quitAndInstall(true, true);
      if (failed) throw failed;
      return view();
    } catch (error) {
      quitHandled = false;
      if (stopped) { try { await recoverService(); } catch { /* Service Health offers recovery */ } }
      return set({ phase: "ready", ...info, failedToStart: true, detail: String(error.message || error) });
    }
  }

  // app.on("before-quit"): a downloaded update is installed as Freehand quits, once the service is idle and stopped;
  // if it is busy (or does not answer), Freehand quits without it and offers it again next time
  function beforeQuit(event, quit, serviceStopped = false) {
    stopTimers();                                           // quitting: no more checks
    if (state.phase !== "ready" || quitHandled) return false;
    quitHandled = true;
    event.preventDefault();
    (async () => {
      try { if (serviceStopped || await stopService()) updater().autoInstallOnAppQuit = true; } catch { /* quits without installing */ }
      quit();
    })();
    return true;
  }

  // the quiet check, from a timer or a wake-up: only while automatic checks are on and nothing is waiting to install.
  // check() itself refuses to overlap a check or a download.
  function quiet() {
    if (!scheduled || !settings().autoCheck || waiting()) return Promise.resolve(view());
    return check();
  }

  function schedule() {
    stopTimers();
    if (!scheduled || !settings().autoCheck || waiting()) return false;
    first = light(timers.setTimeout(() => { first = null; quiet(); }, firstMs));
    every = light(timers.setInterval(() => quiet(), everyMs));
    return true;
  }

  // the computer woke from sleep (powerMonitor "resume"): hourly ticks may have been slept through, so check now if
  // the last check is older than an interval. Same rules as the timer.
  function resumed() {
    if (!scheduled || !settings().autoCheck || waiting() || clock() - lastCheckAt < everyMs) return Promise.resolve(view());
    return quiet();
  }

  function configure(changes) {
    const now = settings(), next = { ...now };
    if (changes && typeof changes.autoCheck === "boolean") next.autoCheck = changes.autoCheck;
    if (changes && typeof changes.autoDownload === "boolean") next.autoDownload = changes.autoDownload;
    remember({ updates: next });
    if (next.autoCheck !== now.autoCheck) schedule();
    if (next.autoDownload && !now.autoDownload && state.phase === "available") download();
    onState(view());
    return next;
  }

  return { check, download, restart, beforeQuit, schedule, resumed, configure, settings, state: view, stop: stopTimers };
}

module.exports = { validMetadata, createWindowsUpdates, updateSettings, releaseNotes, MAX_NOTES_CHARS, MAX_NOTES_LINES, EVERY_MS, FIRST_MS, PHASES };
