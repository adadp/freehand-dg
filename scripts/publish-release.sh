#!/usr/bin/env bash
# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
#
# Publishes a verified release folder as the GitHub release v<version>, draft first:
#   1. refuses if any release (published or draft) or any Git tag already has the name; a failed lookup also stops it;
#   2. creates the release as a draft with the notes (POST /releases, which answers with the new release's id), then
#      uploads exactly the four expected files to that id. The draft's id comes from the create reply, never from a
#      listing: GitHub's release list can lag behind a new draft (this is why v0.1.5-win.5's first run stopped);
#   3. reads the draft back and checks each asset's name, size and SHA-256 (re-downloaded) against the local file;
#   4. only then publishes it and marks it Latest, and checks that GitHub agrees and that the tag is the expected commit.
# Any failure stops it. A failed API call does not prove the release is still a draft (GitHub may have acted and the
# response been lost), so on failure it asks GitHub what state the release is really in and reports that: an unpublished
# draft, a published release (Latest or not, or Latest unverified), no release, or "unknown" when it cannot find out.
# It never deletes, overwrites or moves a release or a tag.
#   VERSION=0.1.5-win.5 UPSTREAM_TAG=v0.1.5 GITHUB_REPOSITORY=owner/repo GITHUB_SHA=<sha> scripts/publish-release.sh <folder>
set -euo pipefail

dir="${1:?usage: publish-release.sh <folder>}"
: "${VERSION:?}" "${UPSTREAM_TAG:?}" "${GITHUB_REPOSITORY:?}" "${GITHUB_SHA:?}"
repo="$GITHUB_REPOSITORY"
tag="v$VERSION"
exe="Freehand-DG-Windows-$VERSION-x64-Setup.exe"
assets=("$exe" "$exe.blockmap" latest.yml SHA256SUMS.txt)
summary="${GITHUB_STEP_SUMMARY:-/dev/null}"
fail() { echo "::error::$*" >&2; exit 1; }
id=""; creating=false

# Uploads one file to release $1 under the name $3. Assets are not on api.github.com: the endpoint is the full URL
# https://uploads.github.com/repos/<owner>/<repo>/releases/<id>/assets?name=<name>. (gh's --hostname uploads.github.com
# would ask api.uploads.github.com, which does not exist; that is how the second run of 0.1.5-win.5 failed.) Prints the
# new asset's JSON. Tested against the real API on a private draft, with the fake gh refusing any other host.
upload_asset() {
  gh api -X POST "https://uploads.github.com/repos/$repo/releases/$1/assets?name=$(jq -rn --arg n "$3" '$n | @uri')" \
    -H "Content-Type: application/octet-stream" --input "$2"
}

# What GitHub says the release of $tag is now: sets state to draft, published, absent or unknown (and id, once known).
# Listing lookups are retried a few times with growing waits (5 tries, about 30 s in all), because the list can lag.
# Retrying only delays an answer; it never turns "not found" into success for anything that publishes.
retry_delays="${PUBLISH_RETRY_DELAYS:-2 4 8 16}"
list_by_tag() {
  local out="" try delay ok=false
  for try in 1 2 3 4 5; do
    if out=$(gh api --paginate "repos/$repo/releases?per_page=100" --jq ".[] | select(.tag_name == \"$tag\") | [.id, .draft] | @tsv" 2>/dev/null); then
      ok=true
      if [ -n "$out" ]; then printf '%s\n' "$out"; return 0; fi
    else
      ok=false; out=""
    fi
    delay=$(echo "$retry_delays" | cut -d' ' -f"$try")
    [ "$try" = 5 ] || sleep "${delay:-0}"
  done
  printf '%s' "$out"
  [ "$ok" = true ]   # a lookup that kept failing is an error, never "no release"
}

remote_state() {
  local out
  state=unknown
  if [ -n "$id" ]; then
    out=$(gh api "repos/$repo/releases/$id" --jq .draft 2>/dev/null) || return 0
  else
    out=$(list_by_tag) || return 0
    if [ -z "$out" ]; then state=absent; return 0; fi
    [ "$(printf '%s\n' "$out" | grep -c .)" = 1 ] || return 0
    id=${out%%$'\t'*}; out=${out##*$'\t'}
  fi
  case "$out" in true) state=draft ;; false) state=published ;; esac
}

