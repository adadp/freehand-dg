# Security policy

This repository is an **unofficial** Windows build of Microsoft's [FreeHand](https://github.com/microsoft/FreeHand). It is not affiliated with Microsoft.

## Where to report

**Please do not report security vulnerabilities through public GitHub issues.**

| The problem is in | Report it to |
|---|---|
| The Windows port in this repository: the installer, the updater, the Windows-only code (MCP and skill installers, the secret store, the GitHub settings, the tray, the manual viewer), the build and release workflows | **Here, privately:** open this repository's **Security** tab, choose **Report a vulnerability**, and describe the problem. Access is limited to authorized repository personnel. |
| FreeHand itself (code that is the same on macOS and Linux) | Microsoft, as described in [FreeHand's SECURITY.md](https://github.com/microsoft/FreeHand/blob/main/SECURITY.md) and at <https://aka.ms/SECURITY.md>. If you are not sure which side it is on, report it here and it will be passed on. |

Please include the version (Help → About Freehand DG shows `<upstream>-win.<n>`), your Windows version, what you did, what you expected and what happened.

## What counts as a vulnerability in the port

In scope, for example:

- the updater installing a file that is not the one published in this repository's release (a missing or wrong checksum check, a redirect to another source);
- the installer or the app writing secrets or tokens to a log, a file other than the Windows Credential Manager entry or the documented `secrets.json`, or the screen;
- the skill or MCP installer writing outside its folder (for example through a crafted .zip) or running something before you confirm it;
- a build or release workflow that could be made to publish something other than the reviewed source, or to leak its token.

Out of scope, because FreeHand works this way by design (see FreeHand's security model): anything a command the model runs does with your account's permissions, and the model being steered by hostile content into running such a command. Freehand has no sandbox; use a container or VM for code you do not trust.

## Releases and what to verify

- Installers are built from this repository and the exact upstream tag, and published with a `SHA256SUMS.txt`. See *Install* in the [README](README.md) for how to check the download.
- The 0.2.1-win.1 installer is signed by ADADP AI LTD through Microsoft Artifact Signing (Public Trust); verify the expected Authenticode publisher, Valid status and checksum. SmartScreen can still warn. The signed updater checks SHA-512 from latest.yml and the expected publisher. Older unsigned builds do not check the signature.

## Supported versions

Only the latest release is supported. Fixes are published as a new `<upstream>-win.<n>` release.
