"""Native NSIS source-fixture checks, not an installer build.

Uses the pinned local makensis, a new scratch directory, and no registry writes.
The executable only invokes the production include's read-only checks.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import time

HEADER = r"""
Unicode true
Name "DG source fixture, not an installer"
RequestExecutionLevel user
SilentInstall silent
!include LogicLib.nsh
!define APP_EXECUTABLE_FILENAME "Freehand (Unofficial Windows).exe"
!define UNINSTALL_FILENAME "Uninstall Freehand (Unofficial Windows).exe"
!define INSTALL_REGISTRY_KEY "Software\DG-source-fixture-DO-NOT-USE"
!define UNINSTALL_REGISTRY_KEY "Software\DG-source-fixture-DO-NOT-USE\Uninstall"
Var PowerShellPath
Var installMode
Var appExe
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--makensis", required=True, type=Path)
    parser.add_argument("--scratch", required=True, type=Path)
    args = parser.parse_args()
    compiler = args.makensis.resolve(strict=True)
    root = args.scratch.resolve()
    root.mkdir(parents=True, exist_ok=False)
    source = Path(__file__).resolve().parents[1] / "overlay/desktop/build"
    for name in ("installer-dg.nsh", "shortcut-core.nsh", "git-prerequisite.nsh"):
        shutil.copyfile(source / name, root / name)
    env = dict(os.environ, TEMP=str(root), TMP=str(root))
    flags = subprocess.CREATE_NO_WINDOW

    def compile_fixture(name, body, include="installer-dg.nsh", extra=""):
        text = HEADER + extra + f'\nOutFile "{name}.exe"\n!include "{include}"\nSection\n{body}\nSectionEnd\n'
        (root / f"{name}.nsi").write_text(text, encoding="utf-8")
        subprocess.run([compiler, "/V2", f"{name}.nsi"], cwd=root, env=env, check=True, timeout=30, creationflags=flags)

    def check(name, label, expected):
        result = subprocess.run([root / f"{name}.exe", "/S"], cwd=root, env=env, timeout=20, creationflags=flags)
        assert result.returncode == expected, (label, expected, result.returncode)
        print(f"{label}: PASS ({expected})", flush=True)

    compile_fixture("process-check", r"""
ReadEnvStr $INSTDIR "DG_FIXTURE_TARGET"
StrCpy $PowerShellPath "$SYSDIR\WindowsPowerShell\v1.0\powershell.exe"
!insertmacro customCheckAppRunning
SetErrorLevel 0
""")
    dg, ms = root / "dg", root / "microsoft"
    for directory in (dg, ms):
        exe = directory / "resources/freehand/freehand.exe"
        exe.parent.mkdir(parents=True)
        shutil.copyfile(Path(env["WINDIR"]) / "System32/ping.exe", exe)
    env["DG_FIXTURE_TARGET"] = str(dg)
    check("process-check", "No service", 0)

    def service(directory):
        proc = subprocess.Popen([directory / "resources/freehand/freehand.exe", "-t", "127.0.0.1"],
                                env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, creationflags=flags)
        time.sleep(.5)
        assert proc.poll() is None
        return proc

    foreign = service(ms)
    try:
        check("process-check", "Foreign service only", 0)
        own = service(dg)
        try:
            check("process-check", "DG and foreign service", 2)
            assert own.poll() is None and foreign.poll() is None
        finally:
            own.kill()
            own.wait()
        check("process-check", "Foreign after DG exits", 0)
    finally:
        foreign.kill()
        foreign.wait()
    compile_fixture("preflight-check", r"""
ReadEnvStr $INSTDIR "DG_FIXTURE_TARGET"
StrCpy $installMode "CurrentUser"
StrCpy $appExe "$INSTDIR\${APP_EXECUTABLE_FILENAME}"
!insertmacro DGShortcutPreflight
SetErrorLevel 0
""")
    empty, foreign_dir = root / "empty", root / "occupied"
    empty.mkdir()
    foreign_dir.mkdir()
    marker = foreign_dir / "foreign.txt"
    marker.write_text("preserve", encoding="utf8")
    for dest, expected in [(root / "new", 0), (empty, 0), (foreign_dir, 2),
                           (Path(env["LOCALAPPDATA"]) / "Programs/freehand-desktop", 2)]:
        env["DG_FIXTURE_TARGET"] = str(dest)
        check("preflight-check", f"Destination {dest.name}", expected)
    assert marker.read_text(encoding="utf8") == "preserve"

    # Substitute only input reads and the old default location. The production orphan
    # predicate, exact version/command checks and native filesystem error check are unchanged.
    text = (source / "installer-dg.nsh").read_text(encoding="utf8")
    for a, b in [
        ('ReadRegStr $R7 HKCU "${INSTALL_REGISTRY_KEY}" InstallLocation', 'ReadEnvStr $R7 "DG_TEST_OLD_PATH"'),
        ('ReadRegStr $R8 HKCU "${UNINSTALL_REGISTRY_KEY}" UninstallString', 'ReadEnvStr $R8 "DG_TEST_UNINSTALL"'),
        ('ReadRegStr $R9 HKCU "${UNINSTALL_REGISTRY_KEY}" DisplayVersion', 'ReadEnvStr $R9 "DG_TEST_VERSION"'),
        ('$R7 == "$LocalAppData\\Programs\\freehand-desktop"', '$R7 == "$DGTestOldDefault"'),
    ]:
        assert a in text
        text = text.replace(a, b)
    (root / "installer-orphan-fixture.nsh").write_text(text, encoding="utf8")
    compile_fixture("orphan-check", r"""
ReadEnvStr $DGTestOldDefault "DG_TEST_DEFAULT"
!insertmacro DGCheckKnownOrphan $DGStaleRegistration
SetErrorLevel $DGStaleRegistration
""", "installer-orphan-fixture.nsh", "Var DGTestOldDefault")
    old = root / "absent-old"
    cmd = f'"{old}\\Uninstall Freehand (Unofficial Windows).exe" /currentuser'
    env.update(DG_TEST_DEFAULT=str(old), DG_TEST_OLD_PATH=str(old), DG_TEST_UNINSTALL=cmd, DG_TEST_VERSION="0.2.0-win.1")
    check("orphan-check", "Known missing DG registration", 1)
    env["DG_TEST_VERSION"] = "0.2.0-win.2"
    check("orphan-check", "Other version", 0)
    env.update(DG_TEST_VERSION="0.2.0-win.1", DG_TEST_UNINSTALL=r'"C:\elsewhere\Uninstall.exe" /currentuser')
    check("orphan-check", "Unrelated command", 0)
    env["DG_TEST_UNINSTALL"] = cmd
    old.mkdir()
    check("orphan-check", "Existing old directory", 0)
    print("12 synthetic NSIS source checks passed; no installed product executed.", flush=True)


if __name__ == "__main__":
    main()
