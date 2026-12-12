import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R299'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=false; remember(); gateMoved(); S.at='choose'; draw();}""")
    await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .mxt tr[data-l]').length, document.querySelectorAll('#view .mxd').length, document.querySelectorAll('#view .mxd.shut').length, document.querySelector('#view .mxcode').textContent]")
    print("rows, marks, pale, code:", t); ok &= t == [6, 18, 14, 'AIC-DC']
    t = await E("[document.querySelector('#view .dst').textContent, canGo('params'), canGo('law'), stepDone('choose')]"); print("no mark filled - status, Parameters open, a later step open, done:", t)
    ok &= t == ["At least one Commitment or Requirement is needed before you can go on.", False, False, False]
    await pg.get_by_label("Sustainability: a Commitment").click(); await pg.wait_for_timeout(200)
    t = await E("[document.querySelector('#view .dst').textContent, canGo('params'), stepDone('choose')]"); print("one mark filled:", t); ok &= t == ["", True, True]
    t = await E("[!!S.decl.entries.profiles.S.core, document.querySelector('#view [aria-label=\"Sustainability: a Commitment\"]').getAttribute('aria-checked'), document.querySelector('#view .mxcode').textContent]"); print("Sustainability filled:", t); ok &= t == [True, "true", "AIC-DC-S"]
    await pg.get_by_label("Reciprocity: a Commitment").click(force=True); await pg.wait_for_timeout(200)
    t = await E("[!!(S.decl.entries.profiles.R||{}).core, document.querySelector('#view .mxwhy').textContent]"); print("Reciprocity pressed:", t)
    ok &= t[0] is False and t[1].startswith("Reciprocity, Commitment. Closed by your answer under Revenue:")
    await pg.get_by_label("Sustainability: a Requirement of Downstream Operators").click(force=True); await pg.wait_for_timeout(200)
    t = await E("document.querySelector('#view .mxwhy').textContent"); print("downstream pressed:", t); ok &= t.startswith("Sustainability, Downstream Operators. Closed by your answer under The Deliverable as an AI Capability:")
    await pg.locator("#view .mxwhy .lk").click(); await pg.wait_for_timeout(300)
    t = await E("[S.at, (document.querySelector('#view details.sec[open]')||{dataset:{}}).dataset.mk]"); print("the link goes to:", t); ok &= t == ["caps", "caps/asai"]
    await E("S.hasUp=true; S.at='choose'; draw()"); await pg.wait_for_timeout(200)
    await pg.get_by_label("Openness: a Requirement of Upstream Suppliers").check(); await pg.wait_for_timeout(200)
    t = await E("[!!S.decl.entries.profiles.O.upstream, !!S.decl.entries.profiles.O.core, document.querySelector('#view .mxcode').textContent]"); print("Openness required upstream:", t); ok &= t == [True, False, "AIC-DC-S"]
    await pg.get_by_label("Openness: a Requirement of Upstream Suppliers").uncheck(); await pg.wait_for_timeout(200)
    t = await E("!!(S.decl.entries.profiles.O||{}).upstream"); print("and emptied:", t); ok &= t is False
    print("errors:", errs); print("r299", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
