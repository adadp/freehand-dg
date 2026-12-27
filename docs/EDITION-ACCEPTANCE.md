# Windows edition coexistence and upgrade acceptance - 0.2.0-win.1

**Qualification checkpoint (2026-12-27, after RC2 source and extracted-payload review):** Freehand DG is based on official Microsoft FreeHand v0.2.0 Preview, pinned upstream `51617ce7b2dd50bf6e340a920ecb166b28b30683`. The frozen private RC2 prepared tree is `36c4251540f147caef0775417dae32d44242a714`. Its installer SHA-256 is `6fb0920313fa05cfdba48ac7f0701d1e71dea0e7fc1a10b37cdee994417b5e11`. Independent source review passed. The operator reports a successful win.4 -> RC1 -> RC2 in-place upgrade on WS1; this is useful supplementary evidence, not formal disposable-guest C01-C10 acceptance. This is the historical RC2 checkpoint, not the final disposition.

## Final disposition (2026-12-27)

The released candidate passed C01–C09 within the agreed installed-product scope: both installation orders, separate default homes and simultaneous processes, genuine backend restart, legacy preservation, existing new-home preservation, explicit overrides, selective uninstall and recovery. C05 initially exposed a fresh-home appearance reset; a focused installed check confirmed the correction for saved Hebrew and Omarchy preferences. The unchanged backend evidence was reused by hash. C10 passed independent packaged snapshot-security qualification on the exact final frozen runtime with synthetic data and no live inference. The operator approved the final visuals and publication.

See the [published release record](releases/0.2.0-win.1.md) for exact source and artifact identity. These results do not claim automatic legacy-profile migration, cross-edition shared-home support, or credential-store isolation. Earlier checklist and RC2 identities below are retained for provenance.
## Contract

- Official FreeHand defaults to `%USERPROFILE%\.freehand`; DG 0.2.0 defaults to `%USERPROFILE%\.freehand-dg`. DG win.4 used the legacy shared path. The installer upgrade retains the existing DG installation scope and location; it **does not migrate or delete legacy data**. A first default launch is a clean DG backend profile if the new home does not already exist. Existing new-home data must survive.
- Desktop preferences remain in their existing edition-specific Electron user-data directory. Last-session and recovery state are bound to the effective backend home, not merely the application identity. A stale legacy session or draft must not reopen in a fresh DG home.
- Both launchers prioritize a process-scoped `FREEHAND_BIN`; DG accepts explicit `FREEHAND_HOME`, independently of the binary choice. Standard shortcut launches must use their own bundled binary and default home. No claim of isolation for shared account-level Git credentials, Windows Credential Manager entries or global skills; never use real credentials here.
- DG 0.3.0 remains explicitly invoked; Probe is local and has zero model calls.

## Preconditions for later packaged qualification (separate approval)

Use disposable Windows guest/account environments with Git for Windows already available, synthetic state only, no model credentials and no external network during execution. Keep a powered-off clean checkpoint or equivalent disposable environment per installation order. Verify the exact official v0.2.0 x64 Setup, frozen DG win.4 Setup (154,326,943 bytes, SHA-256 `6be754116ea09bedb21677c80a379b500f92a521c043bdeb48034eb9e0708346`) and authorized eventual private DG Setup against their release/build manifests. Record installer hash, scope, actual install directory, app ID/uninstall entry, shortcut target, resolved bundled CLI, executable hash, data home, backend PID/start time/build and version. Do not assume a result from a source tree, release name or installer file alone. Do not use existing user profiles or run any real sign-in or inference.

