import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1200}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('G2',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.decl.entries.deliverable='Bloom'; S.supplied=true; S.moneyRevenue=true; const P=S.decl.entries.profiles; P.R={core:true}; P.G={core:true}; remember(); goId('notes');}""")
    await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    print("gates:", await pg.evaluate("[...document.querySelectorAll('details.sec .f.yn > label')].map(x=>x.textContent.slice(0,40))"))
    sec=pg.locator("details.sec", has_text="Layers shared")
    await sec.locator(".f.yn").get_by_role("button", name="no").click(); await pg.wait_for_timeout(200)
    print("after no:", await sec.locator(".st").inner_text(), "|", await sec.locator("p.small.muted").first.inner_text())
    print("record:", await pg.evaluate("JSON.stringify(record().deployment.shared_layers)"), "| _none leaked:", await pg.evaluate("'_none' in record().deployment"))
    await pg.evaluate("goId('prep-R')"); await pg.wait_for_timeout(300)
    print("R const/currency lines:", await pg.evaluate("[...document.querySelectorAll('.constline')].map(x=>x.textContent)"), "| currency card:", await pg.evaluate("[...document.querySelectorAll('details.sec .ti')].some(x=>/Currency/.test(x.textContent))"))
    await pg.evaluate("goId('prep-G')"); await pg.wait_for_timeout(300)
    print("G const lines:", await pg.evaluate("[...document.querySelectorAll('.constline')].map(x=>x.textContent)"), "| Kept by card:", await pg.evaluate("[...document.querySelectorAll('details.sec .ti')].some(x=>/Kept by/.test(x.textContent))"))
    print("currency asked:", await pg.evaluate("allMissing().filter(x=>/Currency/.test(x[1])).map(x=>x.join(': '))"))
    await pg.evaluate("S.deployment.currency='EUR'"); print("R record currency:", await pg.evaluate("record().profiles.R.currency"))
    print(errs); await b.close()
asyncio.run(main())
