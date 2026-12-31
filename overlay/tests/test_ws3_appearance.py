"""External Windows browser regression for the shipped Appearance panel."""
import json
import os

from test_delivery_guard_local import Composer
from test_track_a_windows import endpoint

PANEL="document.querySelector('.settings .workbench[data-section=appearance]')"
LANG=PANEL+".querySelector('select:last-of-type')"  # use option values rather than languages/aria below
LANG="[..."+PANEL+".querySelectorAll('select')].find(x=>[...x.options].map(o=>o.value).join()==='en,zh,he,fr,de,it,ja,ru,es,ko,pt,pl,nl,zh-TW,id,tr,uk,vi,ar,hi')"
THEME="[..."+PANEL+".querySelectorAll('select')].find(x=>[...x.options].some(o=>o.value==='omarchy'))"
SETTINGS="document.querySelector('.settings .settings-page')"
READY="Boolean("+PANEL+"?.querySelectorAll('select').length===4)"
AFTER=os.environ.get("FH_APPEARANCE_PHASE", "after")=="after"
THEMES=("light","dark","cab-parchment","omarchy")


def settled(p):
    p.eval("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(true))))")


def select(p, dom, value, focus=False):
    p.eval("(() => {const s="+dom+"; "+("s.focus({preventScroll:true}); " if focus else "")+
           "s.value="+json.dumps(value)+"; if(!s.value) throw Error('test choice missing');"
           "s.dispatchEvent(new Event('change',{bubbles:true})); return true;})()")


def snapshot(p):
    return p.eval("""(() => {
       const body = """+PANEL+""", l="""+LANG+""";
       return { text:body.innerText, headings:[...body.querySelectorAll('h3')].map(x=>x.textContent),
          options:[...body.querySelectorAll('select')].map(s=>[...s.options].map(o=>o.textContent)),
          values:[...body.querySelectorAll('select')].map(s=>s.value),
          focus:document.activeElement===l, top:"""+SETTINGS+""".scrollTop,
          lang:document.documentElement.lang,dir:document.documentElement.dir,
          nav:document.querySelector('#settings span').textContent, density:document.documentElement.dataset.density,
          palette:document.documentElement.dataset.palette||document.documentElement.dataset.theme};
    })()""")


def refresh(p):
    p.eval("window.freehandWorkbench.open('appearance').then(()=>true)")
    p.wait_for(READY)
    settled(p)


def test_localize_open_appearance(endpoint,chrome_binary):
    ui=Composer(endpoint,chrome_binary)
    try:
        p=ui.page
        p.call("Emulation.setDeviceMetricsOverride",{"width":1150,"height":430,"deviceScaleFactor":1,"mobile":False})
        p.eval("document.getElementById('settings').click(); true")
        menu="document.querySelector('dialog.settings .settings-select')"
        p.wait_for("Boolean("+menu+"?.querySelector('option[value=appearance]'))")
        select(p,menu,"appearance")
        p.wait_for(READY)
        p.eval(PANEL+".querySelectorAll('select')[1].value='serif'; "+PANEL+
               ".querySelectorAll('select')[1].dispatchEvent(new Event('change',{bubbles:true})); true")
        p.eval(PANEL+".querySelectorAll('select')[2].value='18'; "+PANEL+
               ".querySelectorAll('select')[2].dispatchEvent(new Event('change',{bubbles:true})); true")
        p.eval(PANEL+".querySelectorAll('.seg button')[1].click(); true")
        p.wait_for(READY)
        normalizations=("text","headings","options")
        steps=0
        for theme in THEMES:
            select(p,THEME,theme)
            p.wait_for("document.documentElement.dataset.palette === "+json.dumps(theme)
                if theme in ("cab-parchment","omarchy") else
                "document.documentElement.dataset.theme === "+json.dumps(theme)+" && !document.documentElement.dataset.palette")
            p.wait_for(READY)
            # Wait until persisted, then establish each locale's known-good content by redrawing it explicitly.
            p.wait_for("api('/api/settings').then(x=>x.values.web_theme === "+json.dumps(theme)+")")
            refresh(p)
            refs={}
            for lang in ("en","he"):
                select(p,LANG,lang)
                refresh(p)
                refs[lang]=snapshot(p)
                assert refs[lang]["values"]==[theme,"serif","18",lang],refs[lang]["values"]
                assert refs[lang]["density"]=="compact"
            assert refs["en"]["headings"]==["Theme and spacing","Text","Language"]
            assert refs["en"]["options"][0]==["System","Light","Dark","CAB Parchment","Omarchy (Tokyo Night)"]
            assert refs["en"]["text"]!=refs["he"]["text"] and refs["en"]["options"][0]!=refs["he"]["options"][0]
            for seq in (("en","he","en"),("he","en","he")):
                select(p,LANG,seq[0]);refresh(p)
                for previous,lang in zip(seq,seq[1:]):
                    p.eval(LANG+".focus({preventScroll:true}); "+SETTINGS+".scrollTop=170; true")
                    old=snapshot(p)
                    assert old["top"]>0 and old["focus"]
                    select(p,LANG,lang)
                    settled(p)
                    got=snapshot(p)
                    assert got["dir"]==("rtl" if lang=="he" else "ltr") and got["lang"]==lang
                    assert got["nav"]==refs[lang]["nav"]
                    assert got["values"]==[theme,"serif","18",lang]
                    assert got["palette"]==theme and got["density"]=="compact"
                    assert got["focus"] and abs(got["top"]-old["top"])<=1,(got["top"],old["top"])
                    matches=all(got[k]==refs[lang][k] for k in normalizations)
                    if AFTER:
                        assert matches,(theme,previous,lang,got["headings"],refs[lang]["headings"])
                    elif theme=="omarchy" and seq[0]==previous=="he" and lang=="en":
                        assert not matches and got["headings"]==refs["he"]["headings"]
                        assert got["options"][0]!=refs["en"]["options"][0]
                        assert "System follows your computer's light or dark setting" not in got["text"]
                    steps+=1
                    print(f"{theme} {previous}->{lang} (fresh {seq[0]}): localized={matches}; "
                          f"heading-mismatch={got['headings']!=refs[lang]['headings']}; focus active; "
                          f"scroll {old['top']}->{got['top']}; values and direction retained")
        assert steps==16 and not ui.provider.requests
    finally:
        ui.close()

