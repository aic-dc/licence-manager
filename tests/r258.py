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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); draw();}""")
    await pg.wait_for_timeout(700); ok = True
    Q = "(()=>{const b=document.querySelector('#steps li.incur button[aria-current=step]'), a=getComputedStyle(b,'::after'), n=b.querySelector('.n').getBoundingClientRect(), t=b.querySelector('.t').getBoundingClientRect(); return [b.closest('li').classList.contains('done'), a.width, a.height, a.borderTopWidth, a.marginLeft, a.borderBottomWidth, Math.round(b.getBoundingClientRect().top + parseFloat(a.top) - n.bottom)]})()"
    r = await pg.evaluate(Q); print("not done: done, width, height, top border, margin, bottom border, gap below the segment:", r); ok &= r == [False, "0px", "0px", "0px", "0px", "7px", 2]
    await pg.evaluate("S.aiAtWork=true; S.decl.entries.deliverable='Transit'; draw()"); await pg.wait_for_timeout(500)
    r = await pg.evaluate(Q); print("done:", r); ok &= r == [True, "0px", "0px", "0px", "0px", "7px", 2]
    print("errors:", errs); print("r258", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
