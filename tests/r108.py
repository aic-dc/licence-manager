import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R108'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Flowers'; S.decl.entries.deployer.legal_name='Bloom'; S.supplied=true; S.moneyRevenue=true; ensureP('V').core=true; ensureP('G').core=true; S.areas=[{country:'Kenya', unit:'Turkana County'}]; goId('prep-V')}""")
    await pg.wait_for_timeout(400)
    sec=pg.locator("details.sec", has_text="The selected area").first
    if await sec.get_attribute("open") is None: await sec.locator(":scope > summary").click()
    item=sec.locator(".item").first
    if "shut" in (await item.get_attribute("class") or ""): await item.locator(".ih").click()
    await item.locator(".f", has_text="Source of the measurement").locator("textarea, input").first.fill("World Bank PIP")
    await item.locator(".f", has_text="the area (per cent)").locator("input").first.fill("31")
    await pg.wait_for_timeout(300)
    print("A3 kept:", await E("JSON.stringify(S.profiles.V.areas_selected)"))
    await E("goId('params'); document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(300)
    inp=pg.locator("details.sec[data-mk$=pv-V] .pv input[inputmode=decimal]").first; await inp.fill("7,5"); await pg.wait_for_timeout(100)
    print("A2 7,5:", await E("S.decl.entries.profiles.V.parameter_values['the remittance rate']"))
    await inp.fill("150"); await pg.wait_for_timeout(100); print("A2 150:", await E("[S.decl.entries.profiles.V.parameter_values['the remittance rate'], document.querySelector('.floormsg').textContent]"))
    await inp.fill("1e2"); await pg.wait_for_timeout(100); print("A2 1e2:", await E("document.querySelector('.floormsg').textContent"))
    await inp.fill("7"); await pg.wait_for_timeout(100)
    F=await E("(()=>{const F=pageFront(record()); return [F.headHTML('V'), F.headHTML('G'), F.third('V'), F.third('O')]})()"); print("122/123:", F)
    print("124:", await E("getComputedStyle(document.createElement('span')).width") is not None)
    print(errs); await b.close()
asyncio.run(main())
