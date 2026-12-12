import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(500)
    E=pg.evaluate
    print("144 first:", await E("(document.querySelector('.selfsay')||{}).textContent"))
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R110'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; ensureP('S').core=true; ensureP('R').core=true; goId('layer-material')}""")
    await pg.wait_for_timeout(400)
    print("143 rail:", await E("[...document.querySelectorAll('#steps li')].slice(0,6).map(l=>l.textContent+(l.className?'['+l.className+']':''))"))
    print("143 page:", await E("[document.querySelector('#view .kicker').textContent, document.querySelectorAll('#view .card h3').length, document.querySelector('.readcard').textContent]"))
    sc0=await E("JSON.stringify(signCount())")
    await pg.get_by_role("button", name="Add a document").first.click(); await pg.wait_for_timeout(100)
    await pg.get_by_label("Material Layer: a document").first.fill("Meter readings 2026"); await pg.wait_for_timeout(500)
    print("143 kept:", await E("JSON.stringify(S.scopeDocs.material)"), "count same:", sc0 == await E("JSON.stringify(signCount())"), sc0)
    await E("ensureP('V').core=true; ensureP('O').core=true; draw()"); await pg.wait_for_timeout(300)
    print("145 deliverable left:", await E("document.getElementById('view').textContent.match(/deliverable/gi)"))
    print("143 examples:", await E("document.querySelectorAll('#view details.more li').length"))
    print("143 not published:", "Meter readings" not in await E("JSON.stringify(record())"), "Meter readings" not in await E("pageHTML(record(), S.look||{}, null, {})"))
    print("144 help (10 December 2026: Help writes to the Working Group):", await E("document.querySelector('.appcorner a.mailhelp').getAttribute('href').slice(0,21)"))
    print(errs); await b.close()
asyncio.run(main())
