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
    r = await pg.evaluate("""(()=>{const w=document.querySelectorAll('#steps li.relwm'); if (w.length!==1) return ['stamps', w.length]; const s=w[0], b=s.getBoundingClientRect(), a=s.querySelector('a');
      const tags=[...document.querySelectorAll('#steps small.rh')].map(x=>x.textContent).filter(t=>t==='at release').length;
      const clear=Math.min(...[...document.querySelectorAll('#steps button[data-step] .t')].filter(t=>{const r=t.getBoundingClientRect(); return r.bottom>b.top && r.top<b.bottom}).map(t=>Math.round(b.left-t.getBoundingClientRect().right)));
      return [s.textContent.trim(), a && a.href, !!s.querySelector('svg.rlock'), getComputedStyle(s).transform !== 'none', tags, clear >= 4]})()""")
    print("stamp text, link, lock, tilted, at-release tags, clear of the names:", r)
    assert r == ["Opens with the first edition of the Standard (roadmap).", "https://aic-dc.net/#s08", True, True, 0, True], r
    boxes = await pg.evaluate("[...document.querySelectorAll('#steps li:not(.blocked) .n')].filter(n=>getComputedStyle(n).display!=='none').length"); print("boxes shown:", boxes); assert boxes == 0
    await pg.evaluate("document.querySelector('#steps button[data-step=agree]').closest('li').classList.add('done')")
    tick = await pg.evaluate("(()=>{const s=getComputedStyle(document.querySelector('#steps button[data-step=agree]'),'::after'); return [s.content, s.borderRightColor, s.borderRightWidth]})()")
    az = await pg.evaluate("(()=>{const d=document.createElement('i'); d.style.color='var(--az)'; document.body.append(d); const c=getComputedStyle(d).color; d.remove(); return c})()")
    print("tick after a done step:", tick, "azure:", az); assert tick[0] == '""' and tick[1] == az and tick[2] != "0px", (tick, az)
    print("errors:", errs); assert not errs, errs
    print("r201 PASS")
    await b.close()
asyncio.run(main())
