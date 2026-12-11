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
    r = await pg.evaluate("""(()=>{const v=document.getElementById('view'), k=v.querySelector('.kicker'); return [k && k.textContent.trim(), v.querySelectorAll('h1').length, (v.querySelector('p.lead')||{}).textContent, v.querySelectorAll('.secline').length, [...v.querySelectorAll('a')].filter(a=>/workshop/i.test(a.textContent)).length]})()""")
    print("line, titles, lead, Standard lines, workshop links:", r)
    assert r == ["Identify the Deployment", 0, "Who issues the licence, and what the licence covers.", 0, 0], r
    print("errors:", errs); assert not errs, errs
    print("r205 PASS")
    await b.close()
asyncio.run(main())
