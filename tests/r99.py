import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R99'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Study assistant'; S.decl.entries.deployer.legal_name='North Vistula University'; S.supplied=true; S.moneyRevenue=false; ensureP('A').core=true; goId('params');}""")
    await pg.wait_for_timeout(300)
    print("68:", await E("document.body.innerText.includes('Inside the envelope a person gets the product')"))
    print("66 unlimited/none:", await E("prepKeys('A').includes('volume_rules')"))
    await E("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator(".allow label", has_text="An allowance").first.click()
    a=pg.locator(".allowline"); await a.locator("textarea[aria-label=Allowance]").fill("50 queries"); await a.locator("textarea[aria-label=Period]").fill("day"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(100)
    print("64:", await E("S.decl.entries.profiles.A.parameter_values['the per-person Allowance']"), await E("document.body.innerText.includes('ordinary personal use')"))
    print("65 missing:", await E("allMissing().filter(x=>/basis/.test(x[1])).length"))
    print("66 with allowance:", await E("prepKeys('A').includes('volume_rules')"), await E("prepMissing('A')"))
    print("67:", await E("allMissing().filter(x=>/free/.test(x[1])).map(x=>x[1])"))
    await E("S.mode='issued'; S.decl.signed.date='2027-03-01'; S.published='2027-03-02'; S.deployment.financial_year_closes={day:31,month:12}; S.events=[{id:'e1',kind:'a-envelope',date:'2027-04-01',p:'A',basis:'circumvention',act:'suspended'},{id:'e2',kind:'a-envelope',date:'2027-05-01',p:'A',basis:'ground',act:'ended'},{id:'e3',kind:'question',date:'2027-06-01',p:'A',aSusp:true,disposition:'upheld'}]")
    print("69 years:", await E("JSON.stringify(aYears())"))
    print("70 due:", await E("dueItems().filter(x=>/restore/.test(x.id)).map(x=>[x.date,x.what])"))
    await E("goId('events')"); await pg.wait_for_timeout(200); await pg.locator(".evcard", has_text="envelope was suspended").click(); await pg.wait_for_timeout(200)
    print("69 form:", await E("[document.body.innerText.includes('Written notice stating the basis is owed'), [...document.querySelectorAll('select')].some(s=>[...s.options].some(o=>o.value==='circumvention'))]"))
    await E("goId('rec-A')"); await pg.wait_for_timeout(200); print("69 card:", await E("document.body.innerText.includes('Composed from what you enter')"))
    print(errs); await b.close()
asyncio.run(main())
