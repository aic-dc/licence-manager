import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":1360,"height":900},accept_downloads=True); pg=await ctx.new_page()
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('F',{create:true}); await store.useDir(a); store.me='Tester'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400); await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Fresh cut flowers")
    await pg.wait_for_timeout(1200); await pg.evaluate("(async()=>{await store.save(S); HOME=true; draw();})()"); await pg.wait_for_timeout(800)
    assert await pg.evaluate("document.body.classList.contains('atstart')")
    await pg.evaluate("window._drop=0; new MutationObserver(()=>{ if(!document.body.classList.contains('atstart')) window._drop++; }).observe(document.body,{attributes:true,attributeFilter:['class']});")
    async with pg.expect_download() as d: await pg.click("button.qa:has-text('Export all')")
    print("download:", (await d.value).suggested_filename); await pg.wait_for_timeout(500)
    drops = await pg.evaluate("window._drop"); print("times the cover's look was dropped:", drops); assert drops == 0, drops
    print("errors:", errs); assert not errs, errs
    print("r150 PASS")
    await b.close()
asyncio.run(main())
