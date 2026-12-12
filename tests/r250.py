import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); goId('caps');}""")
    await pg.wait_for_timeout(300); ok = True
    OPEN = "[...document.querySelectorAll('#view details.sec')].map(d=>d.open)"
    await pg.click("#view details.sec >> nth=0 >> summary"); await pg.wait_for_timeout(150)
    await pg.click("#view details.sec >> nth=0 >> .help"); await pg.wait_for_timeout(150); a = await pg.evaluate(OPEN); print("open, a click inside it:", a); ok &= a[0] is True
    await pg.click("#view .lead"); await pg.wait_for_timeout(150); a = await pg.evaluate(OPEN); print("a click outside it:", a); ok &= a == [False, False, False]
    await pg.click("#view details.sec >> nth=0 >> summary"); await pg.wait_for_timeout(150); await pg.click("#view details.sec >> nth=1 >> summary"); await pg.wait_for_timeout(150)
    a = await pg.evaluate(OPEN); print("opening the next one:", a); ok &= a == [False, True, False]
    await pg.click("#steps li.grp >> nth=1"); await pg.wait_for_timeout(300); await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(200)
    n = await pg.evaluate("(()=>{const b=document.querySelector('#steps li.incur button[aria-current=step]'), s=b.querySelector('.n').getBoundingClientRect(), a=getComputedStyle(b,'::after'); return [parseFloat(a.top) + b.getBoundingClientRect().top - s.bottom]})()")
    print("the notch's tip below the segment by:", n); ok &= n[0] >= 1
    await pg.evaluate("ensureP('S').upstream=true; const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=true; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; goId('agree')"); await pg.wait_for_timeout(200); l = await pg.evaluate("document.querySelector('#view .lead').textContent"); print("Carrying Documents:", l); ok &= l == "Agreements, terms of service, internal rules and any other document under which the Deliverable is supplied."
    print("errors:", errs); print("r250", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
