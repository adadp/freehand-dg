# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
# Only canonical links targeting this exact executable without extra arguments
# qualify. No resolution/launch, no overwrite, no pin API on migration.
!include LogicLib.nsh
!macro DGLinkOwnership PREFIX
Function ${PREFIX}DGLinkOwned
  Exch $R0
  Push $0
  Push $1
  Push $2
  Push $3
  Push $4
  Push $5
  Push $6
  StrCpy $6 0
  StrCpy $1 0
  StrCpy $2 0
  System::Call 'ole32::CoInitialize(p 0)i.r5'
  ${If} $5 >= 0
    System::Call 'ole32::CoCreateInstance(g "{00021401-0000-0000-C000-000000000046}", p 0, i 1, g "{000214F9-0000-0000-C000-000000000046}", *p .r1)i.r0'
    ${If} $0 == 0
      System::Call '$1->0(g "{0000010B-0000-0000-C000-000000000046}", *p .r2)i.r0'
      ${If} $0 == 0
        System::Call '$2->5(w R0, i 0)i.r0'
        ${If} $0 == 0
          # SLGP_RAWPATH; never resolve/repair a shortcut or execute its target.
          System::Call '$1->3(w .r3, i ${NSIS_MAX_STRLEN}, p 0, i 4)i.r0'
          ${If} $0 == 0
          ${AndIf} $3 == "$INSTDIR\${APP_EXECUTABLE_FILENAME}"
            System::Call '$1->10(w .r4, i ${NSIS_MAX_STRLEN})i.r0'
            ${If} $0 == 0
            ${AndIf} $4 == ""
              StrCpy $6 1
            ${EndIf}
          ${EndIf}
        ${EndIf}
        System::Call '$2->2()'
      ${EndIf}
      System::Call '$1->2()'
    ${EndIf}
    System::Call 'ole32::CoUninitialize()'
  ${EndIf}
  StrCpy $R0 $6
  Pop $6
  Pop $5
  Pop $4
  Pop $3
  Pop $2
  Pop $1
  Pop $0
  Exch $R0
FunctionEnd
!macroend

!macro DGManagedLink OLD NEW KEEP
  ${IfNot} ${FileExists} "${NEW}"
    ${If} "${KEEP}" == "true"
      Push "${OLD}"
      Call DGLinkOwned
      Pop $R8
      ${If} $R8 == 1
        # MoveFileW never replaces an occupied destination.
        System::Call 'kernel32::MoveFileW(w "${OLD}", w "${NEW}")i.r8'
      ${EndIf}
    ${Else}
      # Make an installer-owned temporary link first, not an occupied path.
      CreateShortCut "$PLUGINSDIR\dg-shortcut.lnk" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" "" "$INSTDIR\${APP_EXECUTABLE_FILENAME}" 0
      Push "$PLUGINSDIR\dg-shortcut.lnk"
      Call DGLinkOwned
      Pop $R8
      ${If} $R8 == 1
        WinShell::SetLnkAUMI "$PLUGINSDIR\dg-shortcut.lnk" "${APP_ID}"
        System::Call 'kernel32::MoveFileW(w "$PLUGINSDIR\dg-shortcut.lnk", w "${NEW}")i.r8'
      ${EndIf}
      Delete "$PLUGINSDIR\dg-shortcut.lnk"
    ${EndIf}
  ${EndIf}
!macroend

!macro DGRemoveOwned LINK
  Push "${LINK}"
  Call un.DGLinkOwned
  Pop $R8
  ${If} $R8 == 1
    Delete "${LINK}"
  ${EndIf}
!macroend
