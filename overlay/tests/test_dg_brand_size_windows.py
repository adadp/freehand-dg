"""Actual Chrome regression for Freehand DG's visible F proportions and seamless handoff."""
import base64
import os
from pathlib import Path
from test_delivery_guard_local import Composer
from test_track_a_windows import endpoint


def test_dg_visible_brand_proportions(endpoint, chrome_binary):
    ui = Composer(endpoint, chrome_binary)
    p = ui.page
    try:
        p.set_viewport(1450, 900)
        p.eval("view.overview.ready=true; log.replaceChildren(welcome(true));true")
        p.wait_for("Boolean(log.querySelector('.welcome-brand img')?.complete)")
        # Compare true painted ribbon stroke bounds, not the overall SVG box.
        result = p.eval("""(async()=> {
          const load=async u=>(await fetch(u)).text();
          const [up,dg]=await Promise.all([load('/logo-on-light.svg'),load('/freehand-dg-on-light.svg')]);
          function measure(src,width,height) {
            const root=document.createElement('div');
            root.style.cssText='position:absolute;left:-5000px;top:0;visibility:hidden';
            root.innerHTML=src;document.body.append(root);const svg=root.querySelector('svg');
            svg.style.width=width?width+'px':'auto';svg.style.height=height?height+'px':'auto';
            const r=svg.querySelector('.dg-ribbon');
            if (!r) {const box=svg.querySelector('path').getBoundingClientRect();root.remove();return box.height}
            const paths=[...r.querySelectorAll('g > path')].slice(0,3);
            const m=paths[0].getScreenCTM();const pad=4.5*Math.abs(m.d);
            const bounds=paths.map(n=>n.getBoundingClientRect());
            const top=Math.min(...bounds.map(x=>x.top))-pad,bottom=Math.max(...bounds.map(x=>x.bottom))+pad;
            root.remove();return bottom-top;
          }
          const side=[...document.querySelectorAll('#side .logo img')].find(x=>x.offsetWidth>0).getBoundingClientRect();
          const welcome=[...log.querySelectorAll('.welcome-brand img')].find(x=>x.offsetWidth>0).getBoundingClientRect();
          return {upSidebar:measure(up,null,27),dgSidebar:measure(dg,null,side.height),
                  upWelcome:measure(up,300,null),dgWelcome:measure(dg,welcome.width,null),sideWidth:side.width,welcomeWidth:welcome.width};
        })()""")
        print(result)
        assert abs(result["upSidebar"]-result["dgSidebar"]) < 0.75
        assert abs(result["upWelcome"]-result["dgWelcome"]) < 2
        assert result["sideWidth"] < 180
        if os.environ.get("FH_BRAND_SHOTS"):
            for theme in ("light", "dark", "cab-parchment", "omarchy"):
                p.eval(f"applyTheme('{theme}');log.replaceChildren(welcome(true));true")
                p.wait_for("Boolean(log.querySelector('.welcome-brand img')?.complete)")
                data=p.call("Page.captureScreenshot",{"format":"png"})
                (Path(os.environ["FH_BRAND_SHOTS"])/f"brand-{theme}.png").write_bytes(base64.b64decode(data["data"]))
        # A real startup animation, retaining the exact same landing geometry as the sidebar.
        p.call("Page.addScriptToEvaluateOnNewDocument",{"source":"Object.defineProperty(Navigator.prototype,'webdriver',{get:()=>false})"})
        p.eval("sessionStorage.clear();location.reload()")
        p.wait_for("Boolean(document.querySelector('#splash > svg .dg-ribbon'))")
        # The outer sizing rule must never resize the nested Ribbon independently.
        assert p.eval("getComputedStyle(document.querySelector('#splash > svg .dg-ribbon')).width==='auto'")
        p.wait_for("Number(document.querySelector('#splash .dg-splash-final')?.style.opacity)===1")
        paint=p.eval("""(()=>{const r=document.querySelector('#splash .dg-ribbon');
          const paths=[...r.querySelectorAll('g > path')].slice(0,3);
          const pad=4.5*Math.abs(paths[0].getScreenCTM().d), b=paths.map(x=>x.getBoundingClientRect());
          return Math.max(...b.map(r=>r.bottom))-Math.min(...b.map(r=>r.top))+2*pad})()""")
        print("Splash F height",paint)
        assert abs(paint-2*result["upWelcome"])<3
        if os.environ.get("FH_BRAND_SHOTS"):
            data=p.call("Page.captureScreenshot",{"format":"png"})
            (Path(os.environ["FH_BRAND_SHOTS"])/"brand-splash.png").write_bytes(base64.b64decode(data["data"]))
        p.wait_for("!document.getElementById('splash')",timeout=12)
        assert not p.exceptions, p.exceptions
        assert not ui.provider.requests
    finally:
        ui.close()
