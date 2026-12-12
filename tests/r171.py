import asyncio, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(300)
    E=pg.evaluate; ok=True
    await E("PRE_RELEASE=false")
    def need(where, text, w):
      nonlocal ok
      if w not in text: print("MISSING", where, "|", w); ok=False
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R171'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.supplied=true; S.moneyRevenue=true; for (const l of LETTERS) { const q=ensureP(l); q.core=true; } S.deployment.financial_year_closes={day:31,month:12}; draw();}""")
    await E("goId('choose')"); await pg.wait_for_timeout(200); t = await E("document.getElementById('view').innerText")
    if "By its first supply" in t: print("R171 FAIL: the Profiles step still says what Openness brings"); ok=False
    await E("goId('declare')"); await pg.wait_for_timeout(200); await E("document.querySelectorAll('#view details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(150); t=await E("document.getElementById('view').innerText")
    need("declare", t, "it shows how long the first Year of Operation would be"); need("declare", t, "a Commitment")
    if "committed" in t: print("LEFT committed"); ok=False
    await E("goId('notes')"); await pg.wait_for_timeout(200); await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); t=await E("document.getElementById('view').innerText")
    need("notes", t, "An arrangement made mainly to put a Scope Layer, or part of one, out of a held Profile's reach is disregarded (UT.4.1).")
    await E("goId('layer-information')"); await pg.wait_for_timeout(200); await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); need("scope", await E("document.getElementById('view').innerText"), "for a supplied AI Capability")
    await E("goId('prep-G')"); await pg.wait_for_timeout(200); need("prep-G", await E("document.getElementById('view').innerText"), "The Affected Groups, each with the Scope Layers that make it one")
    await E("goId('prep-V')"); await pg.wait_for_timeout(200); need("prep-V", await E("document.getElementById('view').innerText"), "The Selected Area")
    need("V test", await E("SCHEMAS.V.properties.areas_selected.items.properties.the_test.description"), "The Area's share must be at least twice the world's")
    await E("S.mode='issued'; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.issued={on:'2026-10-01'}; goId('rec-R')"); await pg.wait_for_timeout(250); await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); t=await E("document.getElementById('view').innerText")
    for w in ["Paying the distributor does not discharge","small-operator threshold","The Manager marks which quarters","The reviewer's report for each Year of Operation"]: need("prep-R", t, w)
    await E("goId('prep-O')"); await pg.wait_for_timeout(200); await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); t=await E("document.getElementById('view').innerText")
    need("prep-O", await E("SCHEMAS.O.properties.interaction_pack.description"), "What each Recipient can obtain about their own Interactions")
    need("O ref", await E("SCHEMAS.O.properties.methods.items.properties.reference.description"), "The part of the Code or of the Specification")
    need("events", await E("EVENTS.find(x=>x.k==='pack-demand').t"), "A Recipient asked for its Interaction Pack, or its erasure")
    ev=await E("JSON.stringify(evokedRecord().filter(x=>/Governance Body/.test(x.who)))"); need("evoked none", ev, "The Affected Groups the Charter states, and the Governance Body"); need("evoked", ev, "G.2.2, G.2.3")
    await E("S.profiles.G.affected_groups=[{group:'Riders'},{group:'Drivers'}]"); need("evoked groups", await E("JSON.stringify(evokedRecord())"), "The Affected Groups the Charter states (Riders; Drivers), and the Governance Body")
    html=await E("pageHTML(record(), S.look||{}, null)")
    for w in ["The reciprocity record","The sustainability record","The Operations Pack","The governance record","The access record","The remittance record","The records of the Deployment","Free to every Person","of its Deployment Revenue"]: need("page", html, w)
    if ": the record" in html: print("LEFT : the record"); ok=False
    full=await E("chipHTML(false)"); cons=await E("chipHTML(true)")
    p2=await b.new_page()
    async def chip(h, rec):
      await p2.set_content("<script>window.fetch=async()=>({json:async()=>(" + json.dumps(rec) + ")})</script>" + h); await p2.wait_for_timeout(100)
      return await p2.inner_text("a")
    cases={"current":{"marks":{"suspended":[],"independent_assurance_current":True}},"none":{"marks":{"suspended":[],"independent_assurance_current":False}},"silent":{},"suspended":{"marks":{"suspended":[{"from":"2026-11-01"}],"independent_assurance_current":True}},"ended":{"ended":{"date":"2026-11-01"},"marks":{"suspended":[],"independent_assurance_current":True}}}
    res={k:(await chip(full,v), await chip(cons,v)) for k,v in cases.items()}
    for k,v in res.items(): print("172", k, "| other:", v[0], "| consumer:", v[1])
    ok = ok and res["current"][0].startswith("AIC-DC") and res["current"][1].startswith("AIC-DC")
    ok = ok and res["none"][0].startswith("AIC-DC") and not res["none"][1].startswith("AIC-DC") and not res["silent"][1].startswith("AIC-DC")
    ok = ok and all(not x.startswith("AIC-DC") and x.endswith("the marks are suspended") for x in res["suspended"]) and all(x.endswith("licence page · ended") and not x.startswith("AIC-DC") for x in res["ended"])
    rec=await E("record()"); ok = ok and "independent_assurance_current" in (rec.get("marks") or {})
    print("errors:",errs); print("R171","PASS" if ok and not errs else "FAIL")
    assert ok and not errs
asyncio.run(main())
