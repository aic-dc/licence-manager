import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SCAN = _os.path.join(_T, "fixtures", "illustration-declaration-signed.pdf")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false")
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R109'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=true; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.decl.entries.published_at.domain='bloom.example'; goId('ident');}""")
    await pg.wait_for_timeout(300)
    await pg.locator("aside.corner input[type=file]").set_input_files(_os.path.join(_T, "fixtures", "invoice.pdf")); await pg.wait_for_timeout(1500)
    print("125d invoice:", await E("[S.at, !!S.scan, document.querySelector('aside.corner.ask .ch').textContent, stateOf(S).status]"))
    await pg.get_by_role("button", name="Take it away").click(); await pg.wait_for_timeout(200)
    print("taken away:", await E("[!!S.scan, document.querySelectorAll('aside.corner input[type=file]').length]"))
    await pg.locator("aside.corner input[type=file]").set_input_files(SCAN); await pg.wait_for_timeout(1500)
    print("125a question:", await E("[S.at, !!S.scan, document.querySelector('aside.corner.ask .ch').textContent]"))
    await pg.get_by_role("button", name="Yes, this is it").click(); await pg.wait_for_timeout(3000)
    print("after yes:", await E("[S.at, !!S.scan, S.readNote, stateOf(S).status, prepDiffs().length, openDiffs().length]"))
    await E("S.who={name:'A',office:'B'}; draw()"); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="I confirm: the entries agree with the signed scan").click(); await pg.wait_for_timeout(300)
    print("confirm blocked:", await E("[!!S.decl.confirmed, [...document.querySelectorAll('[role=alert] li')].map(x=>x.textContent).filter(t=>/differ/.test(t))]"))
    print("major line:", await E("[...document.querySelectorAll('.card.diffs .diff p')].map(x=>x.textContent).slice(0,1)"))
    n=await E("openDiffs().length")
    for i in range(n):
      await pg.locator(".card.diffs .diff:not(.chosen) .seg button").nth(1).click(); await pg.wait_for_timeout(120)
    print("all chosen:", await E("openDiffs().length"))
    await pg.get_by_role("button", name="This is the wrong file").click(); await pg.wait_for_timeout(500)
    print("125b wrong file:", await E("[S.at, !!S.scan, S.decl.entries.deployer.legal_name||null, S.decl.entries.published_at.domain, stateOf(S).status]"))
    print(errs); await b.close()
asyncio.run(main())
