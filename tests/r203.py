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
    r = await pg.evaluate("""(()=>{const q=s=>document.querySelector(s).getBoundingClientRect(), app=q('.app'), head=q('#lichead'), rail=q('.app>.rail'), main=q('.app>main');
      const tops=[...document.querySelectorAll('#steps button[data-step]')].map(b=>Math.round(b.getBoundingClientRect().top)), gl=[...document.querySelectorAll('#steps li.grp')].map(g=>Math.round(g.getBoundingClientRect().bottom));  /* group names stand on one line at their foot; their tops differ with the lock */
      return [Math.abs(head.width-app.width) < 4, rail.top >= head.bottom - 1, main.top >= rail.bottom - 1, Math.abs(main.width-app.width) < 4, new Set(tops).size, new Set(gl).size, gl[0] <= tops[0] + 1]})()""")
    print("head across, bar under head, page under bar, page across, rows of steps, rows of groups, groups above:", r)
    assert r == [True, True, True, True, 1, 1, True], r
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(300)
    top = await pg.evaluate("(()=>{const it=document.querySelector('#lichead .lmcard .fclose'), b=it.getBoundingClientRect(); const e=document.elementFromPoint(b.left+b.width/2, b.top+b.height/2); return it.contains(e)})()"); print("Licence menu above the bar:", top); assert top
    await pg.set_viewport_size({"width":700,"height":900}); await pg.wait_for_timeout(400)
    nar = await pg.evaluate("getComputedStyle(document.getElementById('steps')).display"); print("narrow screen, steps:", nar); assert nar != "grid", nar
    print("errors:", errs); assert not errs, errs
    print("r203 PASS")
    await b.close()
asyncio.run(main())
