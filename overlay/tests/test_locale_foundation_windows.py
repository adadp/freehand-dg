"""Offline browser qualification of the shared locale foundation."""
import json

from test_delivery_guard_local import Composer
from test_track_a_windows import endpoint
from test_ws3_appearance import LANG, PANEL, READY, SETTINGS, THEMES, select, settled


def test_existing_locales_switch_without_replacing_conversation(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.eval("""setInput("Local draft 0042 / 日本語"); input.setSelectionRange(1, 5);
          view.files.push({name:"synthetic.txt",text:"synthetic"}); drawThumbs();
          window.localeSaved={session:view.session,cwd:view.cwd,files:view.files,pick:view.next,thumb:$("thumbs").firstElementChild};
          true""")
        p.eval("document.getElementById('settings').click(); true")
        menu = "document.querySelector('dialog.settings .settings-select')"
        p.wait_for("Boolean("+menu+"?.querySelector('option[value=appearance]'))")
        select(p, menu, "appearance")
        p.wait_for(READY)
        assert p.eval("Array.from(("+LANG+").options,x=>x.value)") == ["en", "zh", "he", "fr", "de", "it", "ja", "ru", "es", "ko", "pt", "pl", "nl", "zh-TW", "id", "tr", "uk", "vi", "ar", "hi"]
        for lang, tag, direction in (("he","he","rtl"),("zh","zh-CN","ltr"),("en","en","ltr"),
                                     ("zh","zh-CN","ltr"),("he","he","rtl"),("ko","ko","ltr"),("pt","pt-BR","ltr"),("pl","pl","ltr"),("nl","nl","ltr"),('zh-TW','zh-TW',"ltr"),('id','id',"ltr"),('tr','tr',"ltr"),('uk','uk',"ltr"),('vi','vi',"ltr"),('ar','ar','rtl'),('hi','hi','ltr'),("en","en","ltr")):
            select(p, LANG, lang, focus=True)
            p.wait_for("document.documentElement.lang === "+json.dumps(tag)+" && "+READY)
            settled(p)
            assert p.eval("document.documentElement.dir") == direction
            assert p.eval(LANG+".value") == lang
            assert p.eval("""input.value==='Local draft 0042 / 日本語' && input.selectionStart===1 &&
                input.selectionEnd===5 && view.session===localeSaved.session && view.cwd===localeSaved.cwd &&
                view.files===localeSaved.files && view.next===localeSaved.pick &&
                $("thumbs").firstElementChild===localeSaved.thumb""")
            assert p.eval("document.querySelector('#settings span').textContent") == p.eval(
                "window.freehandI18n.translate('Settings',document.documentElement.lang)||'Settings'")
        select(p, LANG, "zh")
        p.wait_for("document.documentElement.lang==='zh-CN'")
        assert p.eval("window.freehandStorage.flush()")
        ui.open()
        p.wait_for("document.documentElement.lang==='zh-CN'")
        assert p.eval("document.documentElement.dir") == "ltr"
        assert p.eval("document.querySelector('#settings span').textContent") == p.eval("window.freehandI18n.zh.Settings")
        assert not ui.provider.requests
    finally:
        ui.close()
