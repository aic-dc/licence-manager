import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R115'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; ensureP('A').core=true; goId('params')}""")
    await pg.wait_for_timeout(400)
    vr = "[...document.querySelectorAll('details.sec .ti')].some(t=>/Volume rules/i.test(t.textContent))"
    print("155b before:", await E(vr))
    await E("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.get_by_label("An allowance").check()
    await pg.get_by_label("Allowance", exact=True).fill("50 queries"); await pg.get_by_label("Period", exact=True).fill("day"); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(400)
    print("155b after:", await E(vr), await E("todoItems().some(x=>/Volume rules/i.test(x[1]))"))
    await E("S.mode='issued'; S.decl.signed.date='2026-12-01'; S.published='2026-12-01'; S.issued={on:'2026-12-01'}; goId('events')"); await pg.wait_for_timeout(300)
    await E("S._newEv={kind:'a-envelope', date:'2026-12-03'}; draw()"); await pg.wait_for_timeout(300)
    sels=pg.locator("#view select")
    n=await sels.count(); labels=[await E(f"(document.querySelectorAll('#view select')[{i}].closest('.f')||{{}}).textContent?.slice(0,30)") for i in range(n)]
    bsel=[i for i,l in enumerate(labels) if l and 'basis' in l.lower() or (l and 'ground' in l.lower())]
    asel=[i for i,l in enumerate(labels) if l and 'What was done' in l]
    await sels.nth(bsel[0]).select_option("ground"); await pg.wait_for_timeout(200)
    await pg.locator("#view select").nth(asel[0]).select_option("ended"); await pg.wait_for_timeout(200)
    print("155a enter:", await E("!document.querySelector('#view button.btn:not(.ghost):not(.quiet)')?.disabled"), await E("[...document.querySelectorAll('#view button')].filter(b=>b.textContent==='Enter it').map(b=>b.disabled)"))
    print(errs); await b.close()
asyncio.run(main())
