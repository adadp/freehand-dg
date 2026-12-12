const {test} = require("node:test");
const assert = require("node:assert/strict");
const {parseMetadata, verify} = require("./verify-release");
const fs = require("node:fs"), os = require("node:os"), path = require("node:path"), crypto = require("node:crypto");
test("strict single installer metadata and matching checksums", t => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(),"verify-release-"));
  t.after(()=>fs.rmSync(dir,{recursive:true,force:true}));
  const version="0.1.5-win.5", exe="Freehand-Unofficial-Windows-"+version+"-x64-Setup.exe", data=Buffer.from("installer");
  const hash=crypto.createHash("sha512").update(data).digest("base64");
  const yaml="version: "+version+"\nfiles:\n  - url: "+exe+"\n    sha512: "+hash+"\n    size: "+data.length+"\npath: "+exe+"\nsha512: "+hash+"\nreleaseDate: '2026-12-12T00:00:00.000Z'\n";
  fs.writeFileSync(path.join(dir,exe),data);
  fs.writeFileSync(path.join(dir,exe+".blockmap"),"blockmap");
  const write=(y)=>{fs.writeFileSync(path.join(dir,"latest.yml"),y);fs.writeFileSync(path.join(dir,"SHA256SUMS.txt"),[exe,exe+".blockmap","latest.yml"].map(n=>crypto.createHash("sha256").update(fs.readFileSync(path.join(dir,n))).digest("hex")+"  "+n).join("\n"));};
  write(yaml); assert.equal(verify(dir,version).size,data.length);
  for(const bad of [yaml.replace("    size: 9","    size: 99"),yaml.replace("    sha512: "+hash,"    sha512: bad"),yaml.replace("  - url: "+exe,"  - url: https://example.com/x.exe"),yaml.replace("path: ","  - url: other.exe\npath: "),yaml+"version: "+version+"\n"]){
    write(bad);assert.throws(()=>verify(dir,version));
  }
});
