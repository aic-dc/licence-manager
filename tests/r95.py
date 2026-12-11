import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1200}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R95',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.supplied=true; S.moneyRevenue=true; goId('choose');}""")
    await pg.wait_for_timeout(300)
    print("38 brings:", await pg.evaluate("[...document.querySelectorAll('.pick .brings')].map(x=>x.textContent)"))
    await pg.evaluate("goId('status')"); await pg.wait_for_timeout(300)
    print("38 gate ref:", await pg.evaluate("[...document.querySelectorAll('#view .f.yn .cl')].map(x=>x.textContent)"))
    await pg.evaluate("goId('choose')"); await pg.wait_for_timeout(300)
    print("40 grey:", await pg.evaluate("getComputedStyle(document.querySelector('.pick .brings')).color"))
    print("39 versions:", await pg.evaluate("[document.querySelector('.appcorner .cver').title, S.decl.universal_terms]"))
    print("39 upgrade:", await pg.evaluate("(()=>{const o=upgrade({...blank(), decl:{form:'aic-dc-declaration',universal_terms:'v1',entries:{profiles:{O:{module_version:'v1',core:true}}},signed:{}}}); return [o.decl.universal_terms, o.decl.entries.profiles.O.module_version]})()"))
    print("38 marks:", await pg.evaluate("EVENTS.filter(e=>/suspension/.test(e.k)).map(e=>e.cl||'')") if await pg.evaluate("typeof EVENTS!=='undefined'") else "")
    print("9 fy:", await pg.evaluate("recordHTML(SCHEMAS.deployment,{financial_year_closes:{day:31,month:12}}).includes('31 December')"))
    print("2 you:", await pg.evaluate("[SCHEMAS.R.properties.distributors.description, SCHEMAS.deployment.properties.ai_capabilities.items.properties.supplied && SCHEMAS.deployment.properties.ai_capabilities.items.properties.supplied.description]"))
    await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(300)
    print("20 menu:", await pg.evaluate("[...document.querySelectorAll('details.lmenu summary')].map(x=>x.textContent)"), await pg.evaluate("document.querySelectorAll('.sheet-l').length"))
    await pg.set_viewport_size({"width":390,"height":844}); await pg.wait_for_timeout(200)
    print("23 fold:", await pg.evaluate("[document.querySelector('.rail>.fold').textContent, Math.round(document.querySelector('main h1, main .kicker').getBoundingClientRect().top)]"))
    print(errs); await b.close()
asyncio.run(main())
