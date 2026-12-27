const assert = require("node:assert/strict");
const { test } = require("node:test");
const path = require("node:path");
const { dataHome, profileKey, sessionHash, recoveryPath, freshAppearance, seedFreshAppearance } = require("../desktop/windows/profile");
const home = path.resolve("synthetic-profile");
const dg = path.join(home, ".freehand-dg"), official = path.join(home, ".freehand");

test("desktop and backend use an independent default with explicit override", () => {
  assert.equal(dataHome({}, home), dg);
  assert.equal(dataHome({ FREEHAND_HOME: official }, home), official);
  assert.notEqual(profileKey(dg), profileKey(official));
  assert.equal(profileKey(dg.toUpperCase(), true), profileKey(dg, true));
});

test("unbound old state and a different home cannot replay a session or draft", () => {
  const state = { session: "#old", language: "he" };
  assert.equal(sessionHash(state, dg), "");
  const bound = { ...state, session: "#active", sessionHome: profileKey(dg) };
  assert.equal(sessionHash(bound, dg), "#active");
  assert.equal(sessionHash(bound, official), "");
  assert.equal(bound.language, "he");
  assert.notEqual(recoveryPath(home, dg), recoveryPath(home, official));
  assert.notEqual(recoveryPath(home, dg), path.join(home, "draft-recovery.json"));
});

test("only validated appearance choices from an absent default DG home are eligible", () => {
  const missing = () => { throw Object.assign(new Error("missing"), { code: "ENOENT" }); };
  const denied = () => { throw Object.assign(new Error("denied"), { code: "EACCES" }); };
  const state = { language: "he", theme: "omarchy", session: "#old", token: "not-copied" };
  assert.deepEqual(freshAppearance(state, {}, home, missing), { home: dg, language: "he", theme: "omarchy" });
  assert.equal(freshAppearance(state, {}, home, () => ({})), null);
  assert.equal(freshAppearance(state, {}, home, denied), null);
  assert.equal(freshAppearance(state, { FREEHAND_HOME: dg }, home, missing), null);
  assert.equal(freshAppearance(state, { FREEHAND_BIN: "other.exe" }, home, missing), null);
  assert.equal(freshAppearance({ language: "no", theme: "invalid" }, {}, home, missing), null);
  assert.deepEqual(freshAppearance({ theme: "system" }, {}, home, missing), { home: dg, theme: "system" });
});

test("appearance bootstrap writes exactly fresh theme and language, without copying other state", async () => {
  const calls = [];
  const seed = { home: dg, language: "he", theme: "omarchy" };
  await seedFreshAppearance(seed, { stale: false, reused: false }, async (route, body) => {
    calls.push([route, body]);
    if (route === "/api/settings?no_project=1") return { home: dg, values: { web_theme: null } };
    if (route === "/api/workbench/state" && body === undefined) return {};
    return {};
  });
  assert.deepEqual(calls, [
    ["/api/settings?no_project=1", undefined],
    ["/api/settings", { key: "web_theme", value: "omarchy", no_project: true }],
    ["/api/workbench/state", undefined],
    ["/api/workbench/state", { changes: { "freehand.appearance": { language: "he", font: "system", size: 14, density: "comfortable" } } }],
  ]);
});

test("existing appearance, reused or stale server, and mismatched effective home are never overwritten", async () => {
  const seed = { home: dg, language: "he", theme: "omarchy" };
  for (const server of [{ reused: true }, { reused: false, stale: true }, {}, { reused: false }]) {
    const calls = [];
    await seedFreshAppearance(seed, server, async (route, body) => {
      calls.push([route, body]);
      return { home: official, values: { web_theme: null } };
    });
    assert.equal(calls.length, server.reused === false && !server.stale ? 1 : 0);
    assert.ok(calls.every(([, body]) => body === undefined));
  }
  const calls = [];
  await seedFreshAppearance(seed, { reused: false }, async (route, body) => {
    calls.push([route,body]);
    return route.startsWith("/api/settings") ? { home: dg, values: { web_theme: "light" } } : { "freehand.appearance": '{"language":"en"}' };
  });
  assert.equal(calls.length, 2);
  assert.ok(calls.every(([, body]) => body === undefined));
});