"""Actual Windows Chrome qualification of the production twenty-locale registry."""
import base64
import json
import os
import re
from pathlib import Path

from freehand import server
from test_delivery_guard_local import Composer, change, message
from test_web_e2e import chrome_page
from test_workbench import client
from test_track_a_windows import endpoint
from test_ws3_appearance import PANEL, READY, SETTINGS, THEME, THEMES, select, settled

LANG = "[..." + PANEL + ".querySelectorAll('select')].find(x=>[...x.options].some(o=>o.value==='ja'))"


def assert_production_locales():
    text = (server.WEB / "locale-registry.js").read_text(encoding="utf-8")
    assert re.findall(r'id: "([a-zA-Z-]+)"[^\n]+enabled: true', text) == ["en","zh","he","fr","de","it","ja","ru","es","ko","pt","pl","nl","zh-TW","id","tr","uk","vi", "ar", "hi"]
    assert "enabled: false" not in text
    import zlib
    assert zlib.decompress(server.LANGUAGE_PACKS["/locale-registry.js"]) == text.encode("utf-8")


def test_pilot_actual_locale_switch(endpoint, chrome_binary, tmp_path, monkeypatch):
    assert_production_locales()
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.call("Emulation.setDeviceMetricsOverride", {"width": 1150, "height": 560, "deviceScaleFactor": 1, "mobile": False})
        p.eval("""setInput("Local draft 0042 / 日本語");input.setSelectionRange(1,5);
          view.files.push({name:"synthetic.txt",text:"synthetic"});drawThumbs();
          window.pilotSaved={session:view.session,cwd:view.cwd,files:view.files,next:view.next,thumb:$("thumbs").firstElementChild};true""")
        p.eval("void openSettings('appearance'); true")
        p.wait_for("Boolean(" + PANEL + ") && Boolean(" + LANG + ")")
        for theme in THEMES:
            select(p, THEME, theme)
            p.wait_for("Boolean(" + PANEL + ") && Boolean(" + LANG + ")")
            for lang, label, heading in (("de","Einstellungen","Design und Abstände"),("ja","設定","テーマと間隔")):
                select(p, LANG, lang, focus=True)
                p.wait_for("document.documentElement.lang===" + json.dumps(lang) + " && Boolean(" + PANEL + ") && Boolean(" + LANG + ")")
                settled(p)
                assert p.eval("document.documentElement.dir") == "ltr"
                assert p.eval("document.querySelector('#settings span').textContent") == label
                assert p.eval(PANEL+".querySelector('h3').textContent") == heading
                assert p.eval(THEME+".value") == theme
                assert p.eval("""input.value==='Local draft 0042 / 日本語' && input.selectionStart===1&&input.selectionEnd===5&&
                    view.session===pilotSaved.session&&view.cwd===pilotSaved.cwd&&view.files===pilotSaved.files&&
                    view.next===pilotSaved.next&&$("thumbs").firstElementChild===pilotSaved.thumb""")
                if os.environ.get("FH_PILOT_SCREENSHOTS"):
                    data=p.call("Page.captureScreenshot",{"format":"png"})
                    (Path(os.environ["FH_PILOT_SCREENSHOTS"])/f"appearance-{theme}-{lang}.png").write_bytes(base64.b64decode(data["data"]))
                print(theme, lang, "appearance, state and navigation passed")
        select(p, LANG, "he")
        p.wait_for("document.documentElement.dir==='rtl'")
        select(p, LANG, "ja")
        p.wait_for("document.documentElement.lang==='ja'&&document.documentElement.dir==='ltr'")
        p.eval("document.querySelector('.settings-close').click(); true")
        p.wait_for("!document.querySelector('dialog.settings[open]')")
        p.eval("""input.focus();input.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',isComposing:true,bubbles:true,cancelable:true}));true""")
        assert p.eval("input.value==='Local draft 0042 / 日本語'")
        assert not ui.provider.requests
        p.eval("view.files=[]; drawThumbs(); setInput(''); true")
        work=ui.send(message("work","pilot",change("correct"),order="LocalizationPilot"))
        verdict=ui.send(message("verify","pilot",{"candidate":work["local_operation"]["candidate"]},order="LocalizationPilot"))
        assert work["outcome"]=="FINISHED"
        assert verdict["local_operation"]["passed"] and verdict["acceptance"]=="HOLD"
        p.wait_for("Boolean(document.querySelector('.dg-receipt[data-dg-run=" + json.dumps(verdict["run"]) + "]'))")
        receipt = "document.querySelector('.dg-receipt[data-dg-run=" + json.dumps(verdict["run"]) + "]')"
        for lang, title in (("ja","Delivery Guard ホストの記録"),("de","Delivery Guard-Hostbeleg")):
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.wait_for(receipt+".querySelector('.dg-receipt-title').textContent==="+json.dumps(title))
            assert p.eval(receipt+".querySelector('.dg-outcome').textContent")=="FINISHED"
            assert "HOLD" in p.eval(receipt+".querySelector('.dg-hold').textContent")
            p.eval("setInput('');$('dg-composer-toggle').click();true")
            p.wait_for("dialog.open&&document.activeElement.dataset.mode==='probe'")
            assert p.eval("getComputedStyle(dialog.querySelector('pre')).direction")=="ltr"
            assert p.eval("dialog.querySelector('pre').textContent").startswith("/adadp-delivery-guard DG/1")
            p.call("Emulation.setDeviceMetricsOverride",{"width":320,"height":480,"deviceScaleFactor":1,"mobile":False})
            p.wait_for("dialog.getBoundingClientRect().right<=innerWidth")
            if os.environ.get("FH_PILOT_SCREENSHOTS"):
                data=p.call("Page.captureScreenshot",{"format":"png"})
                (Path(os.environ["FH_PILOT_SCREENSHOTS"])/f"guard-{lang}-narrow.png").write_bytes(base64.b64decode(data["data"]))
            p.eval("dialog.close();true")
            p.call("Emulation.setDeviceMetricsOverride",{"width":1150,"height":560,"deviceScaleFactor":1,"mobile":False})
        assert not ui.provider.requests
    finally:
        ui.close()

