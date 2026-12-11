import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ctx=await b.new_context(viewport={"width":1360,"height":900}); pg=await ctx.new_page()
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await ctx.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); const f=await (await a.getFileHandle('folder-check.json',{create:true})).createWritable(); await f.write(JSON.stringify({confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true})); await f.close(); await remember_folder(a); await store.useDir(a); store.me='Amara'; HOME=true; draw();}""")
    await pg.wait_for_timeout(600); print("folder page:", await pg.evaluate("location.hash"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(900)
    st = await pg.evaluate("[location.hash, store.kind, document.querySelectorAll('.cover .tiles .tile').length > 0]"); print("bare address:", st); assert st == ["", None, True], st
    pg = await ctx.new_page(); pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300])); await pg.goto("http://localhost:9/m.html#/licences"); await pg.wait_for_timeout(1200)
    st = await pg.evaluate("[store.kind, document.querySelectorAll('.cover .tiles .tile').length]"); print("#/licences:", st); assert st == ["folder", 0], st
    print("errors:", errs); assert not errs, errs
    print("start PASS")
    await b.close()
asyncio.run(main())
