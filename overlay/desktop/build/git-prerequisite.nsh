# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
# Interactive first-install Finish page only. Never downloads from unattended setup,
# update, uninstall, or without an explicit unchecked-by-default choice.
!ifndef BUILD_UNINSTALLER
!include FileFunc.nsh
Var DGExistingInstall
Var DGGitStatus
Var DGGitOnPath
Var DGBashFound
Var DGAnyGit

# Only checks presence; never runs a PATH-discovered executable as elevated Setup.
# This is a conservative UI hint, not a runtime or certificate qualification.
!macro DGGitPrerequisiteFunctions
Function DGCheckGitRoot
  ${If} $R7 != ""
    ${If} ${FileExists} "$R7\cmd\git.exe"
    ${OrIf} ${FileExists} "$R7\bin\git.exe"
      StrCpy $DGAnyGit 1
    ${EndIf}
    ${If} ${FileExists} "$R7\bin\bash.exe"
    ${OrIf} ${FileExists} "$R7\usr\bin\bash.exe"
      StrCpy $DGAnyGit 1
      StrCpy $DGBashFound 1
    ${EndIf}
  ${EndIf}
FunctionEnd

Function DGDetectGit
  StrCpy $DGGitOnPath 0
  StrCpy $DGBashFound 0
  StrCpy $DGAnyGit 0
  ReadEnvStr $0 "PATH"
  ${If} $0 != ""
    System::Call 'kernel32::SearchPathW(w r0, w "git.exe", p 0, i ${NSIS_MAX_STRLEN}, w .r1, p 0)i.r2'
    ${If} $2 > 0
    ${AndIf} $2 < ${NSIS_MAX_STRLEN}
      StrCpy $DGGitOnPath 1
      StrCpy $DGAnyGit 1
      ${GetParent} "$1" $R7
      ${GetParent} "$R7" $R7
      Call DGCheckGitRoot
      ${GetParent} "$R7" $R7
      Call DGCheckGitRoot
    ${EndIf}
  ${EndIf}
  ReadRegStr $R7 HKLM "SOFTWARE\GitForWindows" "InstallPath"
  Call DGCheckGitRoot
  ReadRegStr $R7 HKCU "SOFTWARE\GitForWindows" "InstallPath"
  Call DGCheckGitRoot
  StrCpy $R7 "$PROGRAMFILES64\Git"
  Call DGCheckGitRoot
  StrCpy $R7 "$PROGRAMFILES32\Git"
  Call DGCheckGitRoot
  StrCpy $R7 "$LOCALAPPDATA\Programs\Git"
  Call DGCheckGitRoot
  ReadEnvStr $R7 "FREEHAND_BASH"
  ${If} $R7 != ""
    StrCpy $DGAnyGit 1
    # Explicit manual override is not proof of the Git for Windows dependency.
  ${EndIf}
  StrCpy $DGGitStatus "absent"
  ${If} $DGGitOnPath == 1
  ${AndIf} $DGBashFound == 1
    StrCpy $DGGitStatus "ready"
  ${ElseIf} $DGAnyGit == 1
    StrCpy $DGGitStatus "partial"
  ${EndIf}
  ClearErrors
FunctionEnd

Function DGInstallGit
  ${If} $DGExistingInstall == 1
  ${OrIf} ${isUpdated}
  ${OrIf} ${Silent}
    Return
  ${EndIf}
  ${If} $DGGitStatus == "partial"
    ${StdUtils.ExecShellAsUser} $0 "https://git-scm.com/download/win" "open" ""
    Return
  ${EndIf}
  ${If} $DGGitStatus != "absent"
    Return
  ${EndIf}
  # Fixed command runs in the desktop user's context, not elevated Setup. Recheck
  # the actual user's PATH/registry before requesting a new package; never upgrade.
  # The console remains visible for normal winget/source/license/UAC prompts.
  ${If} ${FileExists} "$INSTDIR\resources\git-setup.cmd"
    ${StdUtils.ExecShellAsUser} $0 "$INSTDIR\resources\git-setup.cmd" "open" ""
  ${Else}
    ${StdUtils.ExecShellAsUser} $0 "https://git-scm.com/download/win" "open" ""
  ${EndIf}
FunctionEnd
!macroend

!macro customFinishPage
  !ifndef HIDE_RUN_AFTER_FINISH
    Function DGStartApp
      ${If} $DGExistingInstall == 1
      ${OrIf} ${isUpdated}
      ${OrIf} $DGGitStatus == "ready"
        ${if} ${isUpdated}
          StrCpy $1 "--updated"
        ${else}
          StrCpy $1 ""
        ${endif}
        ${StdUtils.ExecShellAsUser} $0 "$launchLink" "open" "$1"
      ${EndIf}
    FunctionEnd
    !define MUI_FINISHPAGE_RUN
    !define MUI_FINISHPAGE_RUN_FUNCTION "DGStartApp"
  !endif
  !define MUI_FINISHPAGE_SHOWREADME
  !define MUI_FINISHPAGE_SHOWREADME_TEXT "Install Git for Windows (recommended)"
  !define MUI_FINISHPAGE_SHOWREADME_NOTCHECKED
  !define MUI_FINISHPAGE_SHOWREADME_FUNCTION "DGInstallGit"
  !define MUI_PAGE_CUSTOMFUNCTION_SHOW DGFinishShow
  !insertmacro MUI_PAGE_FINISH

  Function DGFinishShow
    # Manual reinstall/upgrade and silent updater must not offer dependency changes.
    ${NSD_Uncheck} $mui.FinishPage.ShowReadme
    ShowWindow $mui.FinishPage.ShowReadme ${SW_HIDE}
    ${If} $DGExistingInstall == 1
    ${OrIf} ${isUpdated}
      Return
    ${EndIf}
    Call DGDetectGit
    ${If} $DGGitStatus == "ready"
      Return
    ${EndIf}
    !ifndef HIDE_RUN_AFTER_FINISH
      ${NSD_Uncheck} $mui.FinishPage.Run
      ShowWindow $mui.FinishPage.Run ${SW_HIDE}
    !endif
    ${If} $DGGitStatus == "partial"
      ${NSD_SetText} $mui.FinishPage.Text "Freehand DG is installed. Git for Windows (Git and Git Bash) is REQUIRED to work correctly, but Git may be only partly configured. Open setup guidance, correct PATH if needed, and then launch Freehand DG from Start."
      ${NSD_SetText} $mui.FinishPage.ShowReadme "Open Git for Windows setup guidance"
    ${Else}
      ${NSD_SetText} $mui.FinishPage.Text "Freehand DG is installed. Git for Windows (Git and Git Bash) is REQUIRED to work correctly. Optionally download and install it now. When Git setup finishes, launch Freehand DG from Start. You may also skip and install Git later."
    ${EndIf}
    ShowWindow $mui.FinishPage.ShowReadme ${SW_SHOW}
  FunctionEnd
!macroend
!endif