def test_pilot_welcome_and_evidence(endpoint, chrome_binary, tmp_path, monkeypatch):
    from test_delivery_guard_evidence import project, drawer_api, click_view

    assert_production_locales()
    root = project(endpoint, tmp_path)
    requirement = "Settings"
    seal = drawer_api(endpoint, endpoint[1], "seal", {"requirement":requirement,"scope":"Search","exclusions":"Appearance","files":["src/billing.py"]})["receipt"]
    assert seal["acceptance"] == "HOLD"
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.call("Emulation.setDeviceMetricsOverride",{"width":1150,"height":640,"deviceScaleFactor":1,"mobile":False})
        for lang, title, snippet in (
            ("de","Willkommen bei Freehand DG","Geben Sie Ihren KI-Agenten freie Hand."),
            ("ja","Freehand DG へようこそ","AIエージェントに自由を。"),
        ):
            p.eval("window.freehandLanguage("+json.dumps(lang)+");view.overview.ready=false;log.replaceChildren(welcome(true));true")
            p.wait_for("document.querySelector('.welcome-title')?.textContent==="+json.dumps(title))
            p.eval("view.overview.ready=true;log.replaceChildren(welcome(true));true")
            p.wait_for("document.querySelector('.welcome-tagline img')?.naturalWidth>0")
            got=p.eval("""(async()=>{const img=log.querySelector('.welcome-tagline img'),src=await fetch(img.src).then(r=>r.text());
                const svg=new DOMParser().parseFromString(src,'image/svg+xml').documentElement;
                svg.style.cssText='position:absolute;left:-10000px;visibility:hidden';document.body.append(svg);
                const vb=svg.viewBox.baseVal,boxes=[...svg.querySelectorAll('[data-localized-lettering] path')].map(t=>{const b=t.getBBox();return [b.x,b.y,b.width,b.height]});
                const result={alt:img.alt,src:img.src,boxes,vb:[vb.x,vb.y,vb.width,vb.height]};svg.remove();return result;})()""")
            assert got["src"].endswith("welcome-tagline-"+lang+".svg") and snippet in got["alt"]
            assert len(got["boxes"])==2
            x,y,w,h=got["vb"]
            for bx,by,bw,bh in got["boxes"]:
                assert bw>0 and bh>0 and bx>=x and by>=y and bx+bw<=x+w and by+bh<=y+h,got
            for theme in THEMES:
                p.eval("void openSettings('appearance');true")
                p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
                select(p,THEME,theme)
                p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
                select(p,LANG,lang)
                p.wait_for("document.documentElement.lang==="+json.dumps({"pt":"pt-BR","zh":"zh-CN"}.get(lang,lang)))
                assert p.eval(THEME+".value")==theme
                p.eval("document.querySelector('.settings-close').click();true")
                p.wait_for("!document.querySelector('dialog.settings[open]')")
                p.eval("view.overview.ready=true;log.replaceChildren(welcome(true));true")
                p.wait_for("document.querySelector('.welcome-tagline img')?.naturalWidth>0")
                assert p.eval("input.placeholder") == ("Stellen Sie eine Frage oder beschreiben Sie eine Aufgabe" if lang=="de" else "質問やタスクの内容を入力")
                p.eval("new Promise(r=>setTimeout(()=>r(true), 500))")
                if os.environ.get("FH_PILOT_SCREENSHOTS"):
                    data=p.call("Page.captureScreenshot",{"format":"png"})
                    (Path(os.environ["FH_PILOT_SCREENSHOTS"])/f"welcome-{theme}-{lang}.png").write_bytes(base64.b64decode(data["data"]))
            # The screenshot fixture normally disables motion; explicitly exercise the same animation in isolation.
            p.eval("Object.defineProperty(navigator,'webdriver',{configurable:true,get:()=>false});document.documentElement.classList.remove('splashing');log.replaceChildren(welcome(false));true")
            p.wait_for("Boolean(log.querySelector('.welcome-tagline .welcome-motion [data-localized-lettering][mask]'))")
            p.wait_for("!log.querySelector('.welcome-tagline.writing') && log.querySelector('.welcome-tagline img')?.naturalWidth>0")
        # Test actual Chromium composition events without installing a Windows input language.
        p.eval("setInput('');input.focus();window.imeEvents=[];for(const name of ['compositionstart','compositionupdate','compositionend']) input.addEventListener(name,e=>imeEvents.push([name,e.data]));true")
        p.call("Input.imeSetComposition",{"text":"にほんご","selectionStart":4,"selectionEnd":4})
        p.wait_for("imeEvents.some(x=>x[0]==='compositionstart')")
        p.call("Input.dispatchKeyEvent",{"type":"keyDown","key":"Enter","code":"Enter","windowsVirtualKeyCode":229,"nativeVirtualKeyCode":229})
        assert not ui.provider.requests
        p.call("Input.insertText",{"text":"日本語"})
        p.wait_for("input.value==='日本語'")
        assert p.eval("imeEvents.some(x=>x[0]==='compositionend')")
        assert not ui.provider.requests
        p.eval("setInput('');true")
        ui.open()
        click_view(p,seal["run"])
        for lang,label,pending in (("de","SHA-256 der Anforderung","Ausstehend"),("ja","要件の SHA-256","保留中"),
            ("fr","SHA-256 de l'exigence","En attente"),
            ("it","SHA-256 del requisito","In sospeso"),
            ("ru","SHA-256 требования","Ожидается"),
            ("es","SHA-256 del requisito","Pendiente"),
            ("zh","要求 SHA-256","待处理"),
            ("ko","요구 사항 SHA-256","대기 중"),
            ("pt","SHA-256 do requisito","Pendente"),
            ("pl","SHA-256 wymagania","Oczekujące"),
            ("nl","SHA-256 van vereiste","In afwachting")):
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.wait_for("Boolean(document.querySelector('#dg-evidence-panel .dg-ev-req'))")
            p.eval("document.querySelector('.dg-ev-details').open=true;true")
            p.wait_for("document.querySelector('#dg-evidence-panel').innerText.includes("+json.dumps(label)+")")
            expected_header={"de":"◇ Nachweise","ja":"◇ 証拠","fr":"◇ Preuves","it":"◇ Evidenze","ru":"◇ Доказательства","es":"◇ Evidencias","zh":"◇ 证据","ko":"◇ 증거","pt":"◇ Evidências","pl":"◇ Dowody","nl":"◇ Bewijs"}[lang]
            p.wait_for("document.querySelector('#dg-evidence-open')?.textContent==="+json.dumps(expected_header))
            assert requirement == p.eval("document.querySelector('#dg-evidence-panel .dg-ev-req').textContent")
            values=p.eval("[...document.querySelectorAll('#dg-evidence-panel bdi.raw')].map(x=>x.textContent)")
            assert "Search" in values and "Appearance" in values
            assert pending in p.eval("document.querySelector('#dg-evidence-panel .dg-ev-grid').innerText")
            policy_start={"de":"Genehmigungsrichtlinie", "ja":"承認方針", "fr":"Politique d’approbation", "it":"Politica di approvazione", "ru":"Политика одобрения", "es":"Política de aprobación", "zh":"批准策略","ko":"승인 정책","pt":"Política de aprovação","pl":"Polityka zatwierdzania","nl":"Goedkeuringsbeleid"}[lang]
            p.wait_for("document.querySelector('.dg-ev-policy')?.textContent.startsWith("+json.dumps(policy_start)+")")
            assert "HOLD" == seal["acceptance"]

            assert seal["evidence"]["fingerprints"]["requirement"] in p.eval("document.querySelector('.dg-ev-details').textContent")
            if os.environ.get("FH_PILOT_SCREENSHOTS"):
                data=p.call("Page.captureScreenshot",{"format":"png"})
                (Path(os.environ["FH_PILOT_SCREENSHOTS"])/f"evidence-{lang}.png").write_bytes(base64.b64decode(data["data"]))
        assert not ui.provider.requests and (root/"src/billing.py").read_text().startswith("def total")
    finally:
        ui.close()

