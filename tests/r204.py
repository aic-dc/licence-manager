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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Fresh cut flowers")
    await pg.wait_for_timeout(1300); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(900)
    r = await pg.evaluate("""(()=>{const c=getComputedStyle(document.querySelector('.cover .clist .lic:not(.newlic)')), n=getComputedStyle(document.querySelector('.cover .lic.newlic'));
      return [c.borderLeftWidth, c.borderLeftColor, n.backgroundColor, n.borderTopStyle, n.borderTopColor]})()""")
    print("card spine width and colour, new licence ground, edge style and colour:", r)
    assert r[0] == "6px" and r[1] == "rgb(212, 167, 44)" and r[2] == "rgb(255, 251, 239)" and r[3] == "dashed" and r[4].startswith("rgba(212, 167, 44"), r
    print("errors:", errs); assert not errs, errs
    print("r204 PASS")
    await b.close()
asyncio.run(main())
