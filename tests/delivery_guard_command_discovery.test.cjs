
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const prepared = process.env.FREEHAND_DG_PREPARED;
if (!prepared) throw new Error("Set FREEHAND_DG_PREPARED to a prepared source tree.");
const source = fs.readFileSync(path.join(prepared, "src/freehand/web/app.js"), "utf8");
const match = source.match(/^function runCommand\(text\) \{[\s\S]*?^\}/m);
assert.ok(match, "The composer command function should exist.");

for (const [label, commands] of [["pending", []], ["failed", []], ["stale", [{name: "other-command"}]]]) {
  test("reserved slash reaches the host when discovery is " + label, () => {
    const notices = [];
    const fn = vm.runInNewContext(match[0] + "\nrunCommand", {
      COMMANDS: [], view: {commands}, notice: text => notices.push(text),
    });
    assert.equal(fn("/adadp-delivery-guard DG/1 probe"), "message");
    assert.equal(notices.length, 0);
    assert.equal(fn("/ordinary-unknown"), "unknown");
    assert.match(notices[0], /not a command/);
  });
}