def test_welcome_artwork_english_hebrew_all_themes(endpoint, chrome_binary):
    import hashlib
    ui = Composer(endpoint, chrome_binary)
    digests = {"en": "c2cf0d2b5c51051cbfa100cbc296a29b1a9768d9232376816df5b749e85474bf",
               "he": "0b023073d4c4e9f7f0cc00df8d3045b8a3b47cc7fa67fcce4709977dec790e7c"}
    try:
        p = ui.page
        p.eval("document.getElementById('settings').click(); true")
        menu = "document.querySelector('dialog.settings .settings-select')"
        p.wait_for("Boolean("+menu+"?.querySelector('option[value=appearance]'))")
        select(p, menu, "appearance")
        p.wait_for(READY)
        for theme in THEMES:
            select(p, THEME, theme)
            p.wait_for(READY)
            for lang in ("en", "he"):
                select(p, LANG, lang)
                p.wait_for(READY)
                p.eval("document.querySelector('.settings-close').click(); true")
                p.wait_for("!document.querySelector('dialog.settings[open]')")
                p.eval("view.overview.ready=true; log.replaceChildren(welcome(true)); true")
                p.wait_for("Boolean(log.querySelector('.welcome-tagline img')?.naturalWidth)")
                got = p.eval("""(async()=>{const img=log.querySelector('.welcome-tagline img');
                   return {svg:await fetch(img.src).then(r=>r.text()),src:img.src,
                     alt:img.alt,width:img.getBoundingClientRect().width,dir:document.documentElement.dir,
                     theme:document.documentElement.dataset.palette||document.documentElement.dataset.theme};})()""")
                assert got["src"].endswith("welcome-tagline-he.svg" if lang == "he" else "welcome-tagline.svg")
                assert got["theme"] == theme and got["dir"] == ("rtl" if lang == "he" else "ltr")
                assert got["alt"] and got["width"] > 0
                if lang == "he":
                    # The approved Gveret Levin outlines contain two separately shaped Latin glyphs.
                    # Inspect the actual rendered positions; an aria-label alone does not prove bidi order.
                    bounds = p.eval("""(async()=>{const text=await fetch(log.querySelector('.welcome-tagline img').src).then(r=>r.text());
                      const svg=new DOMParser().parseFromString(text,'image/svg+xml').documentElement;
                      svg.style.cssText='position:absolute;left:-10000px;visibility:hidden';document.body.append(svg);
                      const a=svg.querySelector('#latin-A').getBBox(),i=svg.querySelector('#latin-I').getBBox();
                      const result={a:a.x+a.width,i:i.x,aw:a.width,iw:i.width};svg.remove();return result;})()""")
                    assert bounds["aw"] > 0 and bounds["iw"] > 0 and bounds["a"] < bounds["i"], "AI must read left-to-right"
                assert hashlib.sha256(got["svg"].replace("\r\n", "\n").encode()).hexdigest() == digests[lang]
                if os.environ.get("FH_ARTWORK_SCREENSHOTS"):
                    import base64
                    from pathlib import Path
                    p.eval("new Promise(r=>setTimeout(()=>r(true), 450))")  # let dialog closing motion finish for the visual evidence
                    data = p.call("Page.captureScreenshot", {"format": "png"})
                    (Path(os.environ["FH_ARTWORK_SCREENSHOTS"]) / f"welcome-{theme}-{lang}.png").write_bytes(base64.b64decode(data["data"]))
                print(f"Approved visible artwork: {theme}/{lang}")
                p.eval("void openSettings('appearance'); true")
                p.wait_for(READY)
        assert not ui.provider.requests
    finally:
        ui.close()
