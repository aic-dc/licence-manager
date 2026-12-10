import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(500)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true});
      const b2=await root.getDirectoryHandle('Folder B',{create:true}), a=await root.getDirectoryHandle('Folder A',{create:true});
      await remember_folder(b2); await remember_folder(a); store.dir=null; store.kind=null; store.pending=a; HOME=true; draw();}""")
    await pg.wait_for_timeout(700)
    assert await pg.locator("text=Open my folder").count() == 0
    tiles = await pg.locator(".tile .tn").all_inner_texts(); print("tiles:", tiles); assert tiles[:2] == ["Folder A", "Folder B"], tiles
    assert await pg.locator("text=the browser asks once each visit before a folder opens").count() == 1
    assert tiles[-1] == "A new folder", tiles
    assert await pg.locator(".cover .lead", has_text="Choose your licence folder.").count() == 1
    await pg.locator(".tile", has_text="Folder A").click(); await pg.wait_for_timeout(600)
    print("open:", await pg.evaluate("store.kind"), await pg.evaluate("store.dir && store.dir.name")); assert await pg.evaluate("store.dir && store.dir.name") == "Folder A"
    print("errors:", errs); assert not errs, errs
    print("r147 PASS")
    await b.close()
asyncio.run(main())
