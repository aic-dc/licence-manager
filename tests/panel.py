import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('PN',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.decl.entries.deliverable='Bloom forecasts'; S.aiAtWork=true; S.supplied=true; S.moneyRevenue=true; const P=S.decl.entries.profiles; P.R={core:true}; P.G={core:true}; remember(); goId('notes');}""")
    await pg.wait_for_timeout(300)
    print(await pg.locator(".todo-top button").inner_text())
    print("states:", await pg.evaluate("[...document.querySelectorAll('details.sec .st')].map(x=>x.textContent)"))
    await pg.locator(".todo-top button").click(); await pg.wait_for_timeout(300)
    print(await pg.evaluate("[...document.querySelectorAll('.todo .tgroup')].map(g=>g.querySelector('h3').textContent+': '+g.querySelectorAll('li').length)"))
    print("shortcut in panel:", await pg.locator(".todo .todo-box").count())
    await pg.screenshot(path="/tmp/panel.png")
    await pg.locator(".todo .linkish").first.click(); await pg.wait_for_timeout(300); print("went to:", await pg.evaluate("S.at"), "| panel gone:", await pg.locator("#todo").count()==0)
    print(errs); await b.close()
asyncio.run(main())
