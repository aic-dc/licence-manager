import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    h = lambda: pg.evaluate("location.hash")
    assert await h() == "", await h()
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(300); print("folder page:", await h()); assert await h() == "#/licences"
    await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.evaluate("goId('deployer')"); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator("xpath=//label[starts-with(normalize-space(.), 'Legal name')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Example Flowers B.V."); await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(300)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator("#view [data-k=deliverable] textarea").first.fill("Fresh cut flowers")
    await pg.evaluate("ensureP('S').upstream=true; const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=true; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; draw()")
    await pg.wait_for_timeout(900); await pg.click("#steps button[data-step=agree]"); await pg.wait_for_timeout(300)
    a1 = await h(); print("a step:", a1); assert a1.startswith("#/fresh-cut-flowers-") and a1.endswith("/agreements-with-recipients"), a1
    await pg.click("#steps button[data-step=choose]"); await pg.wait_for_timeout(300)
    a2 = await h(); print("next step:", a2); assert a2.endswith("/profiles"), a2
    await pg.go_back(); await pg.wait_for_timeout(600); print("after Back:", await h(), await pg.evaluate("S.at")); assert await pg.evaluate("S.at") == "agree"
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(400); assert await h() == "#/licences"
    await pg.evaluate(f"location.hash = {a2!r}"); await pg.wait_for_timeout(800)
    print("link followed:", await pg.evaluate("[HOME, S.at, stateOf(S).title]")); assert await pg.evaluate("HOME") is False and await pg.evaluate("S.at") == "choose"
    await pg.evaluate("closeFolder()"); await pg.wait_for_timeout(500); print("closed:", await h()); assert await h() == ""
    print("errors:", errs); assert not errs, errs
    print("url PASS")
    await b.close()
asyncio.run(main())
