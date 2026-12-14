import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT416")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R416'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=false; remember(); S.at='caps'; draw();}"""
SEG = """(id=>{const b=document.querySelector('#steps button[data-step='+id+']'), li=b&&b.closest('li'); if(!li) return null; let g=li.previousElementSibling; while(g && !g.classList.contains('grp')) g=g.previousElementSibling; return {cls: li.className.split(' ').filter(c=>['blocked','stop','done','inq'].includes(c)).join(' '), seg: getComputedStyle(li.querySelector('.n')).backgroundColor, warn: g ? !!g.querySelector('.gwarn') : null, band: g ? g.textContent.trim() : null}})"""
AMBER = "rgb(201, 133, 26)"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    s = await E(SEG, "caps"); line = "Without an AI Capability this is not a Deployment under the Standard, and no licence can be issued for it (UT.2.8)." in (s or {}).get("band", "")
    chk("AI Capabilities answered no, current: its segment amber, the ⚠ before DEPLOYMENT, the line as now", [s, line], s["seg"] == AMBER and s["warn"] and s["band"].upper().startswith("DEPLOYMENT") and line)
    if SHOT: await pg.screenshot(path=SHOT + "/416 - built, AI Capabilities no, 1440.png", clip={"x": 0, "y": 0, "width": 1440, "height": 700})
    await E("S.at='deployer'; draw()"); await pg.wait_for_timeout(300); s = await E(SEG, "caps")
    chk("not current: still amber", s, s["seg"] == AMBER)
    await E("S.aiAtWork=true; remember(); S.at='caps'; draw()"); await pg.wait_for_timeout(400); s = await E(SEG, "caps")
    chk("answered yes: the segment no longer amber, the ⚠ gone", s, s["seg"] != AMBER and not s["warn"])
    await E("S.delivIsAI=false; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; S.decl.entries.published_at={page:'https://flowers.example/aic-dc/8owers'}; S.deployment.ai_capabilities=[]; remember(); S.at='map'; draw()"); await pg.wait_for_timeout(500)
    s = await E(SEG, "map"); t = await E("mapHeld()")
    chk("a Component Map with no AI Capability: its segment amber", [t, s], t is True and s["seg"] == AMBER)
    if SHOT: await pg.screenshot(path=SHOT + "/416 - built, Component Map empty, 1440.png", clip={"x": 0, "y": 0, "width": 1440, "height": 700})
    print("errors:", errs); ok &= not errs
    print("r416", "PASS" if ok else "FAIL")
asyncio.run(main())
