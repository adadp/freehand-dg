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
//   node scripts/next-version.js --next <upstream tag>     the next version; exit 3 if an unresolved draft of that upstream
//                                                          exists (it is never skipped past, and drafts never count as released)
//   node scripts/next-version.js --status <upstream tag>   published | draft | new   (drafts are listed on stderr)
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
    if (!tag || (draft !== "true" && draft !== "false")) throw new Error(`Unreadable release list line: ${line}`);
    return { tag, draft: draft === "true", id, url };
  });
}

// The releases built from one upstream tag, split into published ones and unresolved drafts.
function releasesOf(upstreamTag, releases) {
  const ours = releases.filter((r) => upstreamOf(r.tag) === upstreamTag);
  return { published: ours.filter((r) => !r.draft), drafts: ours.filter((r) => r.draft) };
}

function describeDrafts(drafts) {
  return drafts.map((d) => `${d.tag}${d.id ? ` (id ${d.id})` : ""}${d.url ? ` ${d.url}` : ""}`).join("; ");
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
    const { published, drafts } = releasesOf(upstream, releases);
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