def test_l3_core_locale_transitions(endpoint, chrome_binary, monkeypatch):
    """Test first catalog batch through actual Settings with production admission."""
    assert_production_locales()
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.call("Emulation.setDeviceMetricsOverride", {"width":1150,"height":560,"deviceScaleFactor":1,"mobile":False})
        p.eval("""setInput("Settings 0042");input.setSelectionRange(0,8);
          view.files.push({name:"Search.txt",text:"synthetic"});drawThumbs();
          window.l3state={session:view.session,cwd:view.cwd,files:view.files,next:view.next};true""")
        p.eval("void openSettings('appearance');true")
        p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
        for lang,label,heading in [
            ("fr","Paramètres","Thème et espacement"),
            ("it","Impostazioni","Tema e spaziatura"),
            ("ru","Настройки","Тема и интервалы"),
            ("es","Configuración","Tema y espaciado"),
            ("zh",None,"主题与间距"),
            ("he",None,None),
            ("ko","설정","테마 및 간격"),
            ("pt","Configurações","Tema e espaçamento"),
            ("pl","Ustawienia","Motyw i odstępy"),
            ("nl","Instellingen","Thema en tussenruimte"),
            ("en","Settings","Theme and spacing"),
        ]:
            select(p,LANG,lang,focus=True)
            tag={"zh":"zh-CN","pt":"pt-BR"}.get(lang,lang)
            p.wait_for("document.documentElement.lang==="+json.dumps(tag)+"&&Boolean("+PANEL+")&&Boolean("+LANG+")")
            settled(p)
            assert p.eval("document.documentElement.dir")==("rtl" if lang in ("he","ar") else "ltr")
            if label is not None:
                assert p.eval("document.querySelector('#settings span').textContent")==label
            if heading is not None:
                assert p.eval(PANEL+".querySelector('h3').textContent")==heading
            assert p.eval("input.value==='Settings 0042'&&input.selectionStart===0&&input.selectionEnd===8&&view.session===l3state.session&&view.cwd===l3state.cwd&&view.files===l3state.files&&view.next===l3state.next")
        p.eval("document.querySelector('.settings-close').click();true")
        p.wait_for("!document.querySelector('dialog.settings[open]')")
        assert not ui.provider.requests
    finally:
        ui.close()

