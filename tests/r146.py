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
      const a=await root.getDirectoryHandle('Folder A',{create:true}), b2=await root.getDirectoryHandle('Folder B',{create:true});
      await store.useDir(b2); await store.useDir(a); store.me='Tester'; store.safety={confirmed_on:'2026-12-10',by:'Test'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400)
    names = await pg.evaluate("(async()=>(await otherFolders()).map(r=>r.name))()"); print("others before:", names); assert names == ["Folder B"], names
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); await root.removeEntry('Folder B',{recursive:true}); await closeFolder();}"""); await pg.wait_for_timeout(700)
    names = await pg.evaluate("(async()=>(await otherFolders()).map(r=>r.name))()"); print("others after B deleted:", names); assert "Folder B" not in names, names
    t = await pg.evaluate("document.getElementById('toast').textContent"); print("toast:", t); assert "Folder B" in t and "no longer where it was" in t, t
    tiles = await pg.locator(".tile .tn").all_inner_texts(); print("tiles:", tiles); assert "Folder B" not in tiles
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); await store.useDir(await root.getDirectoryHandle('Folder A')); HOME=true; draw();}"""); await pg.wait_for_timeout(400)
    assert await pg.evaluate("store.kind") == "folder"
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); await root.removeEntry('Folder A',{recursive:true}); HOME=true; draw();}"""); await pg.wait_for_timeout(800)
    print("kind after A deleted:", await pg.evaluate("store.kind")); assert await pg.evaluate("store.kind") is None
    t = await pg.evaluate("document.getElementById('toast').textContent"); print("toast:", t); assert "Folder A" in t and "no longer where it was" in t, t
    assert await pg.evaluate("(async()=>(await otherFolders()).length)()") == 0
    assert await pg.evaluate("(async()=>await idb.get('kv','dir'))()") is None
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const c=await root.getDirectoryHandle('Folder C',{create:true}); await remember_folder(c); await root.removeEntry('Folder C',{recursive:true}); const r=(await otherFolders())[0]; await switchTo(r);}"""); await pg.wait_for_timeout(500)
    print("after switchTo gone C:", await pg.evaluate("store.kind"), await pg.evaluate("(async()=>(await otherFolders()).map(r=>r.name))()"))
    assert await pg.evaluate("store.kind") is None
    print("errors:", errs); assert not errs, errs
    print("r146 PASS")
    await b.close()
asyncio.run(main())
