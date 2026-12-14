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
    t = await E("[document.querySelectorAll('#view .mxt tr[data-l]').length, document.querySelectorAll('#view .mxd').length, document.querySelectorAll('#view .mxd.shut').length, document.querySelector('#view .mxcv').textContent]")
    print("rows, marks, pale, code:", t); ok &= t == [6, 18, 14, 'AIC-DC']
    t = await E("[document.querySelector('#view .dst').textContent, canGo('params'), canGo('map'), stepDone('choose')]"); print("no mark filled - status, Parameters open, a later step open, done:", t)
    ok &= t == ["1 entry is still needed here. You can go on and come back.", False, True, False]
    await pg.get_by_label("Sustainability: a Commitment").click(); await pg.wait_for_timeout(200)
    t = await E("[document.querySelector('#view .dst').textContent, canGo('params'), stepDone('choose')]"); print("one mark filled:", t); ok &= t == ["This step looks complete.", True, True]
    t = await E("[!!S.decl.entries.profiles.S.core, document.querySelector('#view [aria-label=\"Sustainability: a Commitment\"]').getAttribute('aria-checked'), document.querySelector('#view .mxcv').textContent]"); print("Sustainability filled:", t); ok &= t == [True, "true", "AIC-DC-S"]
    await pg.get_by_label("Reciprocity: a Commitment").click(force=True); await pg.wait_for_timeout(200)
    t = await E("[!!(S.decl.entries.profiles.R||{}).core, document.querySelector('.clcard.mxcard .clt').textContent, document.querySelector('.clcard.mxcard .clb').textContent]"); print("Reciprocity pressed:", t)
    ok &= t[0] is False and t[1] == "Reciprocity \u00B7 Commitment" and t[2] == "Closed by your answer under Revenue: the Deployment does not realize Deployment Revenue. The Deployment can commit to this Profile once it realizes Deployment Revenue (R.2.1)."
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(100); await pg.get_by_label("Sustainability: a Requirement of Downstream Operators").click(force=True); await pg.wait_for_timeout(200)
    t = await E("[document.querySelectorAll('.clcard').length, document.querySelector('.clcard.mxcard .clt').textContent, document.querySelector('.clcard.mxcard .clb').textContent]"); print("downstream pressed:", t); ok &= t[0] == 1 and t[1] == "Sustainability \u00B7 Downstream Operators" and t[2] == "Closed by your answer under The Deliverable as an AI Capability: the Deliverable is not an AI Capability, so there can be no Downstream Operators in the Standard's sense (UT.2.17)."
    await pg.locator(".clcard.mxcard .lk").click(); await pg.wait_for_timeout(300)
    t = await E("[S.at, (document.querySelector('#view details.sec[open]')||{dataset:{}}).dataset.mk]"); print("the link goes to:", t); ok &= t == ["caps", "caps/asai"]
    await E("S.hasUp=true; S.at='choose'; draw()"); await pg.wait_for_timeout(200)
    await pg.get_by_label("Openness: a Requirement of Upstream Suppliers").check(); await pg.wait_for_timeout(200)
    t = await E("[!!S.decl.entries.profiles.O.upstream, !!S.decl.entries.profiles.O.core, document.querySelector('#view .mxcv').textContent]"); print("Openness required upstream:", t); ok &= t == [True, False, "AIC-DC-S"]
    await pg.get_by_label("Openness: a Requirement of Upstream Suppliers").uncheck(); await pg.wait_for_timeout(200)
    t = await E("!!(S.decl.entries.profiles.O||{}).upstream"); print("and emptied:", t); ok &= t is False
    await E("S.at='choose'; draw()"); await pg.wait_for_timeout(200)
    await pg.get_by_label("Value: a Commitment").click(force=True); await pg.wait_for_timeout(200); await pg.mouse.click(5, 5); await pg.wait_for_timeout(200)
    t = await E("[document.querySelectorAll('.clcard').length, document.querySelectorAll('#view .mxd.here').length]"); print("a click elsewhere closes the card:", t); ok &= t == [0, 0]
    await pg.get_by_label("Governance: a Commitment").click(); await pg.wait_for_timeout(100)
    t = await E("[document.querySelector('#view [aria-label=\"Governance: a Commitment\"]').className, getComputedStyle(document.querySelector('#view [aria-label=\"Governance: a Commitment\"] .face.open')).fontFamily]"); print("Governance turned over, the open face's type:", t); ok &= "turnon" in t[0] and "on" in t[0].split() and "AICDC Marks" in t[1]
    await E("S.deployment.requirements_received=[{profile:'G',set_by:'Acme',position:'upstream supplier'}]; S.at='choose'; draw()"); await pg.wait_for_timeout(200)
    t = await E("[document.querySelector('#view [aria-label=\"Governance: a Commitment\"]').classList.contains('shut'), document.querySelector('#view [aria-label=\"Governance: a Commitment\"]').getAttribute('aria-disabled')]"); print("a Commitment a party requires - pale, disabled:", t); ok &= t == [False, None]
    await pg.get_by_label("Governance: a Commitment").click(); await pg.wait_for_timeout(200)
    t = await E("[!!(S.decl.entries.profiles.G||{}).core, document.querySelectorAll('.clcard').length]"); print("and it can be emptied - held, cards:", t); ok &= t == [False, 0]
    print("errors:", errs); print("r299", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
