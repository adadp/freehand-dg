const assert = require("node:assert/strict");
const { test } = require("node:test");
const path = require("node:path");
const { dataHome, profileKey, sessionHash, recoveryPath } = require("../desktop/windows/profile");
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
