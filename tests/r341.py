import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R341'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, [{"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": False}}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
    await pg.get_by_role("radio", name="Upstream Supplier's: supplied by a party external to the Deployer").check(); await pg.wait_for_timeout(300)
    qs = "[...document.querySelectorAll('#view .cmopen .cmqs > .cmq .qt, #view .cmopen .cmlic > .cmlicq .qt')].map(x=>x.childNodes[0].textContent.trim())"
    t = await E(qs); chk("after Upstream Supplier's - Who supplies it? before the licence question", t, "Who supplies it?" in t and t.index("Who supplies it?") < t.index("Has the Supplier issued an AIC-DC licence for this AI Capability?"))
    chk("neither named - Has the Supplier issued an AIC-DC licence for this AI Capability?", t[-1], t[-1] == "Has the Supplier issued an AIC-DC licence for this AI Capability?")
    await pg.get_by_label("Name", exact=True).fill("Translator"); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmlicq .qt').textContent"); chk("the Capability named", t, t == "Has the Supplier issued an AIC-DC licence for Translator?")
    await pg.locator("#view .cmed select.cmwho").select_option("nimbus cloud"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmlicq .qt').textContent"); chk("both named - Has Nimbus Cloud issued an AIC-DC licence for Translator?", t, t == "Has Nimbus Cloud issued an AIC-DC licence for Translator?")
    await pg.get_by_label("Name", exact=True).fill("Interpreter"); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmlicq .qt').textContent"); chk("renaming the Capability updates it", t, t == "Has Nimbus Cloud issued an AIC-DC licence for Interpreter?")
    await E("capsOf().forEach(c=>{if(c.supplier) c.supplier.name='Nimbus Cloud AG'}); draw()"); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmlicq .qt').textContent"); chk("renaming the Supplier updates it", t, t == "Has Nimbus Cloud AG issued an AIC-DC licence for Interpreter?")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(300)
    t = await E(qs); chk("a new Supplier - its name, then the licence question with the stand-in", t, t[-1] == "Has the Supplier issued an AIC-DC licence for Interpreter?")
    print("errors:", errs); print("r341", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