def test_l3_navigation_and_git_locale(client, chrome_page, monkeypatch):
    """Actual read-only Git panel and session menu; raw names/code stay literal."""
    from test_web_workbench import start
    from test_workbench import create, git
    monkeypatch.setenv("GIT_OPTIONAL_LOCKS","0")
    assert_production_locales()
    sid=create(client)
    cwd=client.hub.cwd
    git(cwd,"init","-b","main")
    file=cwd/"Search.txt"
    file.write_bytes(b"Settings\n")
    git(cwd,"add",file.name)
    git(cwd,"commit","-m","Synthetic baseline")
    file.write_bytes(b"Archive\n")
    index=(cwd/".git"/"index").read_bytes()
    start(chrome_page,client,sid)
    p=chrome_page
    p.eval("setInput('Settings 0042');input.setSelectionRange(0,8);true")
    for lang, review, pin in [
        ("fr","Examiner le diff sélectionné","Épingler en haut"),
        ("de","Ausgewählten Diff prüfen","Oben anheften"),
        ("it","Esamina diff selezionato","Fissa in alto"),
        ("ja","選択した差分をレビュー","上部にピン留め"),
        ("ru","Проверить выбранную разницу","Закрепить вверху"),
        ("es","Revisar diff seleccionado","Fijar arriba"),
        ("ko","선택한 diff 검토","맨 위에 고정"),
        ("pt","Revisar diff selecionado","Fixar no topo"),
        ("pl","Sprawdź wybrany diff","Przypnij na górze"),
        ("nl","Geselecteerde diff beoordelen","Bovenaan vastmaken"),
    ]:
        p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
        p.wait_for("document.documentElement.lang==="+json.dumps({"pt":"pt-BR","zh":"zh-CN"}.get(lang,lang)))
        p.eval("freehandWorkbench.open('git')")
        p.wait_for("Boolean(document.querySelector('.git-files .wb-row.on'))")
        p.wait_for("Array.from(document.querySelectorAll('.wb-review button')).some(b=>b.textContent==="+json.dumps(review)+")")
        assert p.eval("document.querySelector('.git-files .file-name span:last-child').textContent")==file.name
        assert p.eval("document.querySelector('.git-files .git-st').textContent")=="M"
        assert p.eval("Array.from(document.querySelectorAll('.git-patch .d-del .d-text'),x=>x.textContent)")==["Settings"]
        assert p.eval("Array.from(document.querySelectorAll('.git-patch .d-add .d-text'),x=>x.textContent)")==["Archive"]
        assert p.eval("input.value==='Settings 0042'")
        p.eval("document.querySelector('#dialog').close();true")
        p.wait_for("!dialog.open")
        # Open the existing conversation menu, without executing any flag or deletion.
        p.eval("popMenu($('more'),sessionMenu(view.session,view.state?.title,{}));true")
        p.wait_for("Array.from(document.querySelectorAll('.pop button')).some(b=>b.textContent.trim()==="+json.dumps(pin)+")")
        p.eval("document.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}));true")
        # Existing pop menu dismisses on a click outside the menu.
        p.eval("document.querySelector('#head').click();true")
    assert (cwd/".git"/"index").read_bytes()==index
    assert file.read_bytes()==b"Archive\n"
    assert client.hub.controller(sid).agent.meta["model_calls"]==0
    assert not p.exceptions

