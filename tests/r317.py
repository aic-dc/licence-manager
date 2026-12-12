import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ctx = await b.new_context(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce", locale="en-BZ", timezone_id="America/Belize"); pg = await ctx.new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R317'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; ensureP('V').core=true; ensureP('O').core=true; remember(); gateMoved(); goId('params');}""")
    await pg.wait_for_timeout(400); opn = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"; await E(opn)
    area = "document.querySelector('#view .prow.areas')"
    st = "[%s.querySelector('span').textContent, %s.querySelectorAll('.term').length, [...%s.querySelectorAll('select[aria-label=Country]')].map(s=>s.value), /On the paper|Choose the country/.test(document.querySelector('#view').textContent)]" % (area, area, area)
    t = await E(st); print("a new licence - the label, term cards on it, countries, the old line:", t); ok &= t == ["The Selected Area", 0, [""], False]
    await pg.select_option("#view .prow.areas select[aria-label=Country]", "Kenya"); await pg.fill("#view .prow.areas input[type=text]", "Siaya County"); await pg.wait_for_timeout(200)
    await pg.get_by_role("button", name="Add another Area").click(); await pg.wait_for_timeout(300); await E(opn)
    t = await E(st); print("a row added after Kenya - countries, the old line:", t); ok &= t[2] == ["Kenya", ""] and t[3] is False and t[1] == 0
    t = await E("((S.decl.entries.profiles.V||{}).parameter_values||{})['the Selected Area']"); print("stored:", t); ok &= t == "Siaya County, Kenya"
    await E("S.areas=null; S.decl.entries.profiles.V.parameter_values={'the Selected Area':'Toledo District, Belize'}; draw()"); await pg.wait_for_timeout(300); await E(opn)
    t = await E("[%s.querySelector('span').textContent, %s.querySelectorAll('.term').length, %s.querySelector('input').value]" % (area, area, area)); print("an old free-text value - the label, term cards, the field:", t); ok &= t == ["The Selected Area", 0, "Toledo District, Belize"]
    await pg.get_by_role("button", name="Enter it area by area").click(); await pg.wait_for_timeout(300); await E(opn)
    t = await E(st); print("entered area by area - one empty row:", t); ok &= t[2] == [""] and t[3] is False
    t = await E("[...document.querySelectorAll('#view p')].map(p=>p.textContent).filter(x=>/no Parameter/.test(x))"); print("the Openness line:", t); ok &= t == ["The Openness Profile has no Parameters."]
    t = await E("[...document.querySelectorAll('#view .prow span')].map(x=>x.textContent).filter(x=>/Charter/.test(x))"); print("the Affected Groups line (Governance not held):", t)
    print("errors:", errs); print("r317", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
