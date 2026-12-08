import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1300}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('D2',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence();
      S.aiAtWork=true; S.deployment.founding_documents=[{title:'Articles of association',date:'2019-05-01'}]; goId('ident');
      const cards=[...document.querySelectorAll('details.sec .ti')].map(x=>x.textContent); return [cards, 'founding_documents' in record().deployment];}""")
    print(r); await pg.evaluate("goId('notes')"); await pg.wait_for_timeout(300)
    print(await pg.evaluate("[...document.querySelectorAll('.warncard h3')].map(x=>x.textContent)")); await pg.screenshot(path="/tmp/d232.png", full_page=True); print(errs); await b.close()
asyncio.run(main())
