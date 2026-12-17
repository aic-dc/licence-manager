import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R385'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os
SHOT = os.environ.get("SHOT385")
CLIP = "(()=>{const l=document.querySelector('#view .cmopen .cmlic'); l.scrollIntoView({block:'start'}); const t=document.getElementById('toast'); if(t){t.classList.remove('on'); t.style.display='none';} const r=l.getBoundingClientRect(); return {x:r.left-4, y:Math.max(0,r.top-4), width:r.width+8, height:Math.min(r.height+8, innerHeight-r.top)}})()"
OK = {"format": "aic-dc-index", "deployments": [{"page": "https://capgemini.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
ST = """(()=>{const lic=document.querySelector('#view .cmopen .cmlic'), fr=lic&&lic.querySelector('.nmx.big .matrix'), L=lic.getBoundingClientRect(), svg=lic.querySelector('svg.cardfx'), cg=svg&&svg.querySelector('g.comet'); const lp=g=>{const l=g.querySelector('.laid'); if(!l||+l.getAttribute('opacity')<=.01) return []; const q=parseFloat(l.getAttribute('stroke-dasharray'))||0, o=[]; for(let d=0; d<=q+.01; d+=6){const p=l.getPointAtLength(Math.min(d,q)); o.push([p.x,p.y,l.getAttribute('stroke')])} return o}; const F=fr.getBoundingClientRect(), pts=cg?lp(cg).map(([x,y,c])=>[L.left+x, L.top+y, c]):[], on=([x,y])=>(Math.abs(x-F.left)<=2.5||Math.abs(x-F.right)<=2.5)&&y>=F.top-2.5&&y<=F.bottom+2.5||(Math.abs(y-F.top)<=2.5||Math.abs(y-F.bottom)<=2.5)&&x>=F.left-2.5&&x<=F.right+2.5, way=pts.filter(p=>!on(p));
  const boxes=[...lic.querySelectorAll('h4.cmlich, .cmmx>p.qh, .cmsyncp .help, .cmurl input, .cmurl textarea, .cmsyncp .t, .cmsyncp .lk, .cmurl label')].map(e=>e.getBoundingClientRect()).filter(r=>r.width>0);
  const hit=way.some(([x,y])=>{return boxes.some(r=>x>=r.left-1&&x<=r.right+1&&y>=r.top-1&&y<=r.bottom+1)});
  const sides=[pts.some(([x,y])=>Math.abs(y-F.top)<=2.5), pts.some(([x,y])=>Math.abs(x-F.right)<=2.5), pts.some(([x,y])=>Math.abs(y-F.bottom)<=2.5)].filter(Boolean).length; return {run: pts.length, round: sides, comet: svg?svg.querySelectorAll('g.comet').length:0, grey: pts.filter(p=>p[2]==='#9AA7B4').length, hit, nboxes: boxes.length, frame: getComputedStyle(fr).borderTopColor, line: lic.querySelector('.cmmx>p.qh').textContent}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    async def page(rm=False):
      pg = await b.new_page(viewport={"width": 1440, "height": 1500}, reduced_motion="reduce" if rm else "no-preference"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      async def good(r, *a): await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(OK))
      async def bad(r, *a): await r.fulfill(status=500, body="no")
      await pg.route("https://capgemini.example/**", good); await pg.route("https://fail.example/**", bad)
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700)
      await pg.evaluate("const c=capsOf()[4].supplier; c.has_own_licence=true; c.watch_page=true; c.its_licence_page='https://capgemini.example/licence'; remember(); capPick(4)"); await pg.wait_for_timeout(600)
      await pg.evaluate("window._pops=[]; const a=Element.prototype.animate; Element.prototype.animate=function(k,o){ if(this.classList&&this.classList.contains('mk')) window._pops.push([this.closest('tr').dataset.l, this.className]); return a.call(this,k,o); }; 0")
      return pg
    pg = await page(); E = pg.evaluate
    t = await E(ST); chk("still: black frame, no comet", t, t["run"] == 0 and t["comet"] == 0 and t["frame"] == "rgb(24, 24, 22)")
    await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(500)
    t = await E(ST); chk("0.5 s: the comet on its way, its line on no text or field, the frame still black", t, t["comet"] == 1 and t["run"] > 0 and not t["hit"] and t["nboxes"] >= 5 and t["frame"] == "rgb(24, 24, 22)")
    await pg.wait_for_timeout(650)
    t = await E(ST); rd = (lambda c: c.startswith("rgb(") and (lambda v: v[0] > 120 and v[1] < 90)([int(x) for x in c[4:-1].split(",")[:3]]))
    chk("1.15 s: the comet has closed the Matrix's frame, its line round all of it, the Matrix written - its frame red, never hidden; the path clear of text", t, t["round"] == 3 and rd(t["frame"]) and not t["hit"])
    t = await E("window._pops"); chk("the one changed mark popped", t, t == [["R", "mk m on"]])
    await pg.wait_for_timeout(350)
    t = await E(ST); chk("1.5 s: the frame red", t["frame"], t["frame"] == "rgb(211, 25, 10)")
    await pg.wait_for_timeout(1400)
    t = await E(ST); chk("2.9 s: black again, no line; synced with the page", t, t["frame"] == "rgb(24, 24, 22)" and t["run"] == 0 and t["comet"] == 0 and t["line"].startswith("Synced with the Licence Page"))
    if SHOT:
      await E("window._real=performance.now.bind(performance); window._off=null; performance.now=()=>window._off!=null?window._off:window._real(); 0")
      for ms in (0, 400, 900, 1400, 1800, 2400):
        await E("window._off=window._real(); 0"); await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(200)
        await E("window._off = CARD_FX.t0 + %d; cardPaint(); 0" % ms)
        await pg.screenshot(path=SHOT + "/385 - built, at %g s.png" % (ms / 1000), clip=await E(CLIP))
        await E("window._off=null; 0"); await pg.wait_for_timeout(3200)
    await E("const c=capsOf()[4].supplier; c.its_licence_page='https://fail.example/licence'; remember(); draw()"); await pg.wait_for_timeout(500)
    await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(560)
    t = await E(ST); chk("a failed read, 0.56 s: the comet's line grey, stopped short of closing the Matrix's frame", t, t["grey"] > 0 and t["round"] < 3 and t["frame"] == "rgb(24, 24, 22)")
    if SHOT:
      await pg.wait_for_timeout(3000); await E("window._off=window._real(); 0"); await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(200)
      await E("window._off = CARD_FX.t0 + 600; cardPaint(); 0"); await pg.screenshot(path=SHOT + "/385 - built, failed at 0.6 s.png", clip=await E(CLIP)); await E("window._off=null; 0"); await pg.wait_for_timeout(3000)
    await pg.wait_for_timeout(750)
    t = await E(ST); chk("1.3 s: the frame stays black, the failure line shown", t, t["frame"] == "rgb(24, 24, 22)" and t["round"] == 0 and t["line"] == "The Licence Page could not be read; keep it up to date manually until it can be.")
    await pg.close()
    pg = await page(True); E = pg.evaluate
    await pg.locator("#view .cmopen .cmsyncp.one .lk.red").click(); await pg.wait_for_timeout(250)
    t = await E(ST); chk("reduced motion: no comet, the frame red", t, t["run"] == 0 and t["comet"] == 0 and t["frame"] == "rgb(211, 25, 10)")
    await pg.wait_for_timeout(1150)
    t = await E(ST); chk("reduced motion, 1.4 s: black again", t["frame"], t["frame"] == "rgb(24, 24, 22)")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r385", "PASS" if ok else "FAIL")
asyncio.run(main())
