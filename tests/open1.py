import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1400}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    st="[...document.querySelectorAll('details.sec')].map(d=>d.querySelector('.ti').textContent.slice(0,22)+':'+d.open)"
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('F3',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; goId('ident');}""")
    await pg.wait_for_timeout(400); print("arrive:", await pg.evaluate(st))
    await pg.evaluate("S.decl.entries.deployer.legal_name='X BV'; S.decl.entries.deployer.legal_form_and_registration='BV 1'; goId('choose'); goId('ident');"); await pg.wait_for_timeout(300); print("founding filled:", await pg.evaluate(st))
    await pg.evaluate("document.querySelectorAll('details.sec')[0].open=true"); await pg.evaluate("goId('choose'); goId('ident');"); await pg.wait_for_timeout(300); print("touched keeps:", await pg.evaluate(st)); await pg.screenshot(path="/tmp/o1.png",full_page=True); print(errs); await b.close()
asyncio.run(main())
