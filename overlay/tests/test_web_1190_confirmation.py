"""#1190: real local browser confirmations and disposable Git remotes. No external PR is opened."""
import pytest

from freehand import gitflow
from test_gitflow import repo
from test_workbench import create, git
from test_web_workbench import start
import test_web_workbench as wb
from test_web_layout import workspace_menu
from test_web_snapshot_repositories import set_language

client = wb.client
chrome_page = wb.chrome_page


@pytest.mark.parametrize("language", ["en", "he", "pt"])
@pytest.mark.parametrize("action", ["push-pr", "pull"])
def test_1190_confirmation_destination(client, chrome_page, tmp_path, monkeypatch, language, action):
    page = chrome_page
    work, remote = client.hub.cwd, tmp_path / "remote.git"
    # The only unavailable external operation is PR creation; the fixture uses the real local push.
    monkeypatch.setattr(gitflow, "pull_request", lambda *args, **kwargs: None)
    real_which = gitflow.shutil.which
    monkeypatch.setattr(gitflow.shutil, "which", lambda name: None if name == "gh" else real_which(name))
    repo(work, remote)
    git(work, "switch", "-c", "feature", "--track", "origin/main")
    if action == "push-pr":
        git(work, "commit", "--allow-empty", "-m", "feature")
    else:
        git(work, "switch", "main")
        (work / "a.txt").write_text("update\\n")
        git(work, "commit", "-am", "remote update")
        git(work, "push", "origin", "main")
        git(work, "switch", "feature")
    requests = []
    def local_pr(root, title="", body="", expect=None):
        requests.append(expect)
        gitflow.push(root, expect=expect)
        return {"url": "", "created": False}
    monkeypatch.setattr(gitflow, "create_pr", local_pr)
    sid = create(client)
    before_remote = git(remote, "for-each-ref")
    before_head = git(work, "rev-parse", "HEAD").strip()
    start(page, client, sid)
    set_language(page, language)
    page.wait_for(f"document.documentElement.lang.startsWith('{language}')")
    page.eval("freehandPanels.refresh({pr:false})")
    page.wait_for(f"freehandPanels.summary()?.quick?.action === '{action}' && freehandPanels.summary().push_to === 'origin/feature' && freehandPanels.summary().upstream === 'origin/main'")

    def open_dialog():
        workspace_menu(page)
        page.wait_for("Boolean(document.querySelector('.workspace-overview .git-action'))")
        title = page.eval("document.querySelector('.workspace-overview .git-action').title")
        page.eval("document.querySelector('.workspace-overview .git-action').click()")
        page.wait_for("dialog.open && Boolean(dialog.querySelector('h2'))")
        heading = page.eval("dialog.querySelector('h2').textContent")
        detail = page.eval("dialog.querySelector('p').textContent")
        destination = "origin/feature" if action == "push-pr" else "origin/main"
        wrong = "origin/main" if action == "push-pr" else "origin/feature"
        assert destination in title and wrong not in title, title
        assert destination in detail and wrong not in detail, detail
        if action == "push-pr":
            assert heading == {"en":"Open a pull request?","he":"לפתוח Pull Request?","pt":"Abrir um pull request?"}[language]
            assert {"en":"feature is pushed","he":"נדחף אל","pt":"foi enviado para"}[language] in detail
            assert "main" in detail
        else:
            assert heading == {"en":"Pull?","he":"לבצע Pull?","pt":"Executar pull?"}[language]
            assert {"en":"Fast-forward","he":"קידום מהיר","pt":"Fazer fast-forward"}[language] in detail
        print(language, action, "tooltip:", title, "dialog:", heading, detail)

    open_dialog()
    page.eval("dialog.querySelector('.row button:first-child').click()")
    page.wait_for("!dialog.open")
    assert not requests and git(remote, "for-each-ref") == before_remote
    assert git(work, "rev-parse", "HEAD").strip() == before_head
    open_dialog()
    page.eval("dialog.querySelector('.row button:last-child').click()")
    page.wait_for("!dialog.open")
    if action == "push-pr":
        from repl_driver import wait_until
        wait_until(lambda: len(requests) == 1 and "refs/heads/feature" in git(remote, "for-each-ref"))
        assert requests == ["origin/feature"]
        assert git(remote, "rev-parse", "feature").strip() == before_head
        assert git(remote, "log", "-1", "--format=%s", "main").strip() == "initial"
        assert git(work, "rev-parse", "--abbrev-ref", "@{upstream}").strip() == "origin/feature"
    else:
        from repl_driver import wait_until
        target = git(remote, "rev-parse", "main").strip()
        wait_until(lambda: git(work, "rev-parse", "HEAD").strip() == target)
        assert not requests and git(remote, "for-each-ref") == before_remote
        assert git(work, "rev-parse", "--abbrev-ref", "@{upstream}").strip() == "origin/main"
    assert client.hub.controller(sid).agent.meta["model_calls"] == 0
    assert not page.exceptions
