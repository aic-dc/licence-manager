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
    await pg.wait_for_timeout(500)
    fo = await pg.evaluate("(()=>{const f=document.querySelector('.cover .fopen .fosvg').getBoundingClientRect(), n=document.querySelector('.cover .fhead .fname').getBoundingClientRect(); return [Math.round(f.width), f.right < n.left]})()"); print("folder drawing width, left of its name:", fo)
    await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500); await pg.evaluate("window.scrollTo(0,0)")
    r = await pg.evaluate("""(()=>{const s=document.querySelector('#lichead .lsvg'), b=s.getBoundingClientRect(), t=document.querySelector('#lichead .lt').getBoundingClientRect(), front=s.querySelectorAll('rect')[2].getAttribute('stroke'), back=s.querySelectorAll('rect')[0].getAttribute('fill'), m=document.querySelector('#lichead .lsw2>summary').getBoundingClientRect();
      return [Math.round(b.width), b.right < t.left, front, back, m.left >= b.left && m.right <= b.right && m.top >= b.top && m.bottom <= b.bottom]})()""")
    print("licence drawing width, left of its title, front stroke, back fill, menu on it:", r)
    assert r == [fo[0], True, "#D4A72C", "#FBF3D6", True] and fo[1], (r, fo)
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(300)
    inside = await pg.evaluate("(()=>{const c=document.querySelector('#lichead .lmcard').getBoundingClientRect(), v=document.querySelector('#view').getBoundingClientRect(); return c.width > 0 && c.left >= v.left && c.right <= v.right})()"); print("menu opens inside the page:", inside); assert inside
    await pg.set_viewport_size({"width":700,"height":900}); await pg.wait_for_timeout(400)
    hid = await pg.evaluate("getComputedStyle(document.querySelector('#lichead .lsvg')).display"); print("narrow screen, drawing:", hid); assert hid == "none"
    print("errors:", errs); assert not errs, errs
    print("r198 PASS")
    await b.close()
asyncio.run(main())
