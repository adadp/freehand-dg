"""Exercise the actual Git > Changes selection against a disposable Git repository."""
import base64
import json
import os
from pathlib import Path

from test_web_e2e import chrome_page
from test_web_workbench import start
from test_workbench import client, create, git


def exercise_untracked(page, cwd):
    git(cwd, "init", "-b", "main")
    tracked = cwd / "tracked.txt"
    tracked.write_bytes(b"synthetic baseline\n")
    git(cwd, "add", "tracked.txt")
    git(cwd, "commit", "-m", "Synthetic baseline")

    tracked.write_bytes(b"synthetic change\n")
    (cwd / "staged.txt").write_bytes(b"synthetic staged\n")
    git(cwd, "add", "staged.txt")
    files = {
        "added.txt": b"synthetic untracked",
        "multiline.txt": "first\r\n\r\nשלום\r\n++ example\r\n<b>text</b>\r\n".encode(),
        "empty.txt": b"",
        "binary.bin": b"\xff\xfe\x00",
        "truncated.txt": b"x" * 400_001,
        "truncated-after-newline.txt": b"x" * 399_998 + b"\nz",
        "oversize.txt": b"x" * 1_000_001,
    }
    for name, body in files.items():
        (cwd / name).write_bytes(body)
    initial = {p: p.read_bytes() for p in cwd.glob("*") if p.is_file()}
    index = (cwd / ".git" / "index").read_bytes()
    patch = ".git-patch"

    def open_git():
        page.eval("freehandWorkbench.open('git')")
        page.wait_for("Boolean(document.querySelector('.git-files .wb-row.on'))")

    def pick(name, staged=False, wait=True):
        selector = ".git-files [data-path=" + json.dumps(name) + "] "
        page.eval(f"document.querySelector({json.dumps(selector + ('button:last-child' if staged else '.file-name'))}).click()")
        if wait:
            page.wait_for(f"document.querySelector({json.dumps(selector.strip())})?.classList.contains('on')")

    def content(selector):
        return page.eval(f"[...document.querySelectorAll({json.dumps(selector)})].map(x=>x.textContent)")

    def added_line():
        assert content(patch + " .d-add .d-num") == ["1"]
        assert content(patch + " .d-add .d-text") == ["synthetic untracked"]
        assert not content(patch + " .d-del")

    def close_git():
        page.eval("document.querySelector('#dialog').close()")

    open_git()
    assert content(".git-files [data-path='tracked.txt'] .git-st") == ["M"]
    assert content(".git-files [data-path='added.txt'] .git-st") == ["??"]
    pick("tracked.txt")
    assert content(patch + " .d-del .d-text") == ["synthetic baseline"]
    assert content(patch + " .d-add .d-text") == ["synthetic change"]
    pick("added.txt")
    added_line()
    for _ in range(2):
        page.eval("freehandWorkbench.open('git')")
        page.wait_for("Boolean(document.querySelector('.git-files [data-path=\"added.txt\"].on'))")
        added_line()
    page.eval("[...document.querySelectorAll('.wb-review button')].find(b=>b.textContent==='Preview').click()")
    page.wait_for("view.drawer === 'files' && activeFile?.data?.text === 'synthetic untracked'")
    close_git()
    open_git()
    pick("tracked.txt")
    assert content(patch + " .d-del .d-text") == ["synthetic baseline"]
    pick("added.txt")
    added_line()
    pick("multiline.txt")
    assert content(patch + " .d-add .d-num") == ["1", "2", "3", "4", "5"]
    lines = content(patch + " .d-add .d-text")
    assert len(lines) == 5 and lines[0] == "first" and not lines[1].strip()
    assert lines[2:] == ["שלום", "++ example", "<b>text</b>"]
    assert not content(patch + " .d-text b")
    pick("empty.txt")
    assert content(patch) == ["No textual difference."]
    pick("binary.bin")
    assert content(patch) == ["Binary file. Open the file preview instead."]
    pick("truncated.txt")
    assert content(patch + " .d-add .d-text") == ["x" * 399_999]
    assert "Diff truncated" in content(patch)[0]
    pick("truncated-after-newline.txt")
    assert content(patch + " .d-add .d-num") == ["1"]
    assert "Diff truncated" in content(patch)[0]
    pick("oversize.txt", wait=False)
    page.wait_for("document.body.textContent.includes('This file is too large to show as a diff.')")
    pick("staged.txt", staged=True)
    assert content(patch + " .d-add .d-text") == ["synthetic staged"]
    for _ in range(2):
        page.eval("freehandWorkbench.open('git')")
        page.wait_for("Boolean(document.querySelector('.git-files [data-path=\"staged.txt\"].on'))")
        assert content(patch + " .d-add .d-text") == ["synthetic staged"]
    pick("added.txt")
    (cwd / "added.txt").unlink()
    try:
        page.eval("freehandWorkbench.open('git')")
        page.wait_for("document.querySelector('.wb-review')?.textContent.includes('Selected change is no longer available.')")
        assert not content(patch + " .d-add")
    finally:
        (cwd / "added.txt").write_bytes(files["added.txt"])
    page.eval("freehandWorkbench.open('git')")
    page.wait_for("Boolean(document.querySelector('.git-files [data-path=\"added.txt\"].on'))")

    pick("tracked.txt")
    assert content(patch + " .d-add .d-text") == ["synthetic change"]
    assert content(patch + " .d-del .d-text") == ["synthetic baseline"]
    assert "synthetic untracked" not in content(patch)[0]

    close_git()
    page.eval("window.freehandLanguage('he'); true")
    page.wait_for("document.documentElement.dir === 'rtl'")
    open_git()
    pick("binary.bin")
    assert content(patch) == ["קובץ בינארי. פתחו את התצוגה המקדימה של הקובץ במקום זאת."]
    pick("multiline.txt")
    assert content(patch + " .d-add .d-num") == ["1", "2", "3", "4", "5"]
    assert content(patch + " .d-add .d-text")[2:] == ["שלום", "++ example", "<b>text</b>"]
    target = os.environ.get("FREEHAND_GIT_F01_SCREENSHOT")
    if target:
        clip = page.eval("""(() => {
            const r=document.querySelector('.git-patch').getBoundingClientRect();
            return {x:Math.max(0,r.x),y:Math.max(0,r.y),
                    width:Math.min(r.width,innerWidth-r.x),height:Math.min(r.height,innerHeight-r.y),scale:1};
        })()""")
        image = page.call("Page.captureScreenshot", {"format": "png", "clip": clip})
        Path(target).write_bytes(base64.b64decode(image["data"]))
    assert (cwd / ".git" / "index").read_bytes() == index
    assert {p: p.read_bytes() for p in cwd.glob("*") if p.is_file()} == initial


def test_git_changes_renders_untracked_text_without_patch_headers(client, chrome_page, monkeypatch):
    # Disable optional index stat refresh in the fixture so Git status cannot rewrite index bookkeeping.
    monkeypatch.setenv("GIT_OPTIONAL_LOCKS", "0")
    sid = create(client)
    start(chrome_page, client, sid)
    exercise_untracked(chrome_page, client.hub.cwd)
    assert client.hub.controller(sid).agent.meta["model_calls"] == 0
    assert not chrome_page.exceptions
