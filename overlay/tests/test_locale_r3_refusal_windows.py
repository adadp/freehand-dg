"""The localization-only candidate must present an actual R3 refusal in the selected new language."""
import json
import pytest
from browser_ui import click, review_screenshots
from test_r3_restore_content import edited_fixture, prune, mutations, persisted, reopen
from test_server import project as project_fixture
from test_web_workbench import start
import test_web_e2e as e2e

project=project_fixture
chrome_page=e2e.chrome_page

EXPECTED = {
    "ko": "파일을 복원할 수 없습니다: 필요한 저장 내용을 사용할 수 없거나 손상되었습니다. 복원된 파일은 없습니다.",
    "pt": "Não foi possível restaurar os arquivos: O conteúdo salvo necessário está indisponível ou corrompido. Nenhum arquivo foi restaurado.",
    "pl": "Nie udało się przywrócić plików: Wymagana zapisana zawartość jest niedostępna lub uszkodzona. Nie przywrócono żadnych plików.",
    "nl": "De bestanden konden niet worden hersteld: Vereiste opgeslagen inhoud is niet beschikbaar of beschadigd. Er zijn geen bestanden hersteld.",
    "zh-TW": "無法還原檔案：所需的已儲存內容無法使用或已損壞。未還原任何檔案。",
    "id": "Berkas tidak dapat dipulihkan: Konten tersimpan yang diperlukan tidak tersedia atau rusak. Tidak ada berkas yang dipulihkan.",
    "tr": "Dosyalar geri yüklenemedi: gerekli kayıtlı içerik eksik veya bozuk. Hiçbir dosya geri yüklenmedi.",
    "uk": "Не вдалося відновити файли: не вдалося підготувати необхідний збережений вміст у тимчасовому сховищі. Жодного файлу не відновлено.",
    "vi": "Không thể khôi phục các tệp: Nội dung đã lưu cần thiết không khả dụng hoặc bị hỏng. Không có tệp nào được khôi phục.",
}

@pytest.mark.parametrize("language", list(EXPECTED))
def test_missing_saved_content_browser_refusal_preserves_state(project, chrome_page, monkeypatch, language):
    c, _, oid = edited_fixture(project)
    page = chrome_page
    start(page, project, c.dir.name)
    page.wait_for("view.stream?.readyState === EventSource.OPEN && sessionReady === null")
    page.eval("freehandLanguage("+json.dumps(language)+")")
    page.eval("void showChanges()")
    page.wait_for("Boolean(document.querySelector('.undo-these'))")
    click(page, ".undo-these")
    page.wait_for("dialog.open && Boolean(dialog.querySelector('.row button:last-child'))")
    # Delete only the disposable fixture's verified borrowed Git object, after the real confirmation is open.
    prune(c, oid)
    before = persisted(c)
    events = mutations(monkeypatch, c)
    click(page, "#dialog .row button:last-child")
    page.wait_for("!dialog.open && document.querySelector('#notice').textContent.includes("+json.dumps(EXPECTED[language])+")")
    assert not events
    assert persisted(c) == before
    assert persisted(reopen(project, c)) == before
    assert c.agent.meta["model_calls"] == 0
    assert not page.exceptions
    review_screenshots(page, "r3-missing-saved-content-refused-"+language)
