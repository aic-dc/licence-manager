import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false")
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R111'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; for (const l of 'RSOGAV') ensureP(l).core=true; goId('ident')}""")
    await pg.wait_for_timeout(300)
    print("146a:", await E("[...document.querySelectorAll('button')].filter(x=>/already signed/.test(x.textContent)).length"))
    print("146f:", await E("(()=>{const F=pageFront(record()); return [F.head('R'), F.head('V'), F.third('V')]})()"))
    await E("goId('prep-R')"); await pg.wait_for_timeout(300)
    print("146b:", await E("""(()=>{const s=[...document.querySelectorAll('details.sec')].find(d=>/reviewer/i.test(d.querySelector('.ti').textContent)); return [s.querySelector('.grid').className, [...s.querySelectorAll('.f')].filter(f=>f.style.display!=='none').length]})()"""))
    await E("(S.profiles.O=S.profiles.O||{}).code_and_weights=[{}]; goId('prep-O')"); await pg.wait_for_timeout(300)
    print("146c:", await E("(()=>{const h=[...document.querySelectorAll('.help.below')]; return h.length+' '+(h[0]?h[0].parentElement.className:'')})()"))
    await E("S.mode='issued'; S.decl.signed.date='2026-12-02'; S.published='2026-12-02'; S.issued={on:'2026-12-02'}; S.deployment.financial_year_closes={day:31,month:12}; goId('due')"); await pg.wait_for_timeout(400)
    ws=await E("[...document.querySelectorAll('details.due .dw')].map(x=>x.textContent).filter(t=>/evaluated once/.test(t))")
    print("146d:", ws, len(set(ws))==len(ws))
    await E("goId('assure')"); await pg.wait_for_timeout(300)
    print("146e:", await E("(document.getElementById('view').textContent.match(/International Monetary Fund/g)||[]).length"))
    print(errs); await b.close()
asyncio.run(main())
