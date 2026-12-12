import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
RATE, ALLOW = "the remuneration rate", "the per-person Allowance"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R308'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; ensureP('R').core=true; ensureP('A').core=true; remember(); gateMoved(); goId('params');}""")
    await pg.wait_for_timeout(400); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    row = lambda name: pg.locator("#view .allow") if name == ALLOW else pg.locator("#view .prow", has_text=name[0].upper() + name[1:])
    pv = lambda l, n: "((S.decl.entries.profiles.%s||{}).parameter_values||{})['%s']" % (l, n)
    miss = "allMissing().filter(x=>x[0]==='params').map(x=>x[1])"
    clr = lambda r: r.locator("button.segclr")
    t = await E("[%s, %s.length, stepDone('params')]" % (pv("R", RATE), miss)); print("at the start - the rate, still needed, done:", t); ok &= t[0] is None and t[2] is False
    left0 = t[1]
    r = row(RATE); mn = r.locator("button.pvmin"); t = await r.locator("input[type=radio], button.segclr").count(); print("the rate - radios or Clear left (the leaner field clears by its button or by deleting the text):", t); ok &= t == 0
    await mn.click(); await pg.wait_for_timeout(200)
    t = await E("[%s, %s.length]" % (pv("R", RATE), miss)); print("the minimum chosen - the rate, still needed:", t); ok &= t[0] == "5 per cent" and t[1] == left0 - 1
    await row(RATE).locator("button.pvmin").click(); await pg.wait_for_timeout(200)
    t = await E("[%s, %s, document.querySelector('#view .prow input.pvin').value]" % (pv("R", RATE), miss)); print("pressed again - the rate, still needed, the field:", t)
    ok &= t[0] is None and "The remuneration rate: needed" in [x.split(": ", 1)[1] for x in t[1]] and t[2] == ""
    more = row(RATE).locator("input.pvin"); await more.fill("7"); await pg.wait_for_timeout(200)
    t = await E("[%s, %s.length]" % (pv("R", RATE), miss)); print("a higher rate typed - the rate, still needed:", t); ok &= t[0] == "7 per cent" and t[1] == left0 - 1
    await more.fill(""); await pg.wait_for_timeout(200)
    t = await E("[%s, document.querySelector('#view .prow input.pvin').value, (document.querySelector('#view .floormsg')||{}).textContent, %s.length]" % (pv("R", RATE), miss)); print("the text deleted - the rate, the field, its message, still needed:", t); ok &= t[0] is None and t[1] == "" and t[2] == "" and t[3] == left0
    await more.fill("3"); await pg.wait_for_timeout(200)
    t = await E("(document.querySelector('#view .floormsg')||{}).textContent"); print("below the minimum - the message:", t); ok &= bool(t)
    await row(RATE).locator("button.pvmin").click(); await row(RATE).locator("button.pvmin").click(); await pg.wait_for_timeout(200)
    t = await E("[document.querySelector('#view .prow input.pvin').value, document.querySelector('#view .floormsg').textContent, %s]" % pv("R", RATE)); print("the minimum pressed twice - the field, the message, the rate:", t); ok &= t == ["", "", None]
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); a = row(ALLOW); await a.get_by_role("radio", name="Unlimited").click(); await pg.wait_for_timeout(300)
    t = await E(pv("A", ALLOW)); print("the Allowance Unlimited:", t); ok &= t == "unlimited"
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await clr(row(ALLOW)).click(); await pg.wait_for_timeout(300)
    t = await E("[%s, %s.some(x=>/Allowance/.test(x)), document.querySelectorAll('#view .allow input[type=radio]:checked').length]" % (pv("A", ALLOW), miss)); print("cleared - the Allowance, still needed, radios checked:", t); ok &= t == [None, True, 0]
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await row(ALLOW).get_by_role("radio", name="An Allowance").click(); await pg.wait_for_timeout(300)
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.fill("#view .allow textarea[aria-label=Allowance]", "100 queries"); await pg.fill("#view .allow textarea[aria-label=Period]", "day"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(300)
    t = await E(pv("A", ALLOW)); print("an Allowance entered:", t); ok &= t == "100 queries per day"
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await clr(row(ALLOW)).click(); await pg.wait_for_timeout(300)
    t = await E("[%s, document.querySelectorAll('#view .allow textarea[aria-label=Allowance]').length, JSON.stringify([S._allow.al, S._allow.pd])]" % pv("A", ALLOW)); print("cleared - the Allowance, its fields shown, kept aside:", t); ok &= t == [None, 0, '["100 queries","day"]']
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await row(ALLOW).get_by_role("radio", name="An Allowance").click(); await pg.wait_for_timeout(300)
    t = await E(pv("A", ALLOW)); print("An Allowance chosen again - what was kept aside returns:", t); ok &= t == "100 queries per day"
    await E("S.mode='issued'; S.at='transfer'; draw()"); await pg.wait_for_timeout(300)
    sel = "#view select"
    t = await E("[document.querySelector('%s').value, [...document.querySelectorAll('#view button.needtr')].map(b=>b.disabled)]" % sel); print("transfer - how it passes, the two buttons off:", t); ok &= t == ["", [True, True]]
    await pg.select_option(sel, "assumption"); await pg.wait_for_timeout(200)
    await E("S._tr.to='Successor'; S._tr.date='2027-01-01'; draw()"); await pg.wait_for_timeout(200)
    t = await E("[S._tr.kind, [...document.querySelectorAll('#view button.needtr')].map(b=>b.disabled)]"); print("chosen, with successor and date - kind, buttons off:", t); ok &= t == ["assumption", [False, False]]
    await pg.select_option(sel, ""); await pg.wait_for_timeout(200)
    t = await E("['kind' in S._tr, document.querySelector('%s').value, [...document.querySelectorAll('#view button.needtr')].map(b=>b.disabled)]" % sel); print("returned to no choice - kind kept, the list, buttons off:", t); ok &= t == [False, "", [True, True]]
    print("errors:", errs); print("r308", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
