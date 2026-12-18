import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
AL = "the Open Envelope"
SETUP = """async(v)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R316'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; const p=ensureP('A'); p.core=true; if (v) p.parameter_values={'the Open Envelope': v}; remember(); gateMoved(); goId('params');}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    opn = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"
    val = "((S.decl.entries.profiles.A||{}).parameter_values||{})['%s']" % AL
    st = "[%s, [...document.querySelectorAll('#view .allow textarea')].map(i=>[i.getAttribute('aria-label'), i.value, i.placeholder, i.placeholder]), document.querySelectorAll('#view .allow select, #view .allow input[type=number]').length, /Enough, over the period|On what basis/.test(document.querySelector('#view').textContent)]" % val
    await E(SETUP, "500 queries per month"); await pg.wait_for_timeout(400); await E(opn)
    t = await E(st); print("an old value opened - stored, fields, old controls, old lines:", t)
    ok &= t == ["500 queries per month", [["Allowance", "500 queries", "Allowance", "Allowance"], ["Period", "month", "Period", "Period"]], 0, False]
    await pg.fill("#view .allow textarea[aria-label=Period]", "calendar month"); await pg.wait_for_timeout(200)
    t = await E(val); print("the Period changed:", t); ok &= t == "500 queries per calendar month"
    await pg.fill("#view .allow textarea[aria-label=Period]", "month"); await pg.wait_for_timeout(200)
    t = await E(val); print("back - the round trip:", t); ok &= t == "500 queries per month"
    await pg.fill("#view .allow textarea[aria-label=Period]", ""); await pg.wait_for_timeout(200)
    t = await E("[%s, allMissing().some(x=>/The Open Envelope/.test(x[1])), allMissing().some(x=>/basis/i.test(x[1]))]" % val); print("Period emptied - stored, needed, a basis asked:", t); ok &= t == [None, True, False]
    await pg.fill("#view .allow textarea[aria-label=Period]", "week"); await pg.fill("#view .allow textarea[aria-label=Allowance]", "Ten hours of tutoring, per person and subject"); await pg.wait_for_timeout(200)
    t = await E("[%s, allMissing().some(x=>/The Open Envelope|[Bb]asis/.test(x[1]))]" % val); print("free text with its own per - stored, anything still needed:", t); ok &= t == ["Ten hours of tutoring, per person and subject per week", False]
    await E("delete S._allow; draw()"); await pg.wait_for_timeout(300); await E(opn)
    t = await E(st); print("opened again - split at the last per:", t); ok &= t[1] == [["Allowance", "Ten hours of tutoring, per person and subject", "Allowance", "Allowance"], ["Period", "week", "Period", "Period"]]
    pg2 = await b.new_page(viewport={"width": 1440, "height": 1000}); pg2.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg2.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg2.goto("http://localhost:9/m.html"); await pg2.wait_for_timeout(300); await pg2.evaluate("PRE_RELEASE=false")
    await pg2.evaluate(SETUP, "as much as anyone needs"); await pg2.wait_for_timeout(400); await pg2.evaluate(opn)
    t = await pg2.evaluate(st); print("a value with no per - whole into Allowance:", t); ok &= t[0] == "as much as anyone needs" and t[1][0][1] == "as much as anyone needs" and t[1][1][1] == ""
    print("errors:", errs); print("r316", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
