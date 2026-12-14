import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R345'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    UP = {"on": True}
    async def served(r):
      if UP["on"]: await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX))
      else: await r.abort()
    await pg.route("https://nimbus.example/**", served)
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, [{"name": "Translator", "part": "Translates", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    hd = "document.querySelector('#view .cmopen .cmlich').childNodes[0].textContent"
    t = await E(hd); chk("the heading - AIC-DC Licence for Translator issued by Nimbus Cloud", t, t == "AIC-DC Licence for Translator issued by Nimbus Cloud")
    await E("const c=S.deployment.ai_capabilities[0]; c.name=''; c.supplier.name=''; draw()"); await pg.wait_for_timeout(300); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E("(()=>{const h=document.querySelector('#view .cmopen .cmlich'); return h ? h.childNodes[0].textContent : null})()")
    chk("unnamed - the stand-ins (or no Matrix yet with no Supplier named)", t, t in (None, "AIC-DC Licence for this AI Capability issued by the Supplier"))
    await E("const c=S.deployment.ai_capabilities[0]; c.name='Interpreter'; c.supplier.name='Nimbus Cloud AG'; draw()"); await pg.wait_for_timeout(300); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E(hd); chk("follows renaming", t, t == "AIC-DC Licence for Interpreter issued by Nimbus Cloud AG")
    marks = "JSON.stringify((partyMx(S.deployment.ai_capabilities[0].supplier)||{}).matrix||null)"
    m0 = await E(marks); n = await E("document.querySelectorAll('#view .cmopen .cmmx button.mk').length")
    chk("sync off - marks can be set", n, n == 18)
    await pg.locator("#view .cmopen .cmmx button.mk").nth(0).click(); await pg.wait_for_timeout(300); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    m1 = await E(marks); chk("sync off - a click sets a mark", m1 != m0, m1 != m0)
    await pg.locator("#view .cmopen .cmsyncp input.sw").check(); await pg.wait_for_timeout(1200); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E("[document.querySelectorAll('#view .cmopen .cmmx button.mk').length, document.querySelectorAll('#view .cmopen .cmmx span.mk').length]")
    chk("sync on and read - the marks are read only", t, t == [0, 18])
    m2 = await E(marks); await pg.locator("#view .cmopen .cmmx .mk").nth(0).click(force=True); await pg.wait_for_timeout(300)
    m3 = await E(marks); chk("sync on and read - a click on a mark changes nothing", m2 == m3, m2 == m3)
    await E("S.partyMx={}; draw()"); UP["on"] = False; await E("readParties([S.deployment.ai_capabilities[0].supplier])"); await pg.wait_for_timeout(900); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E("[document.querySelectorAll('#view .cmopen .cmmx button.mk').length, document.querySelector('#view .cmopen .cmmx .qh').textContent]")
    chk("sync on, page unreadable - marks can be set, the line says so", t, t == [18, "The Licence Page could not be read; keep it up to date manually until it can be."])
    await pg.locator("#view .cmopen .cmmx button.mk").nth(3).click(); await pg.wait_for_timeout(300)
    hand = await E(marks)
    UP["on"] = True; await E("readParties([S.deployment.ai_capabilities[0].supplier])"); await pg.wait_for_timeout(900); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E("[" + marks + ", !!document.querySelector('#view .cmopen .cmchg')]")
    chk("a later reading that differs - flagged, not applied", t, t == [hand, True])
    await pg.get_by_role("button", name="Accept the new Matrix").click(); await pg.wait_for_timeout(400); await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(200)
    t = await E("[" + marks + " !== " + json.dumps(hand) + ", !!document.querySelector('#view .cmopen .cmchg'), document.querySelectorAll('#view .cmopen .cmmx button.mk').length]")
    chk("applied only on Accept the new Matrix, then read only", t, t == [True, False, 0])
    print("errors:", errs); print("r345", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
