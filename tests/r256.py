import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await remember_folder(a); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1200); ok = True
    L = "[...document.querySelectorAll('.app>svg.hereline')].filter(s=>getComputedStyle(s).display!=='none').length"
    a = await pg.evaluate(L); print("in the licence, lines shown:", a); ok &= a == 1
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(700)
    a = await pg.evaluate(L); print("on the folder's page:", a); ok &= a == 0
    await pg.evaluate("closeFolder()"); await pg.wait_for_timeout(700)
    a = await pg.evaluate(L); print("at the folder choice:", a); ok &= a == 0
    print("errors:", errs); print("r256", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
