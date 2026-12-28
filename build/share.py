"""Makes the pictures shown when a link is shared (WhatsApp, Facebook...), one per page, 1200 x 630.
Run:  python3 build/share.py TOWER_RENDERS FACADE_RENDERS   (folders made by tower.py and facade3d.py; needs node with playwright, and pillow)"""
import sys, os, subprocess, tempfile
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); A = "file://" + ROOT + "/assets/"; t, f = ("file://" + os.path.abspath(p) for p in sys.argv[1:3])
CSS = f"""@font-face{{font-family:U;src:url({A}fonts/urbanist-latin.woff2);font-weight:100 900}}*{{margin:0;box-sizing:border-box}}body{{width:1200px;height:630px;overflow:hidden;font:700 30px U;position:relative}}
.p{{position:absolute;inset:0 0 170px;overflow:hidden}}.b{{position:absolute;left:0;right:0;bottom:0;height:170px;display:flex;align-items:center;justify-content:center}}.p img{{position:absolute}}"""
tower = lambda k: f'<img src="{t}/{k}.png" style="width:660px;left:222px;top:-88px">'
PAGES = dict(
    home=f'<div class="p" style="background:linear-gradient(#2b2438,#7a4238 85%)">{tower("night")}</div><div class="b" style="background:linear-gradient(90deg,#a5481a 50%,#b02510 50%);flex-direction:column;gap:16px;color:#fff"><img src="{A}img/alfab-word-white.svg" style="width:400px"><div style="display:grid;grid-template-columns:1fr 1fr;width:600px;text-align:center;font-size:27px"><span>Creations</span><span>Marketing &amp; Sales</span></div></div>',
    creations=f'<div class="p" style="background:linear-gradient(#b3cddf,#eceeee)">{tower("done")}</div><div class="b" style="background:#fff"><img src="{A}img/alfab-logo.svg" style="height:104px"></div>',
    marketing='<div class="p" style="display:flex;gap:6px;background:#fff">' + "".join(f'<div style="flex:1;position:relative;overflow:hidden"><img src="{f}/acp-{c}.png" style="height:460px;left:-78px"></div>' for c in ("silver", "red", "white")) + f'</div><div class="b" style="background:#fff"><img src="{A}img/alfab-marketing-logo.svg" style="height:104px"></div>')
d = tempfile.mkdtemp()
for k, h in PAGES.items(): open(f"{d}/{k}.html", "w").write(f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{h}")
js = "const{chromium}=require('playwright');(async()=>{const b=await chromium.launch();const g=await b.newPage({viewport:{width:1200,height:630}});for(const k of %s){await g.goto('file://%s/'+k+'.html');await g.evaluate(()=>document.fonts.ready);await g.screenshot({path:'%s/'+k+'.png'})}await b.close()})()" % (list(PAGES), d, d)
subprocess.run(["node", "-e", js], check=True); os.makedirs(ROOT + "/assets/share", exist_ok=True)
for k in PAGES: Image.open(f"{d}/{k}.png").convert("RGB").save(f"{ROOT}/assets/share/{k}.jpg", quality=84, optimize=True, progressive=True); print(k, os.path.getsize(f"{ROOT}/assets/share/{k}.jpg"))
