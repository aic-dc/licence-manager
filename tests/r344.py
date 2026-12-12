import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R344'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    HITS = []
    async def counted(r):
      HITS.append(r.request.url); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX))
    await pg.route("https://nimbus.example/**", counted)
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, [{"name": "Translator", "part": "Translates", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True}}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const u=document.querySelector('#view .cmopen .cmurl'); return u ? [u.querySelector('.cmsync').textContent.trim(), !!u.querySelector('input[data-input]'), u.querySelector('input.sw').checked, u.querySelector('input.sw').getBoundingClientRect().top >= u.querySelector('input[data-input]').getBoundingClientRect().bottom] : null})()")
    chk("the switch Import and sync the Deployment Matrix with the URL, under it from 346, off", t, t == ["Import and sync the Deployment Matrix", True, False, True])
    f = pg.get_by_label("URL of the Licence Page published by Nimbus Cloud"); await f.fill("https://nimbus.example/licence"); await f.press("Tab"); await pg.wait_for_timeout(1000)
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen .cmmx .matrix.hand button.mk').length, document.querySelector('#view .cmopen .cmmx .qh').textContent]")
    chk("off - entering an address makes no request; the Matrix set by hand", [len(HITS)] + t, len(HITS) == 0 and t == [18, "Set by hand."])
    await pg.locator("#view .cmopen .cmsync input.sw").check(); await pg.wait_for_timeout(1200)
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    n1 = len(set(HITS)); t = await E("document.querySelector('#view .cmopen .cmmx .qh').textContent")
    chk("switched on - one reading at once; Read from the Licence Page today at ...", [len(HITS), t], len(HITS) >= 1 and n1 == len(HITS) and t.startswith("Read from the Licence Page today at "))
    b0 = len(HITS); lid = await E("S.id"); await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(1200)
    chk("one reading at each opening", len(HITS) - b0, len(HITS) - b0 == b0)
    print("errors:", errs); print("r344", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
