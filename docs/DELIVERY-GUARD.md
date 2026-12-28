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

Optional, explicitly invoked commands: `/adadp-delivery-guard DG/1 evidence=<seal|status|approve|checkwash|offscript|export>` with a JSON body. They run locally
and deterministically in the conversation, read Git state without changing it, never call a model or the network, and keep `acceptance: HOLD`.

- A seal records SHA-256 fingerprints of the requirement, the scope, the exclusions and the reviewed content (Git `HEAD`, a digest of staged, unstaged and
  untracked changes, and the listed project files), plus a combined seal digest over canonical JSON.
- A seal with `"review": "<run>"` is **bound review evidence**: it records the Delivery Guard review receipt's ID, the exact review input and requirement, and the host review outcome. A seal without it is a **standalone state capture**, whose host outcome is `CAPTURED` (not `FINISHED`), so it never claims that a model reviewed the content.
- The host observes the workspace state (Git `HEAD`, the working-tree change digest and a digest of the project files) around the start of a Delivery Guard review and again when it ends. These captures run in the background, outside the Delivery Guard deadline: they never delay arming the timer, cancelling the review or showing the timeout receipt. They are the workspace state observed by the host, kept separate from the text actually reviewed (the exact review input submitted to the model, recorded on the review receipt). When `evidence=seal` binds to that receipt, it compares the seal-time project state with that review-time snapshot. If the project changed between the review and the seal (for example revision A was reviewed and the file was changed to B before sealing), the seal is marked **diverged from the review**: it stays stale, is not shown as current for that review, and cannot be approved as a completed review of it. If the host-observed workspace state from the start or the end of the review is missing, unavailable or was not finished when the evidence is sealed, the binding is unverified and the evidence is incomplete. A start-of-review capture counts as review-time state only if it had finished before the review was dispatched to the model: the host records the capture timing relative to dispatch and completion, and a capture that finished later (for example, after the review had already completed) is a delayed observation, never verified review-time state, so the binding is unverified and approval as a completed review of that revision is refused. The exact submitted text stays independently bound. The drawer and the report separate the **text actually reviewed** (submitted to the model), the **workspace state observed by the host** around the review, and the **seal-time project state** (captured later, when the evidence was sealed).
- The host outcome and the human decision (`pending`, `approved`, `rejected`) are separate fields. Approval changes only through `evidence=approve`, which refuses to approve stale or incomplete evidence. Approval policy (fail closed): approval is refused while the seal is stale, diverged from its review or incomplete, and while the latest recorded advisory check (the local test-integrity checks) is incomplete, until that check is re-run without being incomplete. An advisory check that was never run does not block approval. An incomplete advisory check stays marked incomplete across status refreshes. Approval is always a human decision.
- Evidence **fails closed**: a failed Git command is recorded as incomplete instead of becoming an empty diff, and a missing, unreadable or non-UTF-8 test file is recorded as incomplete instead of being skipped. Incomplete evidence is never shown as clean or passing.
- Evidence is stale when the commit, the working tree changes, a reviewed file or (when supplied) the requirement differs from the seal.
- `evidence=export` writes a **local PR-ready report** (Markdown) bound to the sealed commit into the conversation folder (`delivery-guard-evidence/`), labelled with a
  pull request number when one is given (a label only). With `{"preview": true}` it returns the report without writing it. Saving a report requires `expected_digest`, the SHA-256 of the previewed report. If the evidence changed since the preview, saving is refused, nothing is written, and the report must be previewed again; the saved file is exactly the previewed bytes. Preview the report and check it for sensitive content before sharing: redaction is best-effort. Nothing is uploaded, posted or written to GitHub; this is not a GitHub PR Artifacts integration.
- `evidence=checkwash` runs the **local test-integrity checks (experimental)**: a local static check for test-integrity smells, including changed expected values in assertions. It reports `NO_FINDINGS`, `FINDINGS`, `NOT_RUN` (nothing to check) or `INCOMPLETE`. Zero findings does not prove tests are correct; the real CheckWash integration is not yet evaluated. Its staleness compares the recorded working-tree digest as well as the commit.
- `evidence=offscript` attaches an optional operator-supplied OffScript record by digest and commit. It is an optional operator-supplied record; provenance is not independently verified. OffScript is not run; an adapter is deferred to win.5.
  No external corpus is bundled, and neither check runs on its own.
- The **Delivery evidence** drawer (header **Evidence** button, or **View evidence** on a receipt) shows the same evidence beside the conversation and runs the same local actions, including an export preview before saving. The drawer keeps the conversation visible beside it, in English and Hebrew and in all four themes. It shows whether the evidence is current, stale or incomplete, shows the host outcome apart from your decision (pending, approved or rejected), keeps fingerprints and scope under **Fingerprints & scope details**, and offers the advisory checks, **Check current state**, **New seal...**, **Record approval...**, **Reject...** and **Export...**. Ordinary chat and the typed evidence commands work as before; approval is always a human decision. **View evidence** on a receipt opens that receipt's own seal; on a review receipt it opens the latest seal bound to that review. Each drawer request and confirmation is tied to its conversation and to the selected seal or review, so a delayed response or a confirmation after switching conversations, seals or reviews never shows or changes another conversation's or selection's evidence. On a review receipt that has no seal yet, **View evidence** shows **No seal for this review** and preselects that review in the seal form, instead of showing a later unrelated seal. Before the first seal, the drawer lists the review receipts that a first seal can bind.

See the [English manual](FREEHAND-MANUAL.md#delivery-guard-030) and [Hebrew manual](FREEHAND-MANUAL.he.md) for the commands.
