// Test-only: copies a packaged shell without touching the original or running its installer.

const fs = require("node:fs");
const path = require("node:path");
const [orig, deps, out] = process.argv.slice(2).map(p => path.resolve(p));
const asar = require(path.join(deps, "@electron", "asar"));
if (!path.basename(out).startsWith("followup-electron-shell") || fs.existsSync(out) || fs.existsSync(out + "-asar-input")) {
  throw new Error("Choose a new followup-electron-shell* output directory outside the source checkout");
}
const extracted = out + "-asar-input";
asar.extractAll(path.join(orig, "resources", "app.asar"), extracted);
const pack = path.join(extracted, "package.json");
const cfg = JSON.parse(fs.readFileSync(pack, "utf8"));
cfg.freehandDevelopment = true; // no background updater/sleep jobs
fs.writeFileSync(pack, JSON.stringify(cfg));
const entry = path.join(extracted, "main.js");
let main = fs.readFileSync(entry, "utf8");
const anchor = 'const SMOKE = process.env.FREEHAND_DESKTOP_SMOKE';
if (!main.includes(anchor)) throw new Error("Expected shell anchor missing");
main = main.replace(anchor,
  'if (!process.env.DG020_TEST_USER_DATA || !process.env.FREEHAND_HOME || !process.env.FREEHAND_BIN) throw new Error("Isolated smoke only");\n' +
  'app.setPath("userData", process.env.DG020_TEST_USER_DATA);\n' +
  'app.commandLine.appendSwitch("remote-debugging-address", "127.0.0.1");\n' +
  'app.commandLine.appendSwitch("remote-debugging-port", "0");\n' +
  'app.commandLine.appendSwitch("remote-allow-origins", "*");\n' + anchor);
const anchorShow = "win = new BrowserWindow(";
if (!main.includes(anchorShow)) throw new Error("Expected window anchor missing");
main = main.replaceAll('win.show();', 'if (!process.env.DG020_TEST_USER_DATA) win.show();');
fs.writeFileSync(entry, main);
for (const item of fs.readdirSync(orig)) {
  if (item !== "resources") fs.cpSync(path.join(orig, item), path.join(out, item), {recursive: true});
}
fs.mkdirSync(path.join(out, "resources"), {recursive:true});
asar.createPackage(extracted, path.join(out, "resources", "app.asar")).catch(err => { console.error(err); process.exitCode=1; });
