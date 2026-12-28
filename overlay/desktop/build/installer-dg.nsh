# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
!include "shortcut-core.nsh"
!include "git-prerequisite.nsh"

# Never kill processes by executable name: the Microsoft edition also bundles freehand.exe.
# Do not force-stop active work. The updater already requests a graceful server shutdown.
# The path is passed as data through the environment, not interpolated into PowerShell source.
!macro customCheckAppRunning
  System::Call 'kernel32::SetEnvironmentVariableW(w "DG_SETUP_TARGET", w "$INSTDIR")i.r0'
  ${If} $0 == 0
    SetErrorLevel 2
    Quit
  ${EndIf}
  DGCheckProcesses:
    nsExec::Exec /TIMEOUT=10000 `"$PowerShellPath" -NoProfile -NonInteractive -Command "$$ErrorActionPreference=$\'Stop$\'; try { $$root=[IO.Path]::GetFullPath($$env:DG_SETUP_TARGET).TrimEnd([char]92); $$names=@($\'${APP_EXECUTABLE_FILENAME}$\',$\'freehand.exe$\'); foreach($$proc in (Get-CimInstance Win32_Process -ErrorAction Stop)) { if($$proc.Name -notin $$names) { continue }; if(-not $$proc.ExecutablePath) { exit 2 }; $$exe=[IO.Path]::GetFullPath($$proc.ExecutablePath); if($$exe -ieq [IO.Path]::Combine($$root,$$names[0]) -or $$exe -ieq [IO.Path]::Combine($$root,$\'resources\freehand\freehand.exe$\')) { exit 1 } }; exit 0 } catch { exit 2 }"`
    Pop $R0
    ${If} $R0 != 0
      MessageBox MB_RETRYCANCEL|MB_ICONEXCLAMATION "Freehand DG cannot safely proceed while its desktop or background service is running, or while process ownership cannot be verified. Finish active work, exit Freehand DG and allow its backend to shut down, then Retry. Microsoft Freehand will not be stopped." /SD IDCANCEL IDRETRY DGCheckProcesses
      SetErrorLevel 2
      Quit
    ${EndIf}
!macroend

!ifndef BUILD_UNINSTALLER
Var DGStaleRegistration

# This repair is deliberately limited to the known 0.2.0-win.1 per-user orphan.
# Require the exact DG uninstall command and a positively missing former location.
# Never delete keys or a directory; the successful new installation replaces its own registration.
!macro DGCheckKnownOrphan RESULT
  StrCpy ${RESULT} 0
  Push $R6
  Push $R7
  Push $R8
  Push $R9
  ReadRegStr $R7 HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation
  ReadRegStr $R8 HKCU "${UNINSTALL_REGISTRY_KEY}" UninstallString
  ReadRegStr $R9 HKCU "${UNINSTALL_REGISTRY_KEY}" DisplayVersion
  ${If} $R7 == "$LocalAppData\Programs\freehand-desktop"
  ${AndIf} $R8 == '$\"$R7\${UNINSTALL_FILENAME}$\" /currentuser'
  ${AndIf} $R9 == "0.2.0-win.1"
    System::Call 'kernel32::GetFileAttributesW(w R7)i.R6 ?e'
    Pop $R9
    ${If} $R6 == -1
      ${If} $R9 == 2
      ${OrIf} $R9 == 3
        StrCpy ${RESULT} 1
      ${EndIf}
    ${EndIf}
  ${EndIf}
  Pop $R9
  Pop $R8
  Pop $R7
  Pop $R6
!macroend
!endif