# On any failure after the draft may exist: say what is confirmed, and say "unknown" when it cannot be confirmed.
report_state() {
  set +e
  local msg latest
  remote_state
  case "$state" in
    draft) msg="Release $tag (id $id) is confirmed to be an unpublished draft; nothing is public. The next run refuses while this tag exists, so inspect the draft and decide by hand what to do with it." ;;
    absent) msg="No release with the tag $tag exists on GitHub (confirmed by listing the releases); nothing was published." ;;
    published)
      latest=$(gh api "repos/$repo/releases/latest" --jq .tag_name 2>/dev/null)
      if [ "$?" != 0 ]; then msg="Release $tag (id $id) is PUBLISHED, but whether it is Latest could not be verified. Check $repo's releases page."
      elif [ "$latest" = "$tag" ]; then msg="Release $tag (id $id) is PUBLISHED and is Latest; the failure came after publication. Verify the assets and tag by hand before doing anything else."
      else msg="Release $tag (id $id) is PUBLISHED, but the Latest release is $latest. Check $repo's releases page."; fi ;;
    *) msg="The remote state of $tag is UNKNOWN: GitHub could not be asked. The release may be a draft, or published, or absent. Verify it by hand at https://github.com/$repo/releases before doing anything else." ;;
  esac
  echo "::error::$msg" >&2
  echo "Publishing $tag failed. $msg" >> "$summary"
}
trap 'rc=$?; if [ "$rc" != 0 ] && [ "$creating" = true ]; then report_state; fi' EXIT

# Sourced with PUBLISH_RELEASE_LIB=1, the script only defines its functions (used to try upload_asset against the real API)
if [ "${PUBLISH_RELEASE_LIB:-}" = 1 ]; then return 0 2>/dev/null || exit 0; fi

for name in "${assets[@]}"; do test -s "$dir/$name" || fail "missing or empty $dir/$name"; done

# Any release with this tag, draft or not. An API failure stops here rather than reading as "none".
existing=$(gh api --paginate "repos/$repo/releases?per_page=100" --jq ".[] | select(.tag_name == \"$tag\") | .id") ||
  fail "could not list the releases of $repo"
if [ -n "$existing" ]; then fail "Release $tag already exists (id $existing); nothing was changed"; fi
# A Git tag can exist without a release. Publishing would then attach the release to that old tag, so refuse it. A failed
# lookup is not "no tag": matching-refs answers 200 with an empty list when the tag is absent.
ref=$(gh api "repos/$repo/git/matching-refs/tags/$tag" --jq ".[] | select(.ref == \"refs/tags/$tag\") | .ref") ||
  fail "could not look up the Git tag $tag in $repo; nothing was changed"
if [ -n "$ref" ]; then fail "The Git tag $tag already exists without a release; it is not moved or reused. Investigate it by hand; nothing was changed"; fi

sha=$(awk -v f="$exe" '{ sub(/\r$/, "") } $2 == f || $2 == "*" f { print $1 }' "$dir/SHA256SUMS.txt")
test -n "$sha" || fail "no SHA-256 for $exe"
commit=$(sed -n 's/^upstream_commit=//p' "$dir/BUILD-INFO.txt" | tr -d '\r')
cat > notes.md <<NOTES
Freehand DG is a Windows edition of Microsoft’s FreeHand project, independently maintained by ADADP AI LTD. ADADP is not affiliated with Microsoft. Microsoft does not sponsor or endorse this edition.

