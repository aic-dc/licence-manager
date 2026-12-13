import asyncio, os, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
STEPS = ["ident","deployer","status","choose","params","map","agree"]
async def main():
  ids = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clause-ids.json"))))
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    await pg.evaluate("""()=>{ const e=S.decl.entries; e.deployer.legal_name='X B.V.'; e.deliverable='Thing'; S.aiAtWork=true; S.supplied=true; S.moneyRevenue=true; S.deployment.supply_agreements=[{form:'Terms',dealing:'sale',refers_to_licence:false}];
      LETTERS.forEach(l=>{ ensureP(l).core=true; ensureP(l).upstream=true; ensureP(l).downstream=true; }); S.deployment.ai_capabilities=[{name:'Model',supplied:true,supplier:{name:'Sup'}}]; remember(); draw(); }""")
    WANT = {"ident": [["Deliverable", "UT.2.9"]], "deployer": [["Deployer", "UT.2.12"]], "caps": [["AI Capability", "UT.2.7"], ["External Supplier", "UT.2.16"]],
            "recip": [["Supply of the Deliverable", "UT.2.18"], ["Building on the Deliverable", "UT.2.17"]], "choose": [["Licence Matrix", "UT.2.22"]], "map": [["Component Map", "UT.2.23"]], "agree": [["The list of Carrying Documents", "UT.2.26"]]}
    SHOWN = {"ident": "UT.2.9", "deployer": "UT.2.12", "choose": "UT.2.22", "map": "UT.2.23"}
    ok = True
    for s, want in WANT.items():
      await pg.evaluate("s=>{S.at=s; draw();}", s); await pg.wait_for_timeout(350)
      r = await pg.evaluate("""()=>{const t=e=>e?e.textContent.trim():''; const d=[...document.querySelectorAll('#view details.sec')]; return [d.map(x=>[t(x.querySelector(':scope>summary .ti')), t(x.querySelector(':scope>summary .cl'))]), (()=>{const c=[...document.querySelectorAll('#view details.sec .body .cl')].find(c=>c.offsetParent); return c ? c.textContent : null})()]}""")
      heads = [b for b in r[0] if b[0] in [w[0] for w in want]]
      good = heads == want and (s not in SHOWN or r[1] == SHOWN[s]); ok &= good
      print(("" if good else "XX ") + s + " - the heads" + (" and the citation shown under them" if s in SHOWN else "") + ":", r)
      for title, cl in heads:
        for c in cl.split(", "):
          if c not in ids: ok = False; print("XX not in the Standard:", c)
    print("errors:", errs); ok &= not errs
    print("r372", "PASS" if ok else "FAIL")
    await b.close()
asyncio.run(main())
