"""High-resolution captures for the help: general layout (imesc-layout.png) and the Savepoint panel
(imesc-essentials-savepoint.png, pre_8.png)."""
import os, base64, json
from pre_lib import *

OUT = os.path.join(HERE, "..", "figs", "survey")
R = Pre()
R.start()
S = 3


def shot(name, clip=None):
    kw = dict(format="png")
    if clip:
        kw["clip"] = dict(x=clip["x"], y=clip["y"], width=clip["w"], height=clip["h"], scale=1)
    s = R.app.cmd("Page.captureScreenshot", **kw)
    open(os.path.join(OUT, name), "wb").write(base64.b64decode(s["data"]))


RECT = "(function(e){if(!e) return null; const b=e.getBoundingClientRect(); return {x:b.x,y:b.y,w:b.width,h:b.height}})"
try:
    R.app.cmd("Emulation.setDeviceMetricsOverride", width=1366, height=611, deviceScaleFactor=S, mobile=False)
    R.app.idle(2500)
    R.app.cmd("Input.dispatchMouseEvent", type="mouseMoved", x=700, y=600)
    # layout: the main panel without the Welcome page (as in the 2024 figure)
    print('intro:', R.js("(function(){const t=document.getElementById('shiny-tab-menu_intro'); if(!t) return 'none'; [...t.children].forEach(e=>e.style.visibility='hidden'); return t.children.length})()"))
    R.app.idle(800)
    info = {"main": R.js(RECT + "(document.querySelector('.content-wrapper'))"),
            "side": R.js(RECT + "(document.querySelector('.main-sidebar'))"),
            "bar": R.js(RECT + "(document.getElementById('preproc-toolbar-radio_cogs'))")}
    shot("layout_app.png")
    R.js("(function(){const t=document.getElementById('shiny-tab-menu_intro'); if(t) [...t.children].forEach(e=>e.style.visibility='')})(); true")
    # savepoint panel
    R.create_example("araca"); R.app.idle(2000)
    R.tool("tool10"); R.app.idle(2500)
    R.app.cmd("Input.dispatchMouseEvent", type="mouseMoved", x=5, y=600)
    R.app.idle(800)
    info["sp_create"] = R.js(RECT + "([...document.querySelectorAll('*')].filter(e=>e.children.length<3 && /^\\s*Create a savepoint:?\\s*$/.test(e.innerText||''))[0])")
    info["sp_head"] = R.js(RECT + "([...document.querySelectorAll('*')].filter(e=>e.children.length==0 && (e.innerText||'').trim()=='Savepoint')[0])")
    shot("savepoint_app.png")
    json.dump(info, open(os.path.join(OUT, "layout_info.json"), "w"), indent=1)
    print(json.dumps(info, indent=1))
finally:
    R.close()
