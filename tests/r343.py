import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R343'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, [{"name": "Vision model", "part": "Reads photos", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Translator", "part": "Translates", "supplied": True, "supplier": {"name": "Nimbus Cloud"}}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    await pg.locator(".cmopen .cmlicq").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(400)
    t = await E("[document.querySelector('#view .cmopen .cmed input[data-input]').value, !!document.querySelector('#view .cmed .cmsame'), document.querySelector('#view .cmopen .cmed').innerText.includes('The same page as')]")
    chk("the second Capability opens with the field empty and no line under it", t, t == ["", False, False])
    f = pg.get_by_label("URL of the Licence Page published by Nimbus Cloud"); await f.fill("https://nimbus.example/licence"); await f.press("Tab"); await pg.wait_for_timeout(900)
    await E("capSel===1||capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("[S.deployment.ai_capabilities[1].supplier.its_licence_page, document.querySelectorAll('#view .cmopen .cmed .err, #view .cmopen .cmed .warn, #view .cmopen .cmed [role=alert]').length, !!document.querySelector('#view .cmed .cmsame')]")
    chk("the same address is accepted without a message", t, t == ["https://nimbus.example/licence", 0, False])
    print("errors:", errs); print("r343", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