# Executed from the pinned install section before invoking any prior uninstaller.
# A scope or installation-path change requires a separate uninstall/install decision.
!macro DGShortcutPreflight
  StrCpy $DGExistingInstall 0
  StrCpy $DGStaleRegistration 0
  # The Microsoft default is reserved even when currently empty.
  GetFullPathName $R6 "$INSTDIR"
  ${If} $INSTDIR == "$LocalAppData\Programs\freehand-desktop"
  ${OrIf} $INSTDIR == "$PROGRAMFILES64\freehand-desktop"
  ${OrIf} $R6 == "$LocalAppData\Programs\freehand-desktop"
  ${OrIf} $R6 == "$PROGRAMFILES64\freehand-desktop"
    MessageBox MB_OK|MB_ICONSTOP "This is a Microsoft FreeHand installation location. Choose a separate Freehand DG folder. No files were changed." /SD IDOK
    SetErrorLevel 2
    Quit
  ${EndIf}
  ${If} $installMode == "CurrentUser"
    !insertmacro DGCheckKnownOrphan $DGStaleRegistration
  ${EndIf}
  ReadRegStr $R7 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
  ReadRegStr $R8 SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}" UninstallString
  ${If} $DGStaleRegistration == 0
    ${If} $R7 != ""
    ${OrIf} $R8 != ""
      StrCpy $DGExistingInstall 1
      ${If} $R7 != "$INSTDIR"
        MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot change the existing installation directory during upgrade. Select its existing location." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
      ${If} ${FileExists} "$INSTDIR\Freehand.exe"
      ${OrIf} ${FileExists} "$INSTDIR\Uninstall Freehand.exe"
        MessageBox MB_OK|MB_ICONSTOP "Microsoft FreeHand files are present in the recorded DG folder. Separate the installations before upgrading. No files were changed." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
      ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" KeepShortcuts
      ${If} $R8 != "true"
      ${OrIfNot} ${FileExists} "$appExe"
      ${OrIfNot} ${FileExists} "$INSTDIR\${UNINSTALL_FILENAME}"
        MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot safely preserve this existing installation. No upgrade was performed." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
    ${EndIf}
  ${EndIf}
  # A new install must not claim another application's nonempty directory.
  ${If} $DGExistingInstall == 0
    System::Call 'kernel32::GetFileAttributesW(w "$INSTDIR")i.R6 ?e'
    Pop $R9
    ${If} $R6 == -1
      ${If} $R9 != 2
      ${AndIf} $R9 != 3
        MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot verify the destination folder. Choose a new or empty accessible folder." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
    ${Else}
      IntOp $R9 $R6 & 0x410
      ${If} $R9 != 16
        MessageBox MB_OK|MB_ICONSTOP "Choose an ordinary installation directory, not a file or redirected folder." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
      ClearErrors
      FindFirst $R7 $R8 "$INSTDIR\*"
      ${If} ${Errors}
        MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot verify the contents of the destination directory." /SD IDOK
        SetErrorLevel 2
        Quit
      ${EndIf}
      ${DoUntil} ${Errors}
        ${If} $R8 != "."
        ${AndIf} $R8 != ".."
          FindClose $R7
          MessageBox MB_OK|MB_ICONSTOP "Choose a new or empty Freehand DG installation folder. No existing files were changed." /SD IDOK
          SetErrorLevel 2
          Quit
        ${EndIf}
        FindNext $R7 $R8
      ${Loop}
      FindClose $R7
      ClearErrors
    ${EndIf}
  ${EndIf}
  ${If} $installMode == "all"
    ReadRegStr $R7 HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation
    ReadRegStr $R8 HKCU "${UNINSTALL_REGISTRY_KEY}" UninstallString
  ${Else}
    ReadRegStr $R7 HKLM "${INSTALL_REGISTRY_KEY}" InstallLocation
    ReadRegStr $R8 HKLM "${UNINSTALL_REGISTRY_KEY}" UninstallString
  ${EndIf}
  ${If} $R7 != ""
  ${OrIf} $R8 != ""
    MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot migrate the existing installation across user scopes. Select its existing installation scope." /SD IDOK
    SetErrorLevel 2
    Quit
  ${EndIf}
!macroend

!macro customHeader
  !ifdef BUILD_UNINSTALLER
    !insertmacro DGLinkOwnership "un."
  !else
    !insertmacro DGLinkOwnership ""
    !insertmacro DGGitPrerequisiteFunctions
  !endif
!macroend

!macro customInstall
  # Keep Windows Installed apps location and DG registration in agreement.
  WriteRegStr SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}" InstallLocation "$INSTDIR"
  # The default addStartMenuLink/addDesktopLink macros are disabled in config.
  # Use canonical legacy names rather than trusting a filename from the registry.
  !insertmacro DGManagedLink "$SMPROGRAMS\Freehand (Unofficial Windows).lnk" "$newStartMenuLink" "$keepShortcuts"
  ${IfNot} ${isNoDesktopShortcut}
    !insertmacro DGManagedLink "$DESKTOP\Freehand (Unofficial Windows).lnk" "$newDesktopLink" "$keepShortcuts"
  ${EndIf}
  # Finish must never execute a same-name unrelated shortcut.
  StrCpy $launchLink "$appExe"
  System::Call 'shell32::SHChangeNotify(i 0x08000000, i 0, p 0, p 0)'
!macroend

!macro DGRemoveShortcuts
  !insertmacro DGRemoveOwned "$DESKTOP\Freehand (Unofficial Windows).lnk"
  !insertmacro DGRemoveOwned "$SMPROGRAMS\Freehand (Unofficial Windows).lnk"
  !insertmacro DGRemoveOwned "$newDesktopLink"
  !insertmacro DGRemoveOwned "$newStartMenuLink"
!macroend
