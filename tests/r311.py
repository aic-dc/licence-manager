import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
RATE = "the remuneration rate"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R311'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; ensureP('R').core=true; remember(); gateMoved(); goId('params');}""")
    await pg.wait_for_timeout(400); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    row = pg.locator("#view .prow", has_text="The remuneration rate"); mn = row.locator("button.pvmin"); inp = row.locator("input.pvin")
    val = "((S.decl.entries.profiles.R||{}).parameter_values||{})['%s']" % RATE
    st = "[%s, document.querySelector('#view .prow input.pvin').value, document.querySelector('#view button.pvmin').classList.contains('on'), document.querySelector('#view button.pvmin').getAttribute('aria-pressed'), (document.querySelector('#view .floormsg')||{}).textContent]" % val
    t = await E("[document.querySelector('#view button.pvmin').textContent, document.querySelector('#view input.pvin').getAttribute('aria-label'), getComputedStyle(document.querySelector('#view input.pvin')).textAlign, document.querySelector('#view input.pvin').getBoundingClientRect().width, document.querySelectorAll('#view .prow input[type=radio]').length]")
    print("the button, the field's label, alignment, width, radios left:", t); ok &= t[0] == "minimum 5 %" and t[1] == "The remuneration rate, in per cent, at least 5 per cent" and t[2] == "right" and 60 < t[3] < 75 and t[4] == 0
    t = await E(st); print("at the start - value, field, pressed, aria, message:", t); ok &= t == [None, "", False, "false", ""]
    await mn.click(); await pg.wait_for_timeout(200)
    t = await E(st); print("the minimum pressed:", t); ok &= t == ["5 per cent", "5", True, "true", ""]
    await mn.click(); await pg.wait_for_timeout(200)
    t = await E(st + ".concat([allMissing().some(x=>/remuneration rate/.test(x[1]))])"); print("pressed again - cleared, and needed again:", t); ok &= t == [None, "", False, "false", "", True]
    await inp.fill("7.5"); await pg.wait_for_timeout(200)
    t = await E(st); print("a higher rate typed:", t); ok &= t == ["7.5 per cent", "7.5", False, "false", ""]
    await inp.fill("5"); await pg.wait_for_timeout(200)
    t = await E(st); print("the floor typed - the same entry as pressed:", t); ok &= t == ["5 per cent", "5", True, "true", ""]
    await inp.fill("3"); await pg.wait_for_timeout(200)
    t = await E(st); print("under the floor:", t); ok &= t[0] is None and t[2] is False and "minimum is 5 per cent" in t[4]
    await inp.fill("abc"); await pg.wait_for_timeout(200)
    t = await E(st); print("not a number:", t); ok &= t[0] is None and "A number of per cent" in t[4]
    await mn.click(); await pg.wait_for_timeout(200)
    t = await E(st); print("the minimum pressed over a wrong entry:", t); ok &= t == ["5 per cent", "5", True, "true", ""]
    await E("draw()"); await pg.wait_for_timeout(300); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    t = await E(st); print("drawn again - the minimum still shown pressed:", t); ok &= t == ["5 per cent", "5", True, "true", ""]
    await pg.screenshot(path=_os.path.join(_T, "shots", "r311.png"))
    print("errors:", errs); print("r311", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
