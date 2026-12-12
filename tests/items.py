import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1100,"height":1400}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('F4',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); ensureP('S').upstream=true; const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=true; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deployer.legal_name='X'; S.decl.entries.deployer.legal_form_and_registration='y'; S.deployment.founding_documents=[{title:'Articles'}]; S.deployment.ai_capabilities=[{name:'Lumen assistant',version:'2',part:'Mastermind',supplied:false},{name:'Bloom',version:'1',part:'Forecast',supplied:false},{name:'Third'}]; S.deployment.supply_agreements=[{form:'General terms',dealing:'the API',refers_to_licence:true}]; goId('agree');}""")
    await pg.wait_for_timeout(500)
    st="[...document.querySelectorAll('.item')].map(d=>d.querySelector('.it').textContent+':'+(d.classList.contains('shut')?'shut':'open'))"
    print("arrive:", await pg.evaluate(st)); print("cards:", await pg.evaluate("[...document.querySelectorAll('details.sec')].map(d=>d.querySelector('.ti').textContent.slice(0,15)+':'+d.open)"))
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator(".item .ih").nth(0).click(); print("click first:", await pg.evaluate(st))
    await pg.get_by_role("button", name="Add entry").first.click(); await pg.wait_for_timeout(200); print("added:", await pg.evaluate(st))
    await pg.screenshot(path="/tmp/it.png", full_page=True); print(errs); await b.close()
asyncio.run(main())
