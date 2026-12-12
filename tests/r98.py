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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R98'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Fresh cut flowers'; S.decl.entries.deployer.legal_name='Bloom BV'; S.supplied=true; S.moneyRevenue=true; ['R','V','O'].forEach(l=>{ensureP(l).core=true}); goId('ident');}""")
    await pg.wait_for_timeout(300)
    print("46 head:", await E("document.querySelector('#lichead').innerText.replace(/\\n/g,' / ')"))
    print("47 chips:", await E("[...document.querySelectorAll('#view .st')].map(x=>x.textContent)"), await E("document.querySelectorAll('#view .need.dot').length>0"))
    print("43 state before tick:", await E("stateOf(S).status")); await E("S.sentForSigning='2026-12-03'"); print("43 after:", await E("stateOf(S).status"))
    await E("S.moneyRevenue=false; gateMoved()"); print("44:", await E("[['R','V','O'].map(l=>!!(S.decl.entries.profiles[l]||{}).core), S.setAside, document.getElementById('toast').textContent]"))
    await E("S.moneyRevenue=true; goId('choose')"); await pg.wait_for_timeout(200); print("44 back:", await E("document.body.innerText.includes('set aside')"))
    await E("S.aiAtWork=false; goId('ident')"); await pg.wait_for_timeout(200); print("45:", await E("[stepOK('choose'), !!document.querySelector('.stopbox'), !!document.querySelector('.nav .btn')]")); await E("S.aiAtWork=true")
    await E("S.deployment.ai_capabilities=[1,2,3,4,5].map(i=>({name:'Model '+i}))"); print("50:", await E("todoItems().filter(x=>/Model|capabilities/.test(x[1])).map(x=>x[1])"))
    print("51 currency:", await E("[isoCurrency('kes'), isoCurrency('euro'), isoCurrency('Swiss franc'), isoCurrency('EUR · Euro')]"))
    await E("S.deployment.financial_year_closes={month:2, day:31}; goId('declare')"); await pg.wait_for_timeout(300)
    print("51 day:", await E("[...document.querySelectorAll('select.dayof')].map(s=>s.options.length-1)"), await E("S.deployment.financial_year_closes"))
    await E("S.intended='2020-01-01'; goId('declare')"); await pg.wait_for_timeout(200); print("51 past:", await E("document.body.innerText.includes('That date has passed.')"))
    await E("openTodo()"); await pg.keyboard.press("Escape"); print("52:", await E("!document.getElementById('todo')"))
    print("54:", await E("workDiffs({deployment:{address_for_notices:'a@b'}},{deployment:{address_for_notices:'c@d'}})"))
    await E("S.supplied=true; S.deployment.supply_agreements=[{title:'x'}]; goId('recip')"); await pg.wait_for_timeout(200)
    await E("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); btns=pg.locator(".f.yn", has_text="supplied to anyone yet").get_by_role("button", name="no"); await btns.click(); await pg.wait_for_timeout(100); print("55:", await E("[S.supplied, document.getElementById('toast').textContent]")); await E("S.deployment.supply_agreements=[]")
    await E("['R','V'].forEach(l=>{ensureP(l).core=true; tidyP(l)})")
    print("56:", await E("(()=>{S.mode='issued'; S.decl.signed.date='2027-03-01'; S.published='2027-03-02'; const r=dueItems().filter(x=>/^r-q-/.test(x.id)).map(x=>x.what.slice(0,90)); S.mode='preparing'; return [r[0], r[r.length-1]]})()"))
    await E("goId('params'); document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(300)
    inp=pg.locator("details.sec[data-mk$=pv-V] .pv input[inputmode=decimal]").first; await inp.fill("3"); await pg.wait_for_timeout(100)
    print("58:", await E("[document.querySelector('details.sec[data-mk$=pv-V] .floormsg').textContent, (S.decl.entries.profiles.V.parameter_values||{})['the remittance rate']]"))
    await E("S.deployment.ai_capabilities=[{name:'Big model', part:'x', supplied:true, supplier:{name:'Acme', related_party:false}}]; S.oCond={'Big model':{bar:true}}; gateMoved()"); print("59:", await E("[barred('O'), !!(S.decl.entries.profiles.O||{}).core]"))
    await E("S.oCond={}"); 
    await E("S.decl.entries.profiles.O={upstream:true}; goId('require')"); await pg.wait_for_timeout(200); print("60:", await E("document.body.innerText.includes('You may draw on this supplier only under a contract')"))
    print("62:", await E("SMALL.R.note.includes('International Monetary Fund')"))
    print(errs); await b.close()
asyncio.run(main())
async def t42():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R42'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Fresh cut flowers'; S.decl.entries.deployer.legal_name='Bloom BV'; readScan = async()=>({entries:{deployer:{legal_name:'St Mary Hospital'}, deliverable:'Triage'}, signed:{}, count:2}); await useReading(new Uint8Array(1)); S.scan={name:'x.pdf'}; goId('decl');}""")
    await pg.wait_for_timeout(400)
    print("42:", await pg.evaluate("[S.readNote, S.decl.entries.deployer.legal_name, [...document.querySelectorAll('.warncard h3')].map(x=>x.textContent), [...document.querySelectorAll('button')].filter(x=>/Use everything/.test(x.textContent)).length]"))
    print(errs); await b.close()
asyncio.run(t42())
