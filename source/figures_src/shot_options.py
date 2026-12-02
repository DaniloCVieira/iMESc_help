"""High-resolution screenshot of the Options menu (Pre-processing tools) for the help (images/options.png)."""
import os, base64, json
from pre_lib import *

OUT = os.path.join(HERE, "..", "figs")
R = Pre()
R.start()
try:
    R.app.cmd("Emulation.setDeviceMetricsOverride", width=1400, height=1000, deviceScaleFactor=3, mobile=False)
    R.create_example("araca"); R.app.idle(2000)
    R.tool("tool2"); R.app.idle(2500)
    info = R.js("""(function(){
      const r=e=>{if(!e) return null; const b=e.getBoundingClientRect(); return {x:b.x,y:b.y,w:b.width,h:b.height}};
      const cog=document.querySelector('#preproc-toolbar-radio_cogs a[data-value="tool2"]');
      const items=[...document.querySelectorAll('[id^="preproc-toolbar-tool2-tool_kit_"]')].filter(e=>e.offsetParent);
      let menu=items.length? items[0].parentElement : null;
      while(menu && menu.getBoundingClientRect().height < items.length*20) menu=menu.parentElement;
      const bar=document.getElementById('preproc-toolbar-radio_cogs');
      return {cog:r(cog), bar:r(bar), menu:r(menu), n:items.length, first:r(items[0]), last:r(items[items.length-1]),
              texts:items.map(e=>e.innerText.trim()).slice(0,20)};
    })()""")
    print(json.dumps(info, indent=1))
    c = info["cog"]
    R.app.cmd("Input.dispatchMouseEvent", type="mouseMoved", x=c["x"] + c["w"] / 2, y=c["y"] + c["h"] / 2)
    R.app.idle(1500)
    s = R.app.cmd("Page.captureScreenshot", format="png")
    open(os.path.join(OUT, "options_full.png"), "wb").write(base64.b64decode(s["data"]))
    json.dump(info, open(os.path.join(OUT, "options_info.json"), "w"))
finally:
    R.close()
