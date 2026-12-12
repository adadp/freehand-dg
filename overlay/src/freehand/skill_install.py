"""Settings -> Skills -> Install: skills from a GitHub repository, a folder of one (…/tree/<branch>/<path>), or a
.zip on this computer (unofficial Windows port).

Every folder with a SKILL.md is a skill. Its front matter must name it and say what it is for: a name of lowercase
letters, digits, `-` and `_` (at most 40, starting with a letter or digit) and a description of at most 500
characters. The page shows what was found before anything is written; installing copies the whole folder (its
references and scripts too) to <Freehand home>/skills/<name> (%USERPROFILE%\\.freehand\\skills on Windows, or
FREEHAND_HOME). An archive entry that would land outside its folder, or that is a link, is refused.
"""
from __future__ import annotations

import io
import os
import re
import shutil
import stat
import tempfile
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request
import uuid
import zipfile
from pathlib import Path, PurePosixPath
from typing import Any

from freehand import __version__, session
from freehand.runtime import auth

SKILL_NAME = re.compile(r"[a-z0-9][a-z0-9_-]{0,39}")
MAX_ZIP = 40_000_000                    # what is downloaded or uploaded
MAX_UNPACKED = 200_000_000
MAX_FILES = 5000
MAX_SKILL = 50_000_000                  # one skill's folder
KEEP_S = 900.0                          # a preview is kept this long for its install
_GITHUB = re.compile(r"^https?://(?:www\.)?github\.com/([A-Za-z0-9_.-]+)/([A-Za-z0-9_.-]+?)(?:\.git)?"
                     r"(?:/(tree|blob)/(.+?))?/?$")
_previews: dict[str, tuple[float, bytes, dict[str, Any]]] = {}


class SkillError(ValueError):
    pass


def root() -> Path:
    return auth.home() / "skills"


