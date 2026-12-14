import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(step)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R367'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=[{name:'Moon Box',supplied:false},{name:'Sun Box',part:'Lights the yard',supplied:true,supplier:{name:'Anthropic',has_own_licence:false}}]; remember(); gateMoved(); goId(step);}"""
M = """(()=>{const m=document.querySelector('.app>main'), cs=getComputedStyle(m), M=m.getBoundingClientRect(), v=document.querySelector('#view').getBoundingClientRect(), d=document.querySelector('#view>.nav.dock'), D=d.getBoundingClientRect(), b=d.querySelector('.dk.b'), n=d.querySelector('.dk.n');
  const il=M.left+parseFloat(cs.borderLeftWidth), ir=M.right-parseFloat(cs.borderRightWidth); return {dock:[D.left-il, D.right-ir], back: b ? b.getBoundingClientRect().left-v.left : 0, fwd: n ? n.getBoundingClientRect().right-v.right : 0, has:[!!b, !!n]}})()"""
STICK = """(()=>{window.scrollTo(0,0); const d=document.querySelector('#view>.nav.dock'), p=d.style.position; d.style.position='static'; const nat=d.getBoundingClientRect().bottom; d.style.position=p; const tall=nat>innerHeight+1; return [tall, tall ? Math.abs(d.getBoundingClientRect().bottom-innerHeight)<=1.5 : null]})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for step in ("map", "deployer", "rev"):
      for w in (1440, 1100, 900, 420):
        pg = await b.new_page(viewport={"width": w, "height": 700}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
        await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
        await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
        await pg.evaluate(SETUP, step); await pg.wait_for_timeout(600)
        t = await pg.evaluate(M)
        chk("%s at %d - the dock edge to edge in the panel, the back link at the step's left, the forward link at its right" % (step, w), t, all(abs(x) <= 1 for x in t["dock"]) and abs(t["back"]) <= 1 and abs(t["fwd"]) <= 1 and any(t["has"]))
        t = await pg.evaluate(STICK)
        chk("%s at %d - the dock sticks to the bottom" % (step, w), t, t[0] is False or t[1] is True)
        await pg.close()
    print("errors:", errs); ok &= not errs
    print("r367", "PASS" if ok else "FAIL")
asyncio.run(main())