The current CI `Test-Upgrade.ps1` is a useful prior-release in-place check with pre-seeded old draft/desktop preferences. Its desktop smoke explicitly substitutes a throwaway home (and the shell's smoke flag itself creates a private home). Therefore **that smoke is not evidence of the new default-home behavior**. Do not count it as such or run it on a shared workstation: its process cleanup and installation assumptions are for a disposable CI runner. Keep both old upgrade smoke paths intact; the cases below use real shortcuts in independent guests.

## Packaged acceptance sequence

| ID | Test and observable acceptance |
|---|---|
| C01 | Clean official install first. Launch its normal shortcut, create a locally named synthetic conversation without model inference, a distinct draft and theme. Exit/relaunch; record own backend executable and default home. |
| C02 | Install DG second without changing the official scope or data. Launch through its normal shortcut. Fresh DG backend home exists; no old title/draft/receipt appears. Save distinct DG title, draft and theme and issue a Probe (zero calls). Verify both apps' actual binaries and state using `scripts/Test-EditionIdentity.ps1`. |
| C03 | With both running simultaneously, each shows its own session/draft/theme only. Record both backend PID/start time, port and build. Reopen each, verify own backend reuse; stop/restart only DG through normal application/service lifecycle. Verify genuine new backend identity, unchanged official process identity, retained DG Probe receipt and settings. |
| C04 | Restore the clean guest and reverse install order. Repeat C01–C03 with DG arriving first; verify neither shortcut nor uninstall identity takes ownership of the other. |
| C05 | In a separate disposable guest install DG win.4 in normal per-user scope. Create named/pinned synthetic conversation, draft and DG Probe receipt; set different EN/HE/theme settings. Gracefully stop app and backend and verify copies of legacy profile and desktop settings (synthetic only; hash journal and relevant files). In-place upgrade to DG 0.2.0 without uninstalling. Same DG app ID, scope, path and shortcut; legacy journal/draft/files unchanged; fresh new default home has no legacy content. Desktop preferences survive; no stale legacy session/recovery replay. Both manuals and What's New explain the new home. |
| C06 | In another upgrade repetition pre-create a separately marked new DG home. Its title, draft, receipt and settings survive instead of being overwritten. Legacy data remains unchanged. |
| C07 | Using separate process environments in the disposable guest only, launch each edition with a unique explicit `FREEHAND_HOME`. Observe actual home via generated service state and own markers. No changes to either default profile. Separately select that edition's own verified CLI with `FREEHAND_BIN`; confirm actual launched executable, not PATH resolution. Do not point either CLI at personal data; do not test a shared home as a supported configuration. |
| C08 | From the two-install guest, uninstall DG only, then separately official only in the reverse-order guest. Verify remaining edition launches with its own expected executable, shortcut, service and unchanged synthetic data. Do not choose user-data removal. |
| C09 | Recover DG from the verified pre-upgrade guest checkpoint (or deliberately reinstall the verified previous installer into the original scope/destination after stopping services). Verify legacy data still readable and latest DG new-home files preserved separately. No automatic migrations or cleanup. |
| C10 | Independent packaged snapshot-security qualification, remaining standard offline acceptance and signed/unsigned status report are separate gates. Source tests and this matrix cannot close them. |

For C02/C03/C04 default identity evidence, in the disposable guest after launching both ordinary shortcuts:
```powershell
./scripts/Test-EditionIdentity.ps1 -DisposableGuest `
  -OfficialHome "$env:USERPROFILE\.freehand" -OfficialBackend "<verified official bundled CLI path>" `
  -DGHome "$env:USERPROFILE\.freehand-dg" -DGBackend "<verified DG bundled CLI path>"
```
For C07 use the same read-only check with `-ExplicitOverride` and the actual disposable override homes and expected respective binaries. The helper verifies only running service identity, not installer state, shortcut provenance or data retention; those must be observed and recorded separately. No raw local bearer token is emitted. Keep screenshots free of credentials and report SHA-256 values for each saved evidence file.

## Source-only qualification available now

`scripts/check-source-coexistence.py` uses two actual native Windows source backends in fabricated user profiles (both startup orders and independent explicit-home overrides). It uses only loopback, no model dispatch, and creates distinct named sessions, drafts, themes and a DG Probe journal. Cross-edition session reads must return 404. It checks real backend restart while the other stays running and exact journal hash preservation, and gracefully shuts down its own services. It refuses existing fixture roots. This source harness is not shipped with the runtime; it does not prove installer, shortcut, updater, credential-store isolation, legacy migration, or product coexistence. The source artifact and actual installed results must remain separately labeled.

## Stop rules

Any incorrect backend executable/home, cross-edition session/state visibility, lost legacy or new-home data, unexpected destructive removal or unauthorised model/network activity is HOLD. Preserve initial evidence and stop; no automatic rollback or repeated installation until the discrepancy is understood. Keep the upstream watcher disabled and win.4 frozen. Do not build, install, download or publish until authorized. If identity or recovery cannot be established, stop before installation.
