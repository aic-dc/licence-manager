import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R410'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ['R','S','O','G','A'].forEach(l=>ensureP(l).core=true);
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}]; S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
WANT = "This agreement incorporates by reference the AIC-DC licence issued by Ceres Ltd for its Deployment Moon Box, with its Licence Matrix, both as they stand from time to time, published at https://flowers.example/aic-dc/8owers. The [Recipient] takes up Moon Box as a Recipient under that licence and accepts the rights it confers on Recipients."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
    t = await E("[document.querySelector('#view .cdrefp .reftxt').textContent, [...document.querySelectorAll('#view .cdrefp .refph')].map(x=>x.textContent)]")
    chk("the panel's text, filled, [Recipient] marked", t, t[0] == WANT and t[1] == ["[Recipient]"])
    await E("navigator.clipboard.writeText=async x=>{window._copied=x}; 0"); await E("cdPanSet('cdrefp')"); await pg.wait_for_timeout(200); await pg.locator("#view .cdrefp .refcopy").click(); await pg.wait_for_timeout(150)
    c = await E("window._copied"); chk("Copy copies the same", c, c == WANT)
    chk("neither names the Licence Code nor enforcement", [x for x in ("Licence Code", "enforce", await E("stateOf(S).code")) if x in t[0] or x in c], not any(x in t[0] or x in c for x in ("Licence Code", "enforce", await E("stateOf(S).code"))))
    await E("S.decl.entries.published_at={}; remember(); draw()"); await pg.wait_for_timeout(500)
    t = await E("[...document.querySelectorAll('#view .cdrefp .refph')].map(x=>[x.tagName, x.textContent])"); chk("without a URL its place marked and linked", t, ["A", "[the address of the Licence Page]"] in t)
    print("errors:", errs); ok &= not errs
    print("r410", "PASS" if ok else "FAIL")
asyncio.run(main())
