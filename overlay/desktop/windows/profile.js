// Keep draft recovery and the last session tied to the backend data home, not just the app's identity.
const crypto = require("node:crypto");
const os = require("node:os");
const path = require("node:path");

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

module.exports = { dataHome, profileKey, sessionHash, recoveryPath };
