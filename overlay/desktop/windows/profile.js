// Keep draft recovery and the last session tied to the backend data home, not just the app's identity.
const crypto = require("node:crypto");
const fs = require("node:fs");
const os = require("node:os");
const path = require("node:path");
const locales = require("./locales");

function dataHome(env = process.env, userHome = os.homedir()) {
  return path.resolve(env.FREEHAND_HOME || path.join(userHome, ".freehand-dg"));
}

function profileKey(home, windows = process.platform === "win32") {
  const suffix = path.resolve(home);
  return crypto.createHash("sha256").update(windows ? suffix.toLowerCase() : suffix).digest("hex");
}

function sessionHash(state, home) {
  return state.sessionHome === profileKey(home) && typeof state.session === "string" ? state.session : "";
}

function recoveryPath(userData, home) {
  return path.join(userData, `draft-recovery-${profileKey(home)}.json`);
}

// Carry only the desktop's two mirrored appearance choices into an absent *default* DG home.
// Never look at the legacy home or seed an explicitly selected, already existing, or inaccessible home.
function freshAppearance(state, env = process.env, userHome = os.homedir(), stat = fs.lstatSync) {
  if (env.FREEHAND_HOME || env.FREEHAND_BIN) return null;
  const home = dataHome(env, userHome), seed = { home };
  const language = locales.find(state?.language);
  if (language) seed.language = language.id;
  if (["system", "light", "dark", "cab-parchment", "omarchy"].includes(state?.theme)) seed.theme = state.theme;
  if (!seed.language && !seed.theme) return null;
  try { stat(home); return null; }
  catch (error) { return error.code === "ENOENT" ? seed : null; }
}

async function seedFreshAppearance(seed, server, call) {
  if (!seed || server.stale || server.reused !== false) return;
  // Check the effective home and the actual settings (not /api/state's fallback theme).
  // A setting established in the meantime is authoritative; never import other data or overwrite it.
  const settings = await call("/api/settings?no_project=1");
  if (typeof settings.home !== "string" || profileKey(settings.home, true) !== profileKey(seed.home, true)) return;
  if (seed.theme && settings.values && Object.hasOwn(settings.values, "web_theme") && settings.values.web_theme == null) {
    await call("/api/settings", { key: "web_theme", value: seed.theme, no_project: true });
  }
  if (seed.language) {
    const ui = await call("/api/workbench/state");
    if (!Object.hasOwn(ui, "freehand.appearance")) {
      // The other three values are identical to the renderer's fresh defaults; only language is inherited.
      await call("/api/workbench/state", { changes: { "freehand.appearance": {
        language: seed.language, font: "system", size: 14, density: "comfortable" } } });
    }
  }
}

module.exports = { dataHome, profileKey, sessionHash, recoveryPath, freshAppearance, seedFreshAppearance };
