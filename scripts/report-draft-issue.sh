#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
#
# Called by watch-upstream.yml when the daily check finds an unresolved DRAFT release that blocks the Windows build of an
# upstream version. Opens ONE tracking issue (label release-draft-needs-attention) or, if one is already open, updates it
# in place (its body only: no new issue and no new comment per day). Then it always exits 1, so the run stays red whether
# or not the issue could be written. It changes no release, tag or file.
#
# Environment: GH_TOKEN, GITHUB_REPOSITORY, TAG (the upstream tag), DRAFT_INFO (what next-version.js printed about the
# drafts), RUN_URL (this run's page; optional).
set -euo pipefail
: "${GITHUB_REPOSITORY:?}" "${TAG:?}"
DRAFT_INFO="${DRAFT_INFO:-no details were captured}"
label=release-draft-needs-attention
title="An unresolved draft release blocks the Windows build (upstream $TAG)"
body="$(mktemp)"
trap 'rm -f "$body"' EXIT
{
  printf 'The daily check of upstream **%s** found a draft release in this repository and stopped. Nothing was built, created, published or deleted.\n\n' "$TAG"
  printf 'Draft(s): %s\n\n' "$DRAFT_INFO"
  printf 'A draft is not a published release, and the build never skips past it or takes another version number to get around it. Open the releases page, check what the draft holds, then publish it or delete it by hand. Do not delete a release only because a run failed.\n\n'
  if [ -n "${RUN_URL:-}" ]; then printf 'Latest run: %s\n\n' "$RUN_URL"; fi
  printf '_Updated automatically by watch-upstream.yml; this issue is edited in place, not duplicated. Close it once the draft is resolved._\n'
} > "$body"

report() {
  gh label create "$label" -R "$GITHUB_REPOSITORY" --color D93F0B \
    --description "A draft release needs a maintainer before the next Windows build" 2>/dev/null || true
  local number
  number=$(gh issue list -R "$GITHUB_REPOSITORY" --label "$label" --state open --json number --jq '.[0].number // empty') || return 1
  if [ -n "$number" ]; then
    gh issue edit "$number" -R "$GITHUB_REPOSITORY" --title "$title" --body-file "$body" || return 1
    echo "Updated tracking issue #$number"
  else
    gh issue create -R "$GITHUB_REPOSITORY" --title "$title" --label "$label" --body-file "$body" || return 1
  fi
}

if ! report; then echo "::warning::The tracking issue could not be opened or updated; see the log above"; fi
echo "::error::Upstream $TAG is blocked by an unresolved draft release (nothing was built or changed): $DRAFT_INFO"
exit 1
