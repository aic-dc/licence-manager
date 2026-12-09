import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1200}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('C3',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence();
      S.decl.entries.deliverable='Bloom forecasts'; const P=S.decl.entries.profiles; P.R={core:true}; P.G={core:true}; P.O={upstream:true};
      S.profiles.R={distributors:[{name:'PayCo',contracted:'2026-02-01'}]}; S.profiles.G={affected_groups:[{group:'Growers in the valley'},{group:'Seasonal pickers'}]}; void [{group:'Growers in the valley'},{group:'Seasonal pickers'}];
      S.deployment.supply_agreements=[{form:'General terms of sale',dealing:'forecasts to growers'}]; S.deployment.ai_capabilities=[{name:'Lumen assistant',supplied:true,supplier:{name:'Example Models Ltd'}}];
      goId('notes'); const rec=record(); return [JSON.stringify(rec.deployment.evoked_parties,null,1), pageHTML(rec,S.look,null,{}).includes('Growers in the valley'), 'evoked_parties' in S.deployment];}""")
    for x in r: print(x)
    await pg.wait_for_timeout(300); await pg.screenshot(path="/tmp/c3.png", full_page=True); print(errs); await b.close()
asyncio.run(main())
