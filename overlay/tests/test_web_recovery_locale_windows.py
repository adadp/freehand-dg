"""Actual browser admission of localized pre/post mutation persistence failures."""
from pathlib import Path
import json
import pytest
from browser_ui import click, review_screenshots
from freehand.runtime import osutil
from test_r3_restore_content import edited_fixture, mutations, persisted, reopen, OLD, BORROWED, ADDED
from test_server import project as project_fixture
from test_web_workbench import start
import test_web_e2e as e2e

project = project_fixture
chrome_page = e2e.chrome_page

EXPECTED = {
  "ko": [
    "실행 취소 복구 기록을 저장하지 못했습니다. 복원된 파일이 없습니다.",
    "파일은 복원되었지만 실행 취소 기록을 완료하지 못했습니다. 다시 실행 취소하기 전에 작업 공간을 확인하세요. 복원을 반복하지 마세요."
  ],
  "pt": [
    "Não foi possível salvar o histórico de recuperação do Desfazer. Nenhum arquivo foi restaurado.",
    "Os arquivos foram restaurados, mas não foi possível finalizar o histórico do Desfazer. Confira o espaço de trabalho antes de desfazer novamente; não repita a restauração."
  ],
  "pl": [
    "Nie udało się zapisać historii odzyskiwania funkcji Cofnij. Nie przywrócono żadnych plików.",
    "Pliki zostały przywrócone, ale nie udało się zakończyć zapisu historii cofania. Sprawdź obszar roboczy przed kolejnym cofnięciem; nie powtarzaj przywracania."
  ],
  "nl": [
    "De herstelgeschiedenis van Ongedaan maken kon niet worden opgeslagen. Er zijn geen bestanden hersteld.",
    "De bestanden zijn hersteld, maar de geschiedenis van Ongedaan maken kon niet worden voltooid. Controleer de werkruimte voordat je opnieuw iets ongedaan maakt; herhaal het herstel niet."
  ]
}

@pytest.mark.parametrize("language", list(EXPECTED))
@pytest.mark.parametrize("fault", ["before-intent", "index-before"])
def test_recovery_warning_preserves_mutation_distinction(project, chrome_page, monkeypatch, language, fault):
    c, _, _ = edited_fixture(project)
    page = chrome_page
    start(page, project, c.dir.name)
    page.wait_for("view.stream?.readyState === EventSource.OPEN && sessionReady === null")
    page.eval("freehandLanguage("+json.dumps(language)+")")
    page.eval("void showChanges()")
    page.wait_for("Boolean(document.querySelector('.undo-these'))")
    click(page, ".undo-these")
    page.wait_for("dialog.open && Boolean(dialog.querySelector('.row button:last-child'))")
    before = persisted(c)
    events = mutations(monkeypatch, c)
    real = osutil.replace
    injected = []

    def replace(src, dst):
        target = Path(dst)
        if fault == "before-intent" and target == c.snaps.consumption:
            pending = json.loads(Path(src).read_text(encoding="utf-8"))["pending"]
            if pending and pending["stage"] == "prepared":
                injected.append("before-intent")
                raise OSError("synthetic intent publication failure")
        if fault == "index-before" and target == c.snaps.index:
            injected.append("index-before")
            raise OSError("synthetic index replacement failure")
        return real(src, dst)

    expected = EXPECTED[language][0 if fault == "before-intent" else 1]
    wrong = EXPECTED[language][1 if fault == "before-intent" else 0]
    with monkeypatch.context() as patch:
        patch.setattr(osutil, "replace", replace)
        click(page, "#dialog .row button:last-child")
        page.wait_for("!dialog.open && document.querySelector('#notice').textContent.includes("+json.dumps(expected)+")")
    notice = page.eval("document.querySelector('#notice').textContent")
    assert expected in notice and wrong not in notice, notice
    assert injected == [fault]
    after = persisted(c)
    if fault == "before-intent":
        assert not events and after == before
        assert c.snaps._consumption_state()["pending"] is None
    else:
        assert events
        expected_workspace = dict(before["workspace"])
        expected_workspace[BORROWED] = OLD
        expected_workspace.pop(ADDED)
        assert after["workspace"] == expected_workspace
        assert after["entries"] == before["entries"] and after["items"] == before["items"]
        assert c.snaps._consumption_state()["pending"] is not None
        events.clear()
        status, result = project.request(f"/api/sessions/{c.dir.name}/undo", {})
        assert status == 409 and "A prior file restore could not be finalized" in result["error"], result
        assert not events and persisted(c) == after
    assert persisted(reopen(project, c)) == after
    assert c.agent.meta["model_calls"] == 0 and not page.exceptions
    print(language, fault, notice)
    review_screenshots(page, "recovery-"+language+"-"+fault)
