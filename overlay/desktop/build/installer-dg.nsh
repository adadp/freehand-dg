# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
!include "shortcut-core.nsh"
!include "git-prerequisite.nsh"

# Executed from the pinned install section before invoking any prior uninstaller.
# A scope or installation-path change requires a separate uninstall/install decision.
!macro DGShortcutPreflight
  StrCpy $DGExistingInstall 0
  ${If} ${FileExists} "$appExe"
    StrCpy $DGExistingInstall 1
  ${EndIf}
  ReadRegStr $R7 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" InstallLocation
  ReadRegStr $R8 SHELL_CONTEXT "${UNINSTALL_REGISTRY_KEY}" UninstallString
  ${If} $R7 != ""
  ${OrIf} $R8 != ""
    StrCpy $DGExistingInstall 1
    ${If} $R7 != "$INSTDIR"
      MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot change the existing installation directory during upgrade. Select its existing location." /SD IDOK
      SetErrorLevel 2
      Quit
    ${EndIf}
    ReadRegStr $R8 SHELL_CONTEXT "${INSTALL_REGISTRY_KEY}" KeepShortcuts
    ${If} $R8 != "true"
    ${OrIfNot} ${FileExists} "$appExe"
      MessageBox MB_OK|MB_ICONSTOP "Freehand DG cannot safely preserve shortcuts for this existing installation. No upgrade was performed." /SD IDOK
      SetErrorLevel 2
      Quit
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
# Fresh per-user installs default to <per-user Programs>\Adadp\Freehand-DG instead of
# <per-user Programs>\Freehand (Unofficial Windows). Runs in .onInit after initMultiUser, which sets $INSTDIR to the
# registry InstallLocation of an existing installation (upgrade or reinstall) or, only when none is recorded, to the
# stock default. The default is replaced only when no per-user or per-machine installation is recorded under the app id
# and $INSTDIR is still exactly the stock per-user default, so upgrades keep their existing folder and a /D= path or a
# per-machine choice is left alone.
!macro customInit
  Push $R6
  Push $R7
  Push $R8
  Push $R9
  ${If} $installMode == "CurrentUser"
    ReadRegStr $R7 HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation
    ReadRegStr $R8 HKCU "${UNINSTALL_REGISTRY_KEY}" UninstallString
    ReadRegStr $R9 HKLM "${INSTALL_REGISTRY_KEY}" InstallLocation
    ${If} $R7 == ""
    ${AndIf} $R8 == ""
    ${AndIf} $R9 == ""
      ReadRegStr $R9 HKLM "${UNINSTALL_REGISTRY_KEY}" UninstallString
      ${If} $R9 == ""
        StrLen $R6 "${APP_FILENAME}"
        IntOp $R6 $R6 + 1
        StrCpy $R7 "$INSTDIR" "" -$R6
        ${If} $R7 == "\${APP_FILENAME}"
          StrLen $R7 "$INSTDIR"
          IntOp $R7 $R7 - $R6
          StrCpy $R8 "$INSTDIR" $R7
          StrCpy $INSTDIR "$R8\Adadp\Freehand-DG"
        ${EndIf}
      ${EndIf}
    ${EndIf}
  ${EndIf}
  Pop $R9
  Pop $R8
  Pop $R7
  Pop $R6
!macroend
