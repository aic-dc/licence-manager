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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await remember_folder(a); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500); await pg.evaluate("window.scrollTo(0,0)")
    await pg.hover("#steps button[data-step=map]"); await pg.wait_for_timeout(300)
    hv = await pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('#steps button[data-step=map] .n')); return [s.transform, s.boxShadow]})()"); print("hovered segment (transform, shadow):", hv); assert hv[0] == "none" and hv[1] == "none", hv
    cor = await pg.evaluate("(()=>{const a=document.querySelector('.app').getBoundingClientRect(), c=document.querySelector('.app ~ .appcorner').getBoundingClientRect(); return c.top >= a.bottom})()"); print("version and Help below the frame:", cor); assert cor
    await pg.click("#brand"); await pg.wait_for_timeout(800)
    r = await pg.evaluate("[HOME, store.dir === null, !!document.querySelector('.cover .tiles, .cover .firstgo'), (document.querySelector('.app ~ .ccorner')||{}).className]"); print("after the red house (home, no folder open, folder choice shown, corner line below):", r)
    assert r[:3] == [True, True, True] and "below" in (r[3] or ""), r
    print("errors:", errs); assert not errs, errs
    print("r221 PASS")
    await b.close()
asyncio.run(main())
