// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
const {test}=require("node:test"), assert=require("node:assert/strict"), fs=require("node:fs"), path=require("node:path");
const desk=path.join(__dirname,"../desktop");
const nsis=fs.readFileSync(path.join(desk,"build/git-prerequisite.nsh"),"utf8");
const cmd=fs.readFileSync(path.join(desk,"build/git-setup.cmd"),"utf8");
const installer=fs.readFileSync(path.join(desk,"build/installer-dg.nsh"),"utf8");
test("Git setup is explicit, fresh-install only, optional, and desktop-user owned",()=>{
  assert.match(nsis,/MUI_FINISHPAGE_SHOWREADME_NOTCHECKED/);
  assert.match(nsis,/DGExistingInstall == 1/); assert.match(nsis,/\$\{isUpdated\}/); assert.match(nsis,/\$\{Silent\}/);
  assert.match(nsis,/DGInstallGit[\s\S]*?StdUtils\.ExecShellAsUser[\s\S]*?git-setup\.cmd/);
  assert.match(nsis,/Git for Windows \(Git and Git Bash\) is REQUIRED/);
  assert.match(nsis,/NSD_Uncheck.*FinishPage\.Run/);
  assert.match(installer,/DGExistingInstall 1/);
  assert.match(cmd,/install --id Git\.Git --exact --source winget --interactive --no-upgrade/);
  assert.match(cmd,/Get-Command git\.exe -CommandType Application/);
  assert.match(cmd,/Microsoft\\WindowsApps\\winget\.exe/);
  assert.match(cmd,/https:\/\/git-scm\.com\/download\/win/);
  assert.doesNotMatch(cmd,/--accept-(?:source|package)-agreements|--ignore-security-hash|--force|ExecutionPolicy/i);
  const cfg=require("../desktop/electron-builder.win.js");
  assert.ok(cfg.extraFiles.some(x=>x.from==="build/git-setup.cmd" && x.to==="resources/git-setup.cmd"));
});
test("missing and partial Git are distinct; no elevated execution during detection",()=>{
  for(const status of ["absent","partial","ready"])assert.match(nsis,new RegExp('StrCpy \\$DGGitStatus "'+status+'"'));
  const probe=nsis.split("Function DGDetectGit")[1].split("FunctionEnd")[0];
  assert.doesNotMatch(probe,/\bExec(?:Wait|Shell)?\b|winget|PowerShell/i);
  assert.match(probe,/SearchPathW/);
  assert.match(nsis,/DGCheckGitRoot/);
});
