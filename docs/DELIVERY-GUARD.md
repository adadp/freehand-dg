# Delivery Guard in Freehand DG for Windows

Delivery Guard 0.3.0 is bundled, off by default, and explicitly invoked. It does not change ordinary chats or require
a setting, new service, signing key, or enrollment. The isolated prototype from the earlier Gate A packet remains
on its earlier local branch and is not part of this release-track source tree.

For usage, copyable commands, parameters, and recovery, see the [English manual](FREEHAND-MANUAL.md#delivery-guard-030)
or [Hebrew manual](FREEHAND-MANUAL.he.md). Review is text-only: no tools, child agents, fallback, attachments, inherited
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

## Verifiable delivery evidence (0.1.6-win.4)

Optional, explicitly invoked commands: `/adadp-delivery-guard DG/1 evidence=<seal|status|approve|checkwash|offscript|export>` with a JSON body. They run locally
and deterministically in the conversation, read Git state without changing it, never call a model or the network, and keep `acceptance: HOLD`.

- A seal records SHA-256 fingerprints of the requirement, the scope, the exclusions and the reviewed content (Git `HEAD`, a digest of staged, unstaged and
  untracked changes, and the listed project files), plus a combined seal digest over canonical JSON.
- The host outcome and the human approval are separate fields. Approval changes only through `evidence=approve`, which refuses to approve stale evidence.
- Evidence is stale when the commit, the working tree changes, a reviewed file or (when supplied) the requirement differs from the seal.
- `evidence=export` writes a sanitized Markdown summary bound to the sealed commit into the conversation folder (`delivery-guard-evidence/`), labelled with a
  pull request number when one is given. Nothing is uploaded or posted.
- `evidence=checkwash` is a local static check for test-integrity smells. `evidence=offscript` attaches an independent OffScript record by digest and commit.
  No external corpus is bundled, and neither check runs on its own.

See the [English manual](FREEHAND-MANUAL.md#delivery-guard-030) and [Hebrew manual](FREEHAND-MANUAL.he.md) for the commands.
