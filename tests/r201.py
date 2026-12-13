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
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500); await pg.evaluate("window.scrollTo(0,0)")
    r = await pg.evaluate("""(()=>{const g=[...document.querySelectorAll('#steps li.grp')].find(x=>x.textContent.trim().toLowerCase().startsWith('issue')), l=g&&g.querySelector('.glock'), c=l&&l.querySelector('.lockcard');
      return [!!l, c && c.textContent.trim(), c && c.querySelector('a') && c.querySelector('a').href, c && getComputedStyle(c).display, document.querySelectorAll('#steps li.relwm').length, [...document.querySelectorAll('#steps small.rh')].filter(x=>x.textContent==='at release').length]})()""")
    print("lock at Issue, card text, link, card hidden, stamps, tags:", r)
    assert r == [True, "Opens with the first edition of the Standard (roadmap).", "https://aic-dc.net/#s08", "none", 0, 0], r
    await pg.hover("#steps .glock:not(.gclock)"); await pg.wait_for_timeout(250)
    shown = await pg.evaluate("(()=>{const c=document.querySelector('#steps .glock:not(.gclock) .lockcard'), b=c.getBoundingClientRect(), a=document.querySelector('.app').getBoundingClientRect(); return [getComputedStyle(c).display, b.right <= a.right + 1, b.left >= a.left - 1]})()"); print("card under the pointer, inside the frame:", shown); assert shown == ["block", True, True], shown
    await pg.hover("#steps .glock:not(.gclock) .lockcard a"); await pg.wait_for_timeout(250)
    assert await pg.evaluate("getComputedStyle(document.querySelector('#steps .glock:not(.gclock) .lockcard')).display") == "block"
    cor = await pg.evaluate("(()=>{const c=document.querySelector('.app ~ .appcorner'), a=document.querySelector('.app').getBoundingClientRect(), b=c.getBoundingClientRect(); return [!!c.querySelector('.cver'), !!c.querySelector('.mailhelp'), Math.abs(b.left - a.left) < 12, b.top >= a.bottom, !document.querySelector('.rail .foot .rcorner')]})()"); print("version and Help below the frame, at its left edge:", cor); assert cor == [True, True, True, True, True], cor
    print("errors:", errs); assert not errs, errs
    print("r201 PASS")
    await b.close()
asyncio.run(main())
