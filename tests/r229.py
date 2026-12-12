import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.decl.entries.deployer.legal_form_and_registration='Municipality'; S.supplied=false; ['S','O'].forEach(l=>ensureP(l).core=true); draw(); goId('agree');}""")
    await pg.wait_for_timeout(700); ok = True
    r = await pg.evaluate("""(()=>{const n=document.querySelector('#view .nav.dock'), app=document.querySelector('.app').getBoundingClientRect(), nb=n.getBoundingClientRect(), b=n.querySelector('.dk.b'), x=n.querySelector('.dk.n');
      return [b.querySelector('.nm').textContent, x.querySelector('.nm').textContent, b.querySelector('.sg').className, !!b.querySelector('.sgw i') && !!x.querySelector('.sgw i'), /\\b(Back|Next)\\b/.test(n.textContent), n.querySelector('.dst').textContent.trim(), Math.abs(nb.left-app.left) < 3 && Math.abs(nb.right-app.right) < 3, Math.abs(nb.bottom-app.bottom) < 3]})()""")
    print("back name, next name, back's segment, arrowheads, words Back/Next, status, across the frame, at its foot:", r)
    ok &= r == ["Component Map", "Material", "sg done", True, False, "This step looks complete.", True, True]
    await pg.evaluate("goId('prep-O')"); await pg.wait_for_timeout(500)
    await pg.evaluate("document.querySelectorAll('#view details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(300); await pg.evaluate("window.scrollTo(0,600)"); await pg.wait_for_timeout(300)
    d = await pg.evaluate("(()=>{const n=document.querySelector('#view .nav.dock').getBoundingClientRect(); return [Math.round(n.bottom), innerHeight, document.documentElement.scrollHeight > innerHeight + 600, document.querySelector('#view .nav.dock .dst').textContent.includes('still needed'), document.querySelector('#view .nav.dock .dk.b .sg').className]})()")
    print("docked bottom, window, page longer, status, back's segment:", d); ok &= d[0] == d[1] and d[2] and d[3] and d[4] == "sg "
    await pg.click("#view .nav .dk.b"); await pg.wait_for_timeout(1300); at = await pg.evaluate("S.at"); print("back goes to:", at); ok &= at == "prep-S"
    await pg.click("#view .nav .dk.n"); await pg.wait_for_timeout(1300); at = await pg.evaluate("S.at"); print("next goes to:", at); ok &= at == "prep-O"
    print("errors:", errs); print("r229", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
