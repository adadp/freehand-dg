# SPDX-FileCopyrightText: 2026 ADADP AI LTD
# SPDX-License-Identifier: MIT
"""Freehand DG profile isolation; no real home, credentials or processes used."""
from pathlib import Path

from freehand import daemon, session, usercommands
from freehand.runtime import auth


def test_independent_default_home_preserves_old_profile(monkeypatch, tmp_path):
    profile = tmp_path / "user"
    profile.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: profile))
    monkeypatch.delenv("FREEHAND_HOME", raising=False)
    official = profile / ".freehand"
    official.mkdir()
    original = official / "synthetic.txt"
    original.write_bytes(b"official profile remains unchanged")
    assert auth.default_home() == profile / ".freehand-dg"
    assert auth.home() == auth.default_home()
    assert auth.Store().path == auth.default_home() / "auth.json"
    assert daemon.state_path() == auth.default_home() / "web.json"
    assert session.sessions_dir() == auth.default_home() / "sessions"
    assert usercommands.command_dirs(profile, project=False) == [auth.default_home() / "commands"]
    assert auth.Store().api_keys() == {}
    assert list(official.iterdir()) == [original]
    assert original.read_bytes() == b"official profile remains unchanged"


def test_explicit_home_and_project_local_conventions(monkeypatch, tmp_path):
    profile = tmp_path / "user"
    profile.mkdir()
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: profile))
    custom = tmp_path / "custom data"
    monkeypatch.setenv("FREEHAND_HOME", str(custom))
    monkeypatch.setattr(session, "git_root", lambda cwd: None)
    assert auth.home() == custom
    assert auth.Store().root == custom
    assert daemon.state_path() == custom / "web.json"
    assert usercommands.command_dirs(profile) == [custom / "commands"]
    assert session.skill_dirs(profile) == {custom / "skills": "freehand"}
    project = tmp_path / "project"
    project.mkdir()
    assert project / ".freehand" / "commands" in usercommands.command_dirs(project)
    assert session.skill_dirs(project)[project / ".freehand" / "skills"] == "project"
    assert not (profile / ".freehand").exists()
    assert not (profile / ".freehand-dg").exists()
