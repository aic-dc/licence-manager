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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); draw();}""")
    await pg.wait_for_timeout(800)
    await pg.focus("#view details.sec summary"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(250)
    if not await pg.evaluate("document.querySelector('#view details.sec').open"): await pg.keyboard.press("Enter"); await pg.wait_for_timeout(250)
    Q = """(()=>{const d=document.querySelector('#view details.sec'), s=d.querySelector('summary'); return [d.open, getComputedStyle(d).outlineStyle, getComputedStyle(s).outlineStyle, getComputedStyle(s.querySelector('.cl')).display, [...d.querySelectorAll('.body .f>label .cl')].map(c=>getComputedStyle(c).display !== 'none' ? c.textContent : '-')]})()"""
    r = await pg.evaluate(Q); print("open, box ring, head ring, head refs, field refs:", r)
    ok = r == [True, "solid", "none", "none", ["UT.3.1(a), UT.2.12, UT.14.4", "UT.3.1(a), UT.16.1"]]
    await pg.keyboard.press("Enter"); await pg.wait_for_timeout(250)
    r2 = await pg.evaluate(Q); print("closed:", r2); ok = ok and r2[0] is False and r2[3] != "none"
    print("errors:", errs); print("r224", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