def test_l3_models_locale_without_connection_or_model_change(endpoint, chrome_binary, monkeypatch):
    """Actual Settings Models panel. Switching display language is a presentation-only action."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
          window.l3models={session:view.session,next:view.next,files:view.files};true""")
        p.eval("void openSettings('account');true")
        p.wait_for("Boolean(document.querySelector('.models-hero .eyebrow'))&&Boolean(document.querySelector('.model-conn'))")
        model=p.eval("document.querySelector('.models-hero .raw').textContent")
        ids=p.eval("Array.from(document.querySelectorAll('.model-conn'),x=>x.dataset.connection)")
        assert ids and model
        for lang,heading,add in [
            ("fr","Vos connexions","Ajouter une connexion"),
            ("de","Ihre Verbindungen","Verbindung hinzufügen"),
            ("it","Le tue connessioni","Aggiungi connessione"),
            ("ja","接続一覧","接続を追加"),
            ("ru","Ваши подключения","Добавить подключение"),
            ("es","Tus conexiones","Añadir conexión"),
            ("ko","내 연결","연결 추가"),
            ("pt","Suas conexões","Adicionar conexão"),
            ("pl","Twoje połączenia","Dodaj połączenie"),
            ("nl","Je verbindingen","Verbinding toevoegen"),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.wait_for("document.querySelector('dialog.settings')?.innerText.includes("+json.dumps(heading)+")")
            p.wait_for("Array.from(document.querySelectorAll('dialog.settings button')).some(b=>b.textContent.trim()==="+json.dumps(add)+")")
            assert p.eval("document.querySelector('.models-hero .raw').textContent")==model
            assert p.eval("Array.from(document.querySelectorAll('.model-conn'),x=>x.dataset.connection)")==ids
            assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3models.session&&view.next===l3models.next&&view.files===l3models.files")
        p.eval("document.querySelector('.settings-close').click();true")
        p.wait_for("!document.querySelector('dialog.settings[open]')")
        assert not ui.provider.requests
    finally:
        ui.close()

def test_l3_usage_context_locale(endpoint, chrome_binary, monkeypatch):
    """Settings usage and context apply language without changing configuration or sending."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
          window.l3usage={session:view.session,next:view.next,files:view.files};true""")
        for lang,empty,compaction in [
            ("fr","Aucune dépense sur cette période.","Résumer automatiquement"),
            ("de","Keine Ausgaben in diesem Zeitraum.","Automatisch zusammenfassen"),
            ("it","Nessuna spesa in questo periodo.","Riepiloga automaticamente"),
            ("ja","この期間の支出はありません。","自動で要約する"),
            ("ru","За этот период расходов нет.","Автоматически суммировать"),
            ("es","No hay gastos en este período.","Resumir automáticamente"),
            ("ko","이 기간에 지출이 없습니다.","자동 요약"),
            ("pt","Nenhum gasto neste período.","Resumir automaticamente"),
            ("pl","Brak wydatków w tym okresie.","Podsumuj automatycznie"),
            ("nl","Geen uitgaven in deze periode.","Automatisch samenvatten"),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("void openSettings('usage');true")
            p.wait_for("document.querySelector('.usage-empty')?.textContent==="+json.dumps(empty))
            assert p.eval("document.querySelector('.usage-total b').textContent")==p.eval("'$'+new Intl.NumberFormat(document.documentElement.lang,{minimumFractionDigits:2,maximumFractionDigits:2}).format(0)")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
            p.eval("void openSettings('context');true")
            p.wait_for("document.querySelector('dialog.settings')?.innerText.includes("+json.dumps(compaction)+")")
            assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3usage.session&&view.next===l3usage.next&&view.files===l3usage.files")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
        assert not ui.provider.requests
    finally:
        ui.close()

def test_l3_tools_skills_locale(endpoint, chrome_binary, monkeypatch):
    """Read-only actual MCP and skill settings with no installs, server checks or model calls."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
          window.l3tools={session:view.session,next:view.next,files:view.files};true""")
        for lang,add,skills in [
            ("fr","Ajouter un serveur","Vos compétences"),
            ("de","Server hinzufügen","Ihre Skills"),
            ("it","Aggiungi un server","Le tue skill"),
            ("ja","サーバーを追加","あなたのスキル"),
            ("ru","Добавить сервер","Ваши навыки"),
            ("es","Añadir un servidor","Sus habilidades"),
            ("ko","서버 추가","내 스킬"),
            ("pt","Adicionar um servidor","Suas skills"),
            ("pl","Dodaj serwer","Twoje umiejętności"),
            ("nl","Een server toevoegen","Je skills"),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("void openSettings('mcp');true")
            p.wait_for("Array.from(document.querySelectorAll('dialog.settings h3')).some(h=>h.textContent==="+json.dumps(add)+")")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
            p.eval("void openSettings('skills');true")
            p.wait_for("document.querySelector('dialog.settings')?.innerText.includes("+json.dumps(skills)+")")
            assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3tools.session&&view.next===l3tools.next&&view.files===l3tools.files")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
        assert not ui.provider.requests
    finally:
        ui.close()


def test_l3_file_editor_preferences_locale(endpoint, chrome_binary, monkeypatch):
    """Actual default editor preference and a localized accessible label, preserving selections."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
          window.l3files={session:view.session,next:view.next,files:view.files};true""")
        for lang,label in [
            ("fr","Ouvrir les fichiers avec"),
            ("de","Dateien öffnen mit"),
            ("it","Apri file con"),
            ("ja","ファイルを開くアプリ"),
            ("ru","Открывать файлы в"),
            ("es","Abrir archivos con"),
            ("ko","파일을 열 앱"),
            ("pt","Abrir arquivos em"),
            ("pl","Otwórz pliki w"),
            ("nl","Bestanden openen in"),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("void openSettings('defaults');true")
            select_js="Array.from(document.querySelectorAll('dialog.settings select')).find(s=>s.getAttribute('aria-label')==="+json.dumps(label)+")"
            p.wait_for("Boolean("+select_js+")")
            assert p.eval("("+select_js+").value")=="code"
            assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3files.session&&view.next===l3files.next&&view.files===l3files.files")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
        assert not ui.provider.requests
    finally:
        ui.close()


def test_l3_activity_empty_locale(endpoint, chrome_binary, monkeypatch):
    """Actual Activity panel empty states remain distinct and never send or change a draft."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
          window.l3activity={session:view.session,next:view.next,files:view.files};true""")
        for lang,running,failed,unread in [
            ("fr","Aucune tâche en cours","Aucun échec","Tout est à jour"),
            ("de","Nichts läuft","Keine Fehler","Alles erledigt"),
            ("it","Nessuna attività in corso","Nessun errore","Tutto aggiornato"),
            ("ja","実行中の項目なし","失敗なし","すべて確認済み"),
            ("ru","Ничего не выполняется","Нет ошибок","Всё просмотрено"),
            ("es","Nada en ejecución","Nada ha fallado","Todo al día"),
            ("ko","실행 중인 항목 없음","실패 없음","모든 항목 확인 완료"),
            ("pt","Nada em execução","Nada falhou","Tudo em dia"),
            ("pl","Nic nie działa","Nic nie zawiodło","Wszystko na bieżąco"),
            ("nl","Niets actief","Niets mislukt","Alles bijgewerkt"),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("freehandWorkbench.open('tasks')")
            p.wait_for("Boolean(document.querySelector('.act-tabs [data-filter=running]'))")
            for tab,label in [("running",running),("failed",failed),("unread",unread)]:
                p.eval("document.querySelector('.act-tabs [data-filter="+tab+"]').click();true")
                p.wait_for("document.querySelector('.act-empty h3')?.textContent==="+json.dumps(label))
                assert not p.eval("Boolean(document.querySelector('.act-card:not(.leaving)'))")
                assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3activity.session&&view.next===l3activity.next&&view.files===l3activity.files")
        assert not ui.provider.requests
    finally:
        ui.close()


def test_l3_whitespace_labels_and_raw_values(endpoint, chrome_binary, monkeypatch):
    """Synthetic adjacent text nodes in the actual browser translator preserve separators and raw values."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        for lang,label in [
            ("fr","Périmètre : "),
            ("de","Umfang: "),
            ("it","Ambito: "),
            ("ja","範囲： "),
            ("ru","Объём: "),
            ("es","Alcance: "),
            ("zh","范围： "),
            ("ko","범위: "),
            ("pt","Escopo: "),
            ("pl","Zakres: "),
            ("nl","Scope: "),
            ("en","Scope: "),
        ]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("""(()=>{document.querySelector('#l3-scope-test')?.remove();
              const row=document.createElement('div');row.id='l3-scope-test';
              const b=document.createElement('bdi');b.className='raw';b.textContent='No conversations yet';
              row.append(document.createTextNode('Scope: '),b);
              document.querySelector('#side').append(row);return true;})()""")
            p.wait_for("document.querySelector('#l3-scope-test')?.firstChild.nodeValue==="+json.dumps(label))
            assert p.eval("document.querySelector('#l3-scope-test .raw').textContent")=="No conversations yet"
            assert p.eval("document.querySelector('#l3-scope-test').firstChild.nodeValue.endsWith(' ')")
        assert not ui.provider.requests
    finally:
        ui.close()

def test_l3_windows_dynamic_messages(endpoint, chrome_binary, monkeypatch):
    """Actual browser translator: dynamic statuses are localized and raw captured labels stay intact."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.eval("""setInput("Local draft 0042");input.setSelectionRange(0,5);
            window.l3dynamic={session:view.session,next:view.next,files:view.files};true""")
        for lang in ("fr","de","it","ja","ru","es","zh","ko","pt","pl","nl","zh-TW","id","tr","uk","vi","ar","hi","en"):
            p.eval("window.freehandLanguage("+json.dumps(lang)+");true")
            p.eval("""(()=>{document.querySelector('#l3-pattern-test')?.remove();
              const row=document.createElement('div');row.id='l3-pattern-test';
              const label=document.createElement('span');label.textContent='Unexpected interface error: E-0042';
              const raw=document.createElement('bdi');raw.className='raw';raw.textContent='Unexpected interface error: E-0042';
              const install=document.createElement('span');install.className='l3-install';install.textContent='Cannot be installed: E-0042';
              row.append(label,raw,install);document.querySelector('#side').append(row);return true;})()""")
            expected=p.eval("window.freehandI18n.translate('Unexpected interface error: E-0042',"+json.dumps(lang)+") || 'Unexpected interface error: E-0042'")
            assert expected.endswith("E-0042")
            if lang!="en":
                assert expected!="Unexpected interface error: E-0042"
            p.wait_for("document.querySelector('#l3-pattern-test span')?.textContent==="+json.dumps(expected))
            install_expected=p.eval("window.freehandI18n.translate('Cannot be installed: E-0042',"+json.dumps(lang)+") || 'Cannot be installed: E-0042'")
            assert install_expected.endswith("E-0042")
            if lang!="en":
                assert install_expected!="Cannot be installed: E-0042"
            p.wait_for("document.querySelector('#l3-pattern-test .l3-install')?.textContent==="+json.dumps(install_expected))
            assert p.eval("document.querySelector('#l3-pattern-test bdi').textContent")=="Unexpected interface error: E-0042"
            assert p.eval("input.value==='Local draft 0042'&&input.selectionStart===0&&input.selectionEnd===5&&view.session===l3dynamic.session&&view.next===l3dynamic.next&&view.files===l3dynamic.files")
        assert not ui.provider.requests
    finally:
        ui.close()

def test_full_welcome_artwork_nine_locales_four_themes(endpoint, chrome_binary, monkeypatch):
    """All welcome lettering renders as local vector outlines in the real browser, with exact language and no live calls."""
    import hashlib
    assert_production_locales()
    assert hashlib.sha256((server.WEB/"welcome-tagline.svg").read_bytes()).hexdigest()=="c2cf0d2b5c51051cbfa100cbc296a29b1a9768d9232376816df5b749e85474bf"
    assert hashlib.sha256((server.WEB/"welcome-tagline-he.svg").read_bytes()).hexdigest()=="0b023073d4c4e9f7f0cc00df8d3045b8a3b47cc7fa67fcce4709977dec790e7c"
    records=(
        ("en","en","Give your AI agents a free hand. Keep the final say."),
        ("he","he","תנו לסוכני ה־AI שלכם יד חופשית. המילה האחרונה היא שלכם."),
        ("fr","fr","Donnez carte blanche à vos agents IA. Gardez le dernier mot."),
        ("de","de","Geben Sie Ihren KI-Agenten freie Hand. Sie haben das letzte Wort."),
        ("it","it","Dai carta bianca ai tuoi agenti IA. A te l’ultima parola."),
        ("ja","ja","AIエージェントに自由を。 最終判断はあなたの手に。"),
        ("ru","ru","Дайте ИИ-агентам свободу действий. Последнее слово за вами."),
        ("es","es","Da rienda suelta a tus agentes de IA. Tú tienes la última palabra."),
        ("zh","zh-CN","让 AI 智能体放手去做。 最终由你拍板。"),
        ("ko","ko","AI 에이전트에게 자율성을 주세요. 최종 결정은 여러분의 몫입니다."),
        ("pt","pt-BR","Dê liberdade aos seus agentes de IA. A palavra final é sua."),
        ("pl","pl","Daj agentom AI wolną rękę. Ostatnie słowo należy do Ciebie."),
        ("nl","nl","Geef je AI-agenten de vrije hand. Jij hebt het laatste woord."),
        ('zh-TW','zh-TW','讓你的 AI 代理程式放手發揮。 最終決定權由你掌握。'),
        ('id','id','Beri agen AI Anda kebebasan. Tetap pegang keputusan akhir.'),
        ('tr','tr','Yapay zekâ ajanlarınıza özgürlük tanıyın. Son söz sizin olsun.'),
        ('uk','uk','Дайте своїм ШІ-агентам волю. Залиште останнє слово за собою.'),
        ('vi','vi','Trao quyền tự do cho các tác nhân AI. Giữ quyền quyết định cuối cùng.'),
        ("ar","ar","امنح وكلاء الذكاء الاصطناعي حرية التصرف. احتفظ بالكلمة الأخيرة."),
        ("hi","hi","अपने AI एजेंटों को खुली छूट दें। अंतिम निर्णय आपके हाथ में रहे।"),
    )
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    try:
        p.call("Emulation.setDeviceMetricsOverride",{"width":1150,"height":640,"deviceScaleFactor":1,"mobile":False})
        for theme in THEMES:
            p.eval("void openSettings('appearance');true")
            p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
            select(p,THEME,theme)
            p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
            p.eval("document.querySelector('.settings-close').click();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
            for lang,tag,alt in records:
                name="welcome-tagline.svg" if lang=="en" else "welcome-tagline-"+lang+".svg"
                assert "/"+name in server.STATIC
                p.eval("void openSettings('appearance');true")
                p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
                select(p,LANG,lang,focus=True)
                p.wait_for("document.documentElement.lang==="+json.dumps(tag)+"&&Boolean("+PANEL+")&&Boolean("+LANG+")")
                settled(p)
                assert p.eval(THEME+".value")==theme
                p.eval("document.querySelector('.settings-close').click();true")
                p.wait_for("!document.querySelector('dialog.settings[open]')")
                p.eval("view.overview.ready=true;log.replaceChildren(welcome(true));true")
                p.wait_for("document.documentElement.lang==="+json.dumps(tag)+"&&document.querySelector('.welcome-tagline img')?.naturalWidth>0")
                expected_placeholder=p.eval("window.freehandI18n.translate('Ask anything, or describe a task',"+json.dumps(lang)+")||'Ask anything, or describe a task'")
                assert p.eval("input.placeholder")==expected_placeholder
                expected_title=p.eval("window.freehandI18n.translate('New conversation',"+json.dumps(lang)+")||'New conversation'")
                assert p.eval("view.state?.title || document.querySelector('#title').textContent")==expected_title
                result=p.eval("""(async()=>{const img=log.querySelector('.welcome-tagline img'),src=await fetch(img.src).then(r=>r.text()),svg=new DOMParser().parseFromString(src,'image/svg+xml').documentElement;
                    svg.style.cssText='position:absolute;left:-10000px;visibility:hidden';document.body.append(svg);
                    const vb=svg.viewBox.baseVal,b=svg.getBBox(),r=img.getBoundingClientRect(),data={alt:img.alt,src:img.src,dir:document.documentElement.dir,
                    lang:svg.getAttribute('lang'),texts:svg.querySelectorAll('text').length,paths:svg.querySelectorAll('path').length,
                    outlinePaths:svg.querySelectorAll('[data-localized-lettering] path').length,unsafe:svg.querySelectorAll('script,image,foreignObject,style,link').length,
                    box:[b.x,b.y,b.width,b.height],vb:[vb.x,vb.y,vb.width,vb.height],width:r.width,height:r.height,visible:r.left>=0&&r.right<=innerWidth&&r.top>=0&&r.bottom<=innerHeight};
                    svg.remove();return data;})()""")
                assert result["src"].endswith("/"+name) and result["alt"]==alt,(lang,result["alt"])
                assert result["dir"]==("rtl" if lang in ("he","ar") else "ltr")
                assert result["paths"]>=1 and result["texts"]==0 and result["unsafe"]==0
                if lang not in ("en","he"):
                    assert result["lang"]==tag and result["outlinePaths"]==2
                x,y,w,h=result["vb"];bx,by,bw,bh=result["box"]
                assert bw>0 and bh>0 and bx>=x-.2 and by>=y-.2 and bx+bw<=x+w+.2 and by+bh<=y+h+.2,(lang,result)
                assert result["visible"] and result["width"]>100 and result["height"]>10,(lang,result)
                if os.environ.get("FH_FULL_LOCALE_SCREENSHOTS"):
                    p.eval("new Promise(r=>setTimeout(()=>r(true), 300))")
                    data=p.call("Page.captureScreenshot",{"format":"png"})
                    (Path(os.environ["FH_FULL_LOCALE_SCREENSHOTS"])/f"welcome-{theme}-{lang}.png").write_bytes(base64.b64decode(data["data"]))
                print("artwork",theme,lang,"passed")
        # Validate wipe/cleanup for every new outline asset with real motion, not the test harness's reduced-motion setting.
        for lang,tag,alt in records[1:]:
            p.eval("window.freehandLanguage("+json.dumps(lang)+");Object.defineProperty(navigator,'webdriver',{configurable:true,get:()=>false});document.documentElement.classList.remove('splashing');log.replaceChildren(welcome(false));true")
            p.wait_for("Boolean(log.querySelector('.welcome-tagline .welcome-motion [data-localized-lettering][mask]'))")
            p.wait_for("!log.querySelector('.welcome-tagline.writing') && log.querySelector('.welcome-tagline img')?.naturalWidth>0")
            assert p.eval("log.querySelector('.welcome-tagline img').alt")==alt
        assert not ui.provider.requests
    finally:
        ui.close()

def test_nine_locale_accessibility_and_persistence(endpoint, chrome_binary, monkeypatch):
    """Real Settings changes, keyboard focus/AX names, and a fresh document restore all twenty locale preferences."""
    assert_production_locales()
    ui=Composer(endpoint,chrome_binary)
    p=ui.page
    def ax_names():
        root=p.call("DOM.getDocument",{"depth":0})["root"]["nodeId"]
        nodes=p.call("DOM.querySelectorAll",{"nodeId":root,"selector":".settings .workbench[data-section=appearance] select"})["nodeIds"]
        assert len(nodes)==4
        names=[]
        for node in nodes:
            ax=p.call("Accessibility.getPartialAXTree",{"nodeId":node,"fetchRelatives":False})["nodes"][0]
            names.append(ax.get("name",{}).get("value",""))
        return names
    try:
        p.call("Emulation.setDeviceMetricsOverride",{"width":1150,"height":430,"deviceScaleFactor":1,"mobile":False})
        p.eval("""setInput("Local 0042 / 日本語 / עברית");input.setSelectionRange(1,5);
            view.files.push({name:"Settings",text:"0042"});drawThumbs();keepDraft();saveDrafts();true""")
        assert p.eval("window.freehandStorage.flush()")
        sid=p.eval("view.session")
        cwd=p.eval("view.cwd")
        model=p.eval("JSON.stringify(view.next)")
        for lang,tag in (("en","en"),("he","he"),("fr","fr"),("de","de"),("it","it"),("ja","ja"),("ru","ru"),("es","es"),("zh","zh-CN"),("ko","ko"),("pt","pt-BR"),("pl","pl"),("nl","nl"),('zh-TW','zh-TW'),('id','id'),('tr','tr'),('uk','uk'),('vi','vi'),('ar','ar'),('hi','hi')):
            p.eval("input.setSelectionRange(1,5);void openSettings('appearance');true")
            p.wait_for("Boolean("+PANEL+")&&Boolean("+LANG+")")
            assert p.eval("["+LANG+"][0].options.length")==20
            if lang=="en":
                p.eval(PANEL+".querySelectorAll('.seg button')[1].click();true")
                p.wait_for("document.documentElement.dataset.density==='compact'&&"+PANEL+".querySelectorAll('.seg button[aria-pressed=true]').length===1")
            p.eval("document.querySelector('.settings .settings-page').scrollTop=9999; true")
            top=p.eval("document.querySelector('.settings .settings-page').scrollTop")
            select(p,LANG,lang,focus=True)
            p.wait_for("document.documentElement.lang==="+json.dumps(tag)+"&&Boolean("+PANEL+")&&Boolean("+LANG+")")
            settled(p)
            assert p.eval(LANG+".value")==lang
            assert p.eval("document.activeElement==="+LANG)
            sc=p.eval("""(()=>{const n=document.querySelector('.settings .settings-page');return [n.scrollTop,n.scrollHeight-n.clientHeight]})()""")
            assert abs(sc[0]-min(top,sc[1]))<=1,(lang,top,sc)
            expected=p.eval("[...['Theme','Font','Font size','Language']].map(k=>window.freehandI18n.translate(k,"+json.dumps(lang)+")||k)")
            assert ax_names()==expected,(lang,ax_names(),expected)
            density=p.eval(PANEL+".querySelector('.seg').getAttribute('aria-label')")
            expected_density=p.eval("window.freehandI18n.translate('Density',"+json.dumps(lang)+")||'Density'")
            assert density==expected_density
            assert p.eval(PANEL+".querySelector('.seg').getAttribute('role')")=="group"
            assert p.eval("Array.from("+PANEL+".querySelectorAll('.seg button'),x=>x.getAttribute('aria-pressed'))")==["false","true"]
            assert p.eval("document.documentElement.dataset.density")=="compact"
            assert p.eval("input.value==='Local 0042 / 日本語 / עברית'&&input.selectionStart===1&&input.selectionEnd===5")
            assert p.eval("view.session")==sid and p.eval("view.cwd")==cwd and p.eval("JSON.stringify(view.next)")==model
            assert p.eval("view.files.length===1&&view.files[0].name==='Settings'&&view.files[0].text==='0042'")
            p.eval("document.querySelector('.settings-close').click();keepDraft();saveDrafts();true")
            p.wait_for("!document.querySelector('dialog.settings[open]')")
            assert p.eval("window.freehandStorage.flush()")
            ui.open()
            p.wait_for("document.documentElement.lang==="+json.dumps(tag))
            assert p.eval("document.documentElement.dir")==("rtl" if lang in ("he","ar") else "ltr")
            assert p.eval("view.session")==sid and p.eval("view.cwd")==cwd and p.eval("JSON.stringify(view.next)")==model
            assert p.eval("input.value==='Local 0042 / 日本語 / עברית'&&view.files.length===1&&view.files[0].name==='Settings'&&view.files[0].text==='0042'")
            assert p.eval("JSON.parse(localStorage.getItem('freehand.appearance')).language")==lang
            assert p.eval("document.documentElement.dataset.density")=="compact"
            expected_ph=p.eval("window.freehandI18n.translate('Ask anything, or describe a task',"+json.dumps(lang)+")||'Ask anything, or describe a task'")
            assert p.eval("input.placeholder")==expected_ph
            print("AX and reload persistence",lang,"passed")
        assert not ui.provider.requests
    finally:
        ui.close()


def test_language_selector_autonyms_remain_literal(endpoint, chrome_binary):
    """Language navigation must remain readable in every selected locale."""
    assert_production_locales()
    expected = [
        ["en", "English"], ["zh", "\u7b80\u4f53\u4e2d\u6587 \u00b7 Simplified Chinese"],
        ["he", "\u05e2\u05d1\u05e8\u05d9\u05ea \u00b7 Hebrew"], ["fr", "Fran\u00e7ais \u00b7 French"],
        ["de", "Deutsch \u00b7 German"], ["it", "Italiano \u00b7 Italian"], ["ja", "\u65e5\u672c\u8a9e \u00b7 Japanese"],
        ["ru", "\u0420\u0443\u0441\u0441\u043a\u0438\u0439 \u00b7 Russian"], ["es", "Espa\u00f1ol \u00b7 Spanish"],
        ["ko","한국어 · Korean"], ["pt","Português · Portuguese"], ["pl","Polski · Polish"], ["nl","Nederlands · Dutch"],
        ["zh-TW","繁體中文 · Traditional Chinese"], ["id","Bahasa Indonesia · Indonesian"], ["tr","Türkçe · Turkish"], ["uk","Українська · Ukrainian"], ["vi","Tiếng Việt · Vietnamese"],
        ["ar","العربية · Arabic"], ["hi","हिन्दी · Hindi"],
    ]
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.eval("void openSettings('appearance'); true")
        p.wait_for("Boolean(" + PANEL + ") && Boolean(" + LANG + ")")
        for lang in ("ja", "he", "zh", "fr", "de", "it", "ru", "es", "ko", "pt", "pl", "nl", "zh-TW", "id", "tr", "uk", "vi", "ar", "hi", "en"):
            select(p, LANG, lang, focus=True)
            tag = {"zh":"zh-CN","pt":"pt-BR"}.get(lang,lang)
            p.wait_for("document.documentElement.lang===" + json.dumps(tag) +
                       "&&Boolean(" + PANEL + ")&&Boolean(" + LANG + ")")
            settled(p)
            assert p.eval("Array.from(" + LANG + ".options,o=>[o.value,o.textContent])") == expected, lang
            assert p.eval(LANG + ".value") == lang
            assert p.eval("document.activeElement===" + LANG)
            assert p.eval(LANG + ".getAttribute('aria-label')") == p.eval(
                "window.freehandI18n.translate('Language'," + json.dumps(lang) + ")||'Language'")
        assert not ui.provider.requests
    finally:
        ui.close()
