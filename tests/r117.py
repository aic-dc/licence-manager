import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SCAN = _os.path.join(_T, "fixtures", "illustration-declaration-signed.pdf")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false")
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R117'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=true; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.decl.entries.published_at.domain='bloom.example'; S.decl.entries.published_at.page='https://bloom.example/a-very-long-path/for-the-licence-page/aic-dc/'; goId('ident');}""")
    await pg.wait_for_timeout(300)
    await pg.locator("aside.corner input[type=file]").set_input_files(SCAN); await pg.wait_for_timeout(1500)
    await pg.get_by_role("button", name="Yes, this is it").click(); await pg.wait_for_timeout(2500)
    print("157a:", await E("""(()=>{const s=document.querySelector('.card.diffs .seg'); const bs=[...s.querySelectorAll('button')].map(b=>b.getBoundingClientRect()); return [bs.length, bs[1].top>bs[0].bottom-1, Math.round(bs[0].width)===Math.round(bs[1].width)]})()"""))
    await pg.get_by_role("button", name="I confirm: the entries agree with the signed scan").click(); await pg.wait_for_timeout(300)
    print("157b:", await E("[...document.querySelectorAll('.confirm')].map(c=>(c.textContent.match(/Not confirmed yet/g)||[]).length)"), await E("document.querySelectorAll('.confirm ul.probs').length"))
    await E("S._conflict={at:new Date().toISOString(), by:'Amara', diffs:workDiffs({decl:{entries:{deployer:{legal_name:'A'}}}, deployment:{supply_agreements:[{title:'X'}]}}, {decl:{entries:{deployer:{legal_name:'B'}}}, deployment:{supply_agreements:[{title:'Y'}]}})}; draw()"); await pg.wait_for_timeout(300)
    print("157c:", await E("(()=>{const c=document.getElementById('conflict'); return [c.parentElement===document.getElementById('view').parentElement, c.nextElementSibling===document.getElementById('view'), [...c.querySelectorAll('li b')].map(b=>b.textContent)]})()"))
    await E("window.scrollTo(0,0)"); await pg.wait_for_timeout(200)
    await pg.screenshot(path=_os.path.join(_T, "shots", "c157.png"), clip={"x":0,"y":0,"width":1320,"height":500})
    print(errs); await b.close()
asyncio.run(main())