# ---- getting the archive ------------------------------------------------------------------------------------------- #
def _download(url: str) -> bytes | None:
    req = urllib.request.Request(url, headers={"User-Agent": f"freehand/{__version__}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = resp.read(MAX_ZIP + 1)
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return None
        raise SkillError(f"GitHub answered HTTP {exc.code} for {url}") from None
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise SkillError(f"could not reach GitHub ({getattr(exc, 'reason', exc)})") from None
    if len(data) > MAX_ZIP:
        raise SkillError(f"the repository's archive is larger than {MAX_ZIP // 1_000_000} MB")
    return data


def parse_github(url: str) -> tuple[str, str, list[tuple[str, str]]]:
    """(owner, repo, [(ref, path inside the repository), …]): every way to read a tree/ or blob/ URL, since a branch
    name can hold slashes. Without a tree/ part: the default branch (HEAD), the whole repository."""
    m = _GITHUB.match(url.strip())
    if not m:
        raise SkillError("Give a GitHub URL: https://github.com/<owner>/<repo>, or …/tree/<branch>/<folder>.")
    owner, repo, kind, rest = m.groups()
    if not rest:
        return owner, repo, [("HEAD", "")]
    parts = [urllib.parse.unquote(p) for p in rest.split("/") if p]
    if kind == "blob" and parts and parts[-1].lower() == "skill.md":
        parts = parts[:-1]
    if any(p in ("..", ".") for p in parts):
        raise SkillError("That path is not allowed.")
    return owner, repo, [("/".join(parts[:i]), "/".join(parts[i:])) for i in range(1, len(parts) + 1)]


def fetch_github(url: str, download: Any = None) -> tuple[bytes, str, str]:
    """(the archive, the folder inside it to look in, where it came from). *download* is for tests."""
    download = download or _download
    owner, repo, ways = parse_github(url)
    for ref, sub in ways:
        quoted = urllib.parse.quote(ref, safe="")
        data = download(f"https://codeload.github.com/{owner}/{repo}/zip/{quoted}" if ref != "HEAD"
                        else f"https://github.com/{owner}/{repo}/archive/HEAD.zip")
        if data is not None:
            return data, sub, f"https://github.com/{owner}/{repo}" + (f"/tree/{ref}/{sub}".rstrip("/")
                                                                       if ref != "HEAD" else "")
    raise SkillError("GitHub has no such repository, branch or folder (or it is private).")


# ---- reading it ---------------------------------------------------------------------------------------------------- #
def _portable_component(part: str) -> bool:
    base = part.split(".", 1)[0].rstrip(" .").casefold()
    return (bool(part) and part not in (".", "..") and not part.endswith((" ", "."))
            and not any(ord(c) < 32 or c in '<>:"|?*\\/' for c in part)
            and not re.search(r"~[0-9]", part)
            and base not in {"con", "prn", "aux", "nul", "conin$", "conout$", "clock$"}
            and not re.fullmatch(r"(com|lpt)[0-9¹²³]", base)
            and part.casefold() != ".git")


def _safe_parts(name: str) -> tuple[str, ...]:
    """Reject ambiguous or non-portable archive paths before extracting anything."""
    parts = tuple(name.removesuffix("/").split("/"))
    if not all(_portable_component(p) for p in parts):
        raise SkillError(f"The archive has an unsafe path or name: {name[:200]}")
    return parts


def _path_key(parts: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(unicodedata.normalize("NFC", p).upper().lower() for p in parts)


def _is_link(info: zipfile.ZipInfo) -> bool:
    kind = stat.S_IFMT(info.external_attr >> 16)
    return (kind not in (0, stat.S_IFREG, stat.S_IFDIR)
            or bool(info.external_attr & 0x400))


def _is_reparse(path: Path) -> bool:
    try:
        info = path.lstat()
    except FileNotFoundError:
        return False
    return (stat.S_ISLNK(info.st_mode)
            or bool(getattr(info, "st_file_attributes", 0) & 0x400))


def _archive_entries(infos: list[zipfile.ZipInfo]) -> list[tuple[tuple[str, ...], zipfile.ZipInfo]]:
    entries = []
    seen = set()
    paths: dict[tuple[str, ...], tuple[tuple[str, ...], bool]] = {}
    for info in infos:
        parts = _safe_parts(info.orig_filename)
        if _is_link(info):
            raise SkillError(f"The archive has a link or special entry: {info.filename[:200]}")
        key = _path_key(parts)
        if key in seen:
            raise SkillError(f"The archive has duplicate destinations: {info.filename[:200]}")
        seen.add(key)
        for length in range(1, len(parts) + 1):
            prefix = parts[:length]
            folded = _path_key(prefix)
            directory = length < len(parts) or info.is_dir()
            previous = paths.get(folded)
            if previous is not None and previous != (prefix, directory):
                raise SkillError(f"The archive has conflicting paths: {info.filename[:200]}")
            paths[folded] = (prefix, directory)
        entries.append((parts, info))
    return entries


def scan(data: bytes, subpath: str = "", github: bool = False) -> list[dict[str, Any]]:
    """The skills in an archive (under *subpath*, a folder of the repository): one per outermost folder that has a
    SKILL.md, each with its name, description, files, size and anything wrong with it. *github*: an archive of a
    repository from GitHub, whose one top folder is left out of the paths."""
    try:
        archive = zipfile.ZipFile(io.BytesIO(data))
    except zipfile.BadZipFile:
        raise SkillError("That is not a .zip archive.") from None
    infos = archive.infolist()
    if len(infos) > MAX_FILES:
        raise SkillError(f"The archive has more than {MAX_FILES} files.")
    if sum(i.file_size for i in infos) > MAX_UNPACKED:
        raise SkillError(f"The archive unpacks to more than {MAX_UNPACKED // 1_000_000} MB.")
    entries = _archive_entries(infos)
    # GitHub's archives hold one folder, <repo>-<ref>, with the repository's own paths below it
    strip = 1 if github else 0
    want = tuple(p for p in PurePosixPath(subpath or "").parts if p not in ("", "."))
    skills_at = [parts[:-1] for parts, info in entries
                 if not info.is_dir() and parts[-1] == "SKILL.md" and len(parts) > strip
                 and parts[strip:-1][:len(want)] == want]
    skills_at = sorted(set(skills_at), key=len)
    outermost: list[tuple[str, ...]] = []
    for folder in skills_at:                        # a skill's own folders (examples of skills) stay part of it
        if not any(folder[:len(o)] == o for o in outermost):
            outermost.append(folder)
    found = []
    for folder in outermost:
        files = [(p, i) for p, i in entries if p[:len(folder)] == folder and not i.is_dir()]
        text = archive.read("/".join(folder + ("SKILL.md",))).decode("utf-8", "replace")
        meta = session.front_matter(text[:8000])
        name = (meta.get("name") or "").strip()
        description = " ".join((meta.get("description") or "").split())
        problems = []
        if not text.lstrip().startswith("---"):
            problems.append("SKILL.md does not open with front matter (--- name/description ---)")
        if not name:
            problems.append("the front matter has no name")
        elif not SKILL_NAME.fullmatch(name) or not _portable_component(name):
            problems.append("the name must be lowercase letters, digits, - or _ (at most 40, starting with a letter "
                            "or digit)")
        if not description:
            problems.append("the front matter has no description")
        elif len(description) > 500:
            problems.append(f"the description is {len(description)} characters; at most 500")
        size = sum(i.file_size for _, i in files)
        if size > MAX_SKILL:
            problems.append(f"the folder is larger than {MAX_SKILL // 1_000_000} MB")
        exists = not problems and (root() / name).exists()
        found.append({"folder": "/".join(folder[strip:]) or ".", "name": name, "description": description[:600],
                      "files": ["/".join(p[len(folder):]) for p, _ in files][:200], "count": len(files),
                      "bytes": size, "problems": problems, "exists": exists, "_folder": folder})
    for skill in found:
        if skill["name"] and sum(other["name"] == skill["name"] for other in found) > 1:
            skill["problems"].append("more than one skill has this name")
    return found


def _public(skill: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in skill.items() if not k.startswith("_")}


def preview(source: str, data: bytes | None = None, download: Any = None) -> dict[str, Any]:
    """Read a GitHub URL (or an uploaded archive, *data*) and say what would be installed. The archive is kept
    for KEEP_S under the returned id, for install()."""
    now = time.time()
    for key, (when, _, _) in list(_previews.items()):
        if now - when > KEEP_S:
            _previews.pop(key, None)
    if data is not None:
        if len(data) > MAX_ZIP:
            raise SkillError(f"Archives are limited to {MAX_ZIP // 1_000_000} MB.")
        sub, origin, github = "", source or "a .zip file", False
    else:
        data, sub, origin = fetch_github(source, download)
        github = True
    found = scan(data, sub, github)
    if not found:
        raise SkillError("No SKILL.md was found there.")
    key = uuid.uuid4().hex
    _previews[key] = (now, data, {"skills": found, "origin": origin})
    return {"id": key, "origin": origin, "skills": [_public(s) for s in found], "root": str(root())}


def install(preview_id: str, names: list[str], replace: bool = False) -> dict[str, Any]:
    """Unpack the chosen skills of a preview into the skills folder, each folder whole."""
    held = _previews.get(preview_id)
    if not held:
        raise SkillError("This preview has expired; read the source again.")
    when, data, held_info = held
    if time.time() - when > KEEP_S:
        _previews.pop(preview_id, None)
        raise SkillError("This preview has expired; read the source again.")
    chosen = [s for s in held_info["skills"] if s["name"] in set(names)]
    if not chosen:
        raise SkillError("Choose a skill to install.")
    bad = [s for s in chosen if s["problems"]]
    if bad:
        raise SkillError(f"{bad[0]['name'] or bad[0]['folder']} cannot be installed: {bad[0]['problems'][0]}.")
    target_root = root()
    target_root.mkdir(parents=True, exist_ok=True)
    if _is_reparse(target_root):
        raise SkillError("The skills folder is a link or reparse point.")
    archive = zipfile.ZipFile(io.BytesIO(data))
    done = []
    for skill in chosen:
        target = target_root / skill["name"]
        if _is_reparse(target):
            raise SkillError(f"{target} is a link; remove it yourself first.")
        if target.exists() and not target.is_dir():
            raise SkillError("The skill destination is not a folder.")
        if target.exists() and not replace:
            raise SkillError(f"A skill named {skill['name']} is installed already. Confirm replacing it.")
        folder = skill["_folder"]
        staging = Path(tempfile.mkdtemp(prefix=f".{skill['name']}.", dir=target_root))
        try:
            base = staging.resolve()
            for info in archive.infolist():
                parts = _safe_parts(info.filename)
                if parts[:len(folder)] != folder or _is_link(info):
                    continue
                rel = parts[len(folder):]
                if not rel:
                    continue
                dest = staging.joinpath(*rel)
                if not str(dest.resolve()).startswith(str(base) + os.sep):
                    raise SkillError(f"The archive has an unsafe path: {info.filename[:200]}")
                if info.is_dir():
                    dest.mkdir(parents=True, exist_ok=True)
                    continue
                dest.parent.mkdir(parents=True, exist_ok=True)
                with archive.open(info) as src, open(dest, "wb") as out:
                    shutil.copyfileobj(src, out)
            old = None
            if target.exists():
                if _is_reparse(target) or not target.is_dir():
                    raise SkillError("The skill destination changed during installation.")
                old = target_root / f".{skill['name']}.old-{uuid.uuid4().hex}"
                os.replace(target, old)
            try:
                os.replace(staging, target)
            except OSError:
                if old is not None:
                    try:
                        os.replace(old, target)
                    except OSError:
                        raise SkillError(f"Replacement failed; the original skill is preserved at {old}.") from None
                    raise SkillError("Replacement failed; the original skill was kept.") from None
                raise
            if old is not None:
                shutil.rmtree(old, ignore_errors=True)
        finally:
            if staging.exists():
                shutil.rmtree(staging, ignore_errors=True)
        done.append({"name": skill["name"], "path": str(target)})
    return {"installed": done, "origin": held_info["origin"]}


def remove(name: str) -> None:
    """Remove a skill of the person's own: its whole folder, not only SKILL.md."""
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,80}", name):
        raise SkillError("Use letters, numbers, dots, underscores or dashes for the skill name.")
    base = root().resolve()
    path = root() / name
    if path.is_symlink():
        path.unlink()                                  # a linked skill: the link goes, what it points at stays
        return
    if _is_reparse(path):
        raise SkillError("The skill is a reparse point; remove it yourself first.")
    if not path.exists():
        raise SkillError("That skill was not found.")
    if path.resolve().parent != base:
        raise SkillError("Invalid skill folder.")
    shutil.rmtree(path)
