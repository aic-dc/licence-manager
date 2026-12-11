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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('F',{create:true}); await store.useDir(a); store.me='Tester'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400)
    await pg.click("text=Start a new licence"); await pg.wait_for_timeout(2500)
    await pg.evaluate("(async()=>{await store.save(S); HOME=true; draw();})()"); await pg.wait_for_timeout(800)
    n = await pg.evaluate("(async()=>(await store.list()).length)()"); print("listed after an empty start:", n); assert n == 0, n
    assert await pg.locator(".cover .lic:not(.newlic)").count() == 0
    await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Fresh cut flowers")
    await pg.wait_for_timeout(1500); await pg.evaluate("(async()=>{await store.save(S); HOME=true; draw();})()"); await pg.wait_for_timeout(800)
    n = await pg.evaluate("(async()=>(await store.list()).length)()"); print("listed after a first entry:", n); assert n == 1, n
    print("errors:", errs); assert not errs, errs
    print("r149 PASS")
    await b.close()
asyncio.run(main())
