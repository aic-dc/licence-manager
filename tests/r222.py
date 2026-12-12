import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    for st in ("notes","law","ident"): await pg.evaluate(f"goId('{st}')"); await pg.wait_for_timeout(600)
    cls = "(()=>{const c=id=>{const li=document.querySelector('#steps button[data-step='+id+']').closest('li'); return li.classList.contains('done')?'done':li.classList.contains('part')?'part':'grey'}; return [c('notes'), c('law')]})()"
    seen = await pg.evaluate(cls); print("seen, nothing in them:", seen); assert seen == ["grey", "grey"], seen
    await pg.evaluate("S.deployment.withheld=[{what:'A trade secret'}]; drawRail()"); await pg.wait_for_timeout(300); one = await pg.evaluate(cls); print("one entry in Law:", one); assert one[1] in ("done", "part"), one
    await pg.evaluate("S.deployment.withheld=[]; drawRail()"); await pg.wait_for_timeout(300); back = await pg.evaluate(cls); print("taken out again:", back); assert back == ["grey", "grey"], back
    print("errors:", errs); assert not errs, errs
    print("r222 PASS")
    await b.close()
asyncio.run(main())
