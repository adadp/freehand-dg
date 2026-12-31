# Delivery Guard in Freehand DG for Windows

<!-- SPDX-FileCopyrightText: 2026 ADADP AI LTD (original documentation contributions) -->
<!-- SPDX-License-Identifier: MIT -->

Delivery Guard 0.3.0 is bundled, off by default, and explicitly invoked. It does not change ordinary chats or require
a setting, new service, signing key, or enrollment. The isolated prototype from the earlier Gate A packet remains
on its earlier local branch and is not part of this release-track source tree.

For usage, copyable commands, parameters, and recovery, see the [English manual](FREEHAND-MANUAL.md#delivery-guard-030)
or [Hebrew manual](FREEHAND-MANUAL.he.md). Review sends the submitted text and fixed host instructions. It has no tools, child agents, fallback, attachments, inherited
messages, project prompts, or permissions. To resume, include the relevant operator checkpoint in the text. A recommendation
is not an approval.

The host distinguishes reserved calls from entry to the HTTP dispatch boundary. A dispatched attempt is not proof
the provider received it or stopped processing after cancellation. If unavailable, provider usage stays unknown.
Older receipts retain their original wording and fields.

The direct local operator supplies authority for a bounded request under the trusted Windows assumption. A plan
sets requirements, but documents, model output and replay cannot grant extra capability. Inline Work and Verify are deterministic operations on text supplied in the composer. They don't touch project files.
Their stall checks and cumulative allocation apply to one order in one conversation; exact evidence may be reused in
that conversation. General project Work/Verify, project-wide budgets, and hard token caps remain unsupported. No
unrestricted fallback is available.

<a id="verifiable-delivery-evidence-016-win4"></a>

## Verifiable delivery evidence

Introduced in 0.1.6-win.4 and available in [0.2.0-win.1](releases/0.2.0-win.1.md). If a project changes between review and sealing, the Evidence drawer marks the divergence and disables approval. Submit the current change for review and seal the new receipt. This check governs local approval records only. GitHub branch protection controls merges.

[Billing example (42 seconds)](https://github.com/adadp/freehand-dg/blob/110959929c7ac65ccfaea1a3e0fd1efe243b3cdd/docs/assets/delivery-guard-billing-en.mp4) · [English player](https://freehand.adadp.com/#evidence) · [Hebrew player](https://freehand.adadp.com/he/#evidence)

Optional, explicitly invoked commands: `/adadp-delivery-guard DG/1 evidence=<seal|status|approve|acknowledge|checkwash|checkwashrun|offscript|export>` with a JSON body. They run locally
and deterministically in the conversation, read Git state without changing it, never call a model or the network, and keep `acceptance: HOLD`.

- A seal records SHA-256 fingerprints of the requirement, the scope, the exclusions and the reviewed content (Git `HEAD`, a digest of staged, unstaged and
  untracked changes, and the listed project files), plus a combined seal digest over canonical JSON.
- A seal with `"review": "<run>"` is **bound review evidence**: it records the Delivery Guard review receipt's ID, the exact review input and requirement, and the host review outcome. A seal without it is a **standalone state capture**, whose host outcome is `CAPTURED` (not `FINISHED`), so it never claims that a model reviewed the content.
- `evidence=seal` records SHA-256 fingerprints of the requirement, declared scope, exclusions, and project state (Git HEAD, changes and selected files). Add `"review":"<run>"` to bind a completed Review receipt. The host completes a bounded initial workspace observation before model dispatch, and records a separate end observation. The model deadline is not extended. Sealing requires consistent and complete start, end and seal observations; changes during review or before sealing cause divergence, and unavailable, inconsistent or unfinished observations cause incomplete evidence. Approval of unfinished, stale, divergent or incomplete bound evidence is refused. The submitted model input, observed workspace state and sealed scope are separate; a file in a seal is not proof the model reviewed that file. A standalone seal is `CAPTURED`, not a model review.
- `evidence=approve` with `{"decision":"approved"}` or `{"decision":"rejected"}` records a local operator decision separately from the host outcome. The receipt binds the UTC time, local action origin, exact seal, bound review (if present), evidence fingerprint and current advisory records. Identity is not independently authenticated; older records retain their original attribution. Stale, divergent, incomplete or unfinished bound reviews and incomplete latest advisory checks cannot be approved. Never-run advisory checks are optional. The decision does not authorize GitHub merges.
- Use `evidence=acknowledge` with the exact `seal`, `check` receipt and `finding` ID from `evidence=status`, optionally adding `note`. Acknowledgment accepts that particular recorded finding, not its resolution or delivery approval. A new check or seal does not inherit it. Acknowledgment is optional; incomplete checks still block approval.
- Evidence **fails closed**: a failed Git command is recorded as incomplete instead of becoming an empty diff, and a missing, unreadable or non-UTF-8 test file is recorded as incomplete instead of being skipped. Incomplete evidence is never shown as clean or passing.
- Evidence is stale when the commit, the working tree changes, a reviewed file or (when supplied) the requirement differs from the seal.
- `evidence=export` writes a **local PR-ready report** (Markdown) bound to the sealed commit into the conversation folder (`delivery-guard-evidence/`), labelled with a
  pull request number when one is given (a label only). With `{"preview": true}` it returns the report without writing it. Saving a report requires `expected_digest`, the SHA-256 of the previewed report. If the evidence changed since the preview, saving is refused, nothing is written, and the report must be previewed again; the saved file is exactly the previewed bytes. Preview the report and check it for sensitive content before sharing: redaction is best-effort. Nothing is uploaded, posted or written to GitHub; this is not a GitHub PR Artifacts integration.
- `evidence=checkwash` runs the existing experimental local test-integrity checks, not the native CheckWash engine. `evidence=checkwashrun` explicitly invokes bundled CheckWash 0.13.2; supply `{"seal":"<run>","base":"<full base commit>","head":"<full head commit>"}` or select Run CheckWash in the evidence drawer. It requires a current clean Git seal, exact raw committed bytes, a nonempty ancestor range, and a supported normal Git for Windows object store. Both commit IDs must be full lowercase IDs. The local disposable copy excludes ignored and untracked content, uses a sanitized environment and fixed Git path, and never uploads findings. A shared 30-second deadline, 6,000 object/path limit, 32 MiB object/pack limits, 256 KiB output limit and 200-finding limit apply. Shallow/alternate/promisor stores, linked worktrees, reparse points, submodules, unverified filters or encoding, unreadable inputs and unsupported or empty ranges are refused or explicitly incomplete/not applicable. An admitted but incomplete result blocks approval until a complete rerun. A native pass can contain advisory findings; silence does not prove correctness or target examination.
- `evidence=offscript` imports an operator-supplied record tied to the exact seal. The legacy `commit` and `result` (`PASS` or `FAIL`) format is still supported. The richer `record` contains `base`, `head`, `exit_code`, optional `contract_sha256` and `adapter` (schema_version, gate, version, verdict and findings). Actual record and adapter digests are distinguished from claimed external hashes. The task-agnostic source adapter `scripts/offscript-checkwash-adapter.py --repo CHECKOUT --base BASE --head HEAD` emits OffScript protocol v1 (allow/0, flag/1, error/2); task contracts are unsupported. A gate result is not approval; imported provenance is operator-supplied, not independently verified. No blind corpus or scoring is included.
- The evidence drawer exposes the same local actions, including native CheckWash and acknowledgment. Opening the drawer, ordinary chat, replay or importing evidence never launches the engine. A running check can be cancelled without interrupting unrelated conversation work.
- The **Delivery evidence** drawer (header **Evidence** button, or **View evidence** on a receipt) shows the same evidence beside the conversation and runs the same local actions, including an export preview before saving. The drawer keeps the conversation visible beside it, in all eighteen languages and four themes. It shows whether the evidence is current, stale or incomplete, shows the host outcome apart from your decision (pending, approved or rejected), keeps fingerprints and scope under **Fingerprints & scope details**, and offers the advisory checks, **Check current state**, **New seal...**, **Record approval...**, **Reject...** and **Export...**. Ordinary chat and the typed evidence commands work as before; approval is always a human decision. **View evidence** on a receipt opens that receipt's own seal; on a review receipt it opens the latest seal bound to that review. Each drawer request and confirmation is tied to its conversation and to the selected seal or review, so a delayed response or a confirmation after switching conversations, seals or reviews never shows or changes another conversation's or selection's evidence. On a review receipt that has no seal yet, **View evidence** shows **No seal for this review** and preselects that review in the seal form, instead of showing a later unrelated seal. Before the first seal, the drawer lists the review receipts that a first seal can bind.

See the [English manual](FREEHAND-MANUAL.md#delivery-guard-030) and [Hebrew manual](FREEHAND-MANUAL.he.md) for the commands.
