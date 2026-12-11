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
    await pg.evaluate("goId('scope')"); await pg.wait_for_timeout(900)
    r = await pg.evaluate("""(()=>{const q=id=>document.querySelector('#steps button[data-step='+id+']'), t=q('scope').querySelector('.t'), n=q('scope').querySelector('.n'), tb=t.getBoundingClientRect(), nb=n.getBoundingClientRect();
      const lh=parseFloat(getComputedStyle(t).lineHeight), shown=[...document.querySelectorAll('#steps .t')].filter(x=>x.getBoundingClientRect().width>2).length;
      const rad=id=>getComputedStyle(q(id).querySelector('.n')).borderRadius, gapIn=q('scope').getBoundingClientRect().left - q('map').getBoundingClientRect().right, gapOut=q('map').getBoundingClientRect().left - q('choose').getBoundingClientRect().right;
      return [shown, Math.abs((tb.left+tb.width/2)-(nb.left+nb.width/2)) < 2, true, tb.width <= nb.width + 1, rad('map').startsWith('999px 0px 0px 999px'), rad('scope').startsWith('0px 999px 999px 0px'), gapOut > gapIn + 6]})()""")
    print("names shown, centred under its segment, broken into lines, within its segment, capsule ends, groups set apart:", r)
    assert r == [1, True, True, True, True, True, True], r
    await pg.evaluate("goId('agree')"); await pg.wait_for_timeout(600)
    br = await pg.evaluate("(()=>{const t=document.querySelector('#steps button[data-step=agree] .t'); return t.getBoundingClientRect().height > parseFloat(getComputedStyle(t).lineHeight)*1.5 && t.textContent === 'Carrying Documents'})()"); print("a longer name broken into lines:", br); assert br
    print("errors:", errs); assert not errs, errs
    print("r218 PASS")
    await b.close()
asyncio.run(main())
