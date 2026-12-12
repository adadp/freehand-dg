#!/usr/bin/env node
// SPDX-FileCopyrightText: 2026 ADADP AI LTD
// SPDX-License-Identifier: MIT
//
// The version of the next Windows build of an upstream FreeHand tag:
//   v0.1.3        -> 0.1.3-win.<n>
//   v0.2.0-beta.1 -> 0.2.0-beta.1.win.<n>
// where <n> is one more than the highest n already released for that upstream version (1 for the first build).
// "win" sorts after alpha, beta, preview and rc, so a stable upstream's builds order after its prereleases'.
//
//   node scripts/next-version.js <upstream tag> [<existing release tag> ...]
//   node scripts/next-version.js --upstream-of <our release tag>
//
// With the repository's release list on stdin, one release per line as tab-separated tag, draft (true/false), id, url
// (gh api --paginate .../releases --jq '.[] | [.tag_name, (.draft|tostring), (.id|tostring), .html_url] | @tsv'):
//   node scripts/next-version.js --next <upstream tag>     the next version; exit 3 if an unresolved draft exists that is
//                                                          that upstream's, or that cannot be told apart from it (no tag, or
//                                                          a tag that is not <upstream>-win.<n>). A draft is never skipped past
//                                                          and never counts as released.
//   node scripts/next-version.js --status <upstream tag>   published | draft | new   (such drafts are listed on stderr;
//                                                          "draft" when there is no published release but one of them exists)
"use strict";

const SEMVER = /^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-([0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*))?$/;

function windowsBase(upstreamTag) {
  const version = String(upstreamTag).replace(/^v/, "");
  const match = SEMVER.exec(version);
  if (!match) throw new Error(`Not a SemVer upstream tag: ${upstreamTag}`);
  return match[4] ? `${version}.win.` : `${version}-win.`;
}

function nextVersion(upstreamTag, existingTags = []) {
  const base = windowsBase(upstreamTag);
  let highest = 0;
  for (const tag of existingTags) {
    const version = String(tag).replace(/^v/, "");
    if (version.startsWith(base) && /^\d+$/.test(version.slice(base.length))) {
      highest = Math.max(highest, Number(version.slice(base.length)));
    }
  }
  return `${base}${highest + 1}`;
}

function upstreamOf(ourTag) {
  const match = /^v?(.+?)[.-]win\.\d+$/.exec(String(ourTag));
  return match ? `v${match[1]}` : null;
}

// "tag<TAB>true|false<TAB>id<TAB>url" lines. Anything else is an error: a garbled list must not read as "no releases".
function parseReleases(text) {
  return String(text).split("\n").filter((line) => line.trim() !== "").map((line) => {
    const [tag, draft, id = "", url = ""] = line.replace(/\r$/, "").split("\t");
    if (draft !== "true" && draft !== "false") throw new Error(`Unreadable release list line: ${line}`);
    // only a draft may have no tag (GitHub can create one before its tag exists); a published release without one is garbled
    if (!tag && draft !== "true") throw new Error(`Unreadable release list line: ${line}`);
    return { tag, draft: draft === "true", id, url };
  });
}

// The upstream tag a release tag of ours was built from, or null when the tag is not <upstream>-win.<n> of a SemVer upstream.
function attributedUpstream(tag) {
  const upstream = upstreamOf(tag);
  return upstream && SEMVER.test(upstream.slice(1)) ? upstream : null;
}

// The releases built from one upstream tag, split into published ones and unresolved drafts. `stray` are drafts that
// belong to no upstream version (no tag, or a tag that is not <upstream>-win.<n>): they might be a build of this one, so
// they block it the same way. A draft of another upstream version does not.
function releasesOf(upstreamTag, releases) {
  const ours = releases.filter((r) => upstreamOf(r.tag) === upstreamTag);
  return {
    published: ours.filter((r) => !r.draft),
    drafts: ours.filter((r) => r.draft),
    stray: releases.filter((r) => r.draft && attributedUpstream(r.tag) === null),
  };
}

function describeDrafts(drafts) {
  return drafts.map((d) => `${d.tag || "(no tag)"}${d.id ? ` (id ${d.id})` : ""}${d.url ? ` ${d.url}` : ""}`).join("; ");
}

module.exports = { windowsBase, nextVersion, upstreamOf, parseReleases, releasesOf, describeDrafts };

if (require.main === module) {
  const [first, ...rest] = process.argv.slice(2);
  if (first === "--upstream-of") {
    const upstream = upstreamOf(rest[0]);
    if (!upstream) process.exit(1);
    console.log(upstream);
  } else if (first === "--next" || first === "--status") {
    const upstream = rest[0];
    if (!upstream) { console.error("usage: next-version.js " + first + " <upstream tag>  < release list"); process.exit(2); }
    let releases;
    try { releases = parseReleases(require("node:fs").readFileSync(0, "utf8")); } catch (error) { console.error(error.message); process.exit(2); }
    const { published, drafts: own, stray } = releasesOf(upstream, releases);
    const drafts = own.concat(stray);
    if (first === "--status") {
      if (drafts.length) console.error(`Unresolved draft release(s) for ${upstream}: ${describeDrafts(drafts)}`);
      console.log(published.length ? "published" : drafts.length ? "draft" : "new");
    } else if (drafts.length) {
      console.error(`Unresolved draft release(s) for ${upstream}: ${describeDrafts(drafts)}. Manual reconciliation is required: ` +
        "inspect the draft, then publish it or remove it yourself. Nothing was created, and no new version was allocated to get around it.");
      process.exit(3);
    } else {
      console.log(nextVersion(upstream, published.map((r) => r.tag)));
    }
  } else if (first) {
    console.log(nextVersion(first, rest.flatMap((value) => value.split(/\s+/)).filter(Boolean)));
  } else {
    console.error("usage: next-version.js <upstream tag> [existing tags...] | --upstream-of <tag>");
    process.exit(2);
  }
}
