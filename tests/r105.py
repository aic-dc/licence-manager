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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R105'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Flowers'; S.decl.entries.deployer.legal_name='Bloom'; S.supplied=true; S.moneyRevenue=false; ensureP('S').core=true; goId('prep-S')}""")
    await pg.wait_for_timeout(400)
    print("115:", await E("todoItems().filter(x=>/regeneration rate/.test(x[1])).map(x=>[whenOf(x), x[1]])"))
    print("116 unit:", await E("SCHEMAS.S.properties.methods.items.properties.unit['x-when']({boundary:'climate change'})"), await E("SCHEMAS.S.properties.methods.items.properties.unit['x-when']({boundary:'biosphere integrity'})"))
    await E("S.decl.entries.profiles.S.parameter_values={'the regeneration rate for climate change':'10 per cent'}")
    print("116 balances:", await E("JSON.stringify(sBalances({burdens:[{boundary:'climate change',quantity:100,unit:'t CO2e'},{boundary:'freshwater change',quantity:50},{boundary:'novel entities',quantity:5,uncertainty:'unestablished'}], recoveries:[{boundary:'climate change',quantity:115},{boundary:'freshwater change',quantity:20}]}).map(b=>b.boundary+': '+b.words+' ['+b.balance+']'))"))
    print("117:", await E("[!SCHEMAS.S.properties.supporting_records, !!SCHEMAS.S.properties.years.items.properties.burdens.items.properties.rests_on]"))
    await E("S.mode='issued'; S.decl.signed.date='2026-01-10'; S.published='2026-01-10'; S.issued={on:'2026-01-10'}; S.deployment.financial_year_closes={day:31,month:12}; S.profiles.S.years=[{year_ending:'2026-12-31', burdens:[{boundary:'climate change', quantity:100}], recoveries:[{boundary:'climate change', quantity:120}]}]; goId('rec-S')"); await pg.wait_for_timeout(300)
    print("116 card:", await E("document.body.innerText.includes('climate change: regenerative, 20 per cent above the burdens')"), await E("JSON.stringify(record().profiles.S.years[0].balances)"))
    print("118:", await E("document.body.innerText.includes('Five harms may not occur at all')"))
    await E("S.events=[]; S._newEv={kind:'s-loss', date:'2026-11-01'}; goId('events')"); await pg.wait_for_timeout(200)
    await pg.locator("button", has_text="Enter it").click(); await pg.wait_for_timeout(200)
    print("119:", await E("JSON.stringify(S.profiles.S.years[0].recovery_losses)"), await E("EVENTS.find(x=>x.k==='s-harm').what"))
    print(errs); await b.close()
asyncio.run(main())