Native Windows x64 build of [microsoft/FreeHand $UPSTREAM_TAG](https://github.com/microsoft/FreeHand/releases/tag/$UPSTREAM_TAG) (upstream commit \`$commit\`) with this repository's Windows port patch.

- Installer: \`$exe\`
- SHA-256: \`$sha\`
- Requires [Git for Windows](https://gitforwindows.org/).
- The installer is unsigned. Windows may display a SmartScreen warning. Verify the SHA-256 and release source before deciding whether to proceed.
- Installed copies check and download updates automatically by default, and install a downloaded update on restart or quit when the service is idle. Both automatic checks and downloads can be disabled in Settings → General → Updates.
NOTES
# this version's entry in CHANGELOG.md, when it has one
changes=$(awk -v v="## [$VERSION]" 'index($0, v) == 1 { on = 1; next } on && /^## \[/ { exit } on' CHANGELOG.md 2>/dev/null || true)
if [ -n "${changes//[[:space:]]/}" ]; then printf '\n## Changes\n%s\n' "$changes" >> notes.md; fi

# Public GitHub notes must be Hebrew-script-free, including quoted localized labels.
# Keep all Hebrew translations in the in-app notes and localized documentation.
node "$(dirname "${BASH_SOURCE[0]}")/check-public-release-notes.js" notes.md ||
  fail "Public release notes violate the language policy; revise the notes before publishing"

creating=true   # from here on a failure is reported with the release's real remote state
jq -n --arg tag "$tag" --arg target "$GITHUB_SHA" --arg name "Freehand DG $VERSION" --rawfile body notes.md \
  '{tag_name: $tag, target_commitish: $target, name: $name, body: $body, draft: true}' > create.json
# the reply is the created release itself, so its id is known at once; a failed or unreadable reply leaves the id unknown
created=$(gh api -X POST "repos/$repo/releases" --input create.json) || fail "creating the draft $tag failed or its reply was lost"
id=$(printf '%s' "$created" | jq -r '.id // empty' 2>/dev/null) || id=""
[[ "$id" =~ ^[0-9]+$ ]] || { id=""; fail "the create reply did not name the new release's id"; }
[ "$(printf '%s' "$created" | jq -r .draft)" = true ] || fail "release $id was not created as a draft"
[ "$(printf '%s' "$created" | jq -r .tag_name)" = "$tag" ] || fail "the new draft $id has the tag $(printf '%s' "$created" | jq -r .tag_name), not $tag"
echo "Draft $tag created (id $id)"

# Upload each file to the draft by its id (the asset upload endpoint), not by a tag or a listing
for name in "${assets[@]}"; do
  upload_asset "$id" "$dir/$name" "$name" > /dev/null || fail "uploading $name to the draft $id failed"
done

# Read the draft back: exactly the expected assets, each uploaded, with the local size and SHA-256
gh api "repos/$repo/releases/$id" > release.json
[ "$(jq -r .draft release.json)" = true ] || fail "release $id is no longer a draft"
[ "$(jq -r .tag_name release.json)" = "$tag" ] || fail "release $id has the tag $(jq -r .tag_name release.json), not $tag"
diff <(printf '%s\n' "${assets[@]}" | sort) <(jq -r '.assets[].name' release.json | sort) ||
  fail "the draft's assets are not exactly: ${assets[*]}"
mkdir -p verify-download
for name in "${assets[@]}"; do
  read -r aid size state digest < <(jq -r --arg n "$name" '.assets[] | select(.name == $n) | [.id, .size, .state, (.digest // "-")] | @tsv' release.json)
  want_size=$(stat -c %s "$dir/$name")
  want_sha=$(sha256sum "$dir/$name" | cut -d' ' -f1)
  [ "$state" = uploaded ] || fail "$name: state $state"
  [ "$size" = "$want_size" ] || fail "$name: uploaded size $size, local $want_size"
  if [ "$digest" != - ] && [ "$digest" != "sha256:$want_sha" ]; then fail "$name: GitHub's digest $digest, local sha256:$want_sha"; fi
  gh api -H "Accept: application/octet-stream" "repos/$repo/releases/assets/$aid" > "verify-download/$name"
  got_sha=$(sha256sum "verify-download/$name" | cut -d' ' -f1)
  [ "$got_sha" = "$want_sha" ] || fail "$name: downloaded SHA-256 $got_sha, local $want_sha"
  echo "verified $name ($size bytes, sha256 $want_sha)"
done

# Publish and mark Latest, then check that GitHub agrees
[ "$(gh api -X PATCH "repos/$repo/releases/$id" -F draft=false -f make_latest=true --jq .draft)" = false ] ||
  fail "publishing release $id did not take"
latest=$(gh api "repos/$repo/releases/latest" --jq .tag_name) || fail "published $tag, but could not verify which release is Latest"
[ "$latest" = "$tag" ] || fail "published $tag, but the latest release is $latest"
# the tag GitHub created must be the commit this run was started for (annotated tags are followed to their commit)
read -r tag_type tag_sha < <(gh api "repos/$repo/git/ref/tags/$tag" --jq '[.object.type, .object.sha] | @tsv') ||
  fail "published $tag, but could not read the Git tag to verify its commit"
if [ "$tag_type" = tag ]; then tag_sha=$(gh api "repos/$repo/git/tags/$tag_sha" --jq .object.sha) || fail "published $tag, but could not resolve its annotated tag"; fi
[ "$tag_sha" = "$GITHUB_SHA" ] || fail "published $tag, but the tag points at $tag_sha, not the expected commit $GITHUB_SHA"
echo "Published [$tag](https://github.com/$repo/releases/tag/$tag)" >> "$summary"
echo "Published $tag"
