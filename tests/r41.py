import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R41',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; ensureP('O').core=true; goId('ident');}""")
    await pg.wait_for_timeout(300)
    await pg.click(".todo-top button"); await pg.wait_for_timeout(200)
    print("panel open:", await pg.evaluate("!!document.getElementById('todo')"), "| links:", await pg.evaluate("document.querySelectorAll('#todo .linkish').length"), "| unlinked:", await pg.evaluate("[...document.querySelectorAll('#todo li > span[title]')].map(x=>x.textContent.slice(0,40))"))
    await pg.evaluate("closeFolder()"); await pg.wait_for_timeout(400)
    print("after close:", await pg.evaluate("[!!document.querySelector('.todo-top'), !!document.getElementById('todo'), HOME]"))
    await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(200)
    print("goId at home:", await pg.evaluate("[HOME, document.getElementById('toast').textContent]"))
    await pg.evaluate("(async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R41b',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); goId('publish');})()"); await pg.wait_for_timeout(300)
    print("publish unreachable:", await pg.evaluate("[S.at, document.getElementById('toast').textContent]"))
    print(errs); await b.close()
asyncio.run(main())
