import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
FOOT = "(()=>{const w=document.querySelector('.cover .discwrap').getBoundingClientRect(), k=document.querySelector('.cover-credit').getBoundingClientRect(), d=document.querySelector('.cover .disc').getBoundingClientRect(); return [Math.round(k.bottom), Math.round(w.bottom), Math.round(d.bottom) >= Math.round(w.bottom), getComputedStyle(document.querySelector('.cover-credit')).writingMode]})()"
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await remember_folder(a); store.me='Amara'; store.dir=null; store.kind=null; store.pending=null; HOME=true; draw();}""")
    await pg.wait_for_timeout(600)
    for name in ("the cover", "the open folder", "the folder check"):
      if name == "the open folder":
        await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); await store.useDir(await root.getDirectoryHandle('AIC-DC licences')); store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}"""); await pg.wait_for_timeout(600)
      if name == "the folder check":
        await pg.evaluate("store.safety=null; HOME=true; drawSafety(document.getElementById('view'))"); await pg.wait_for_timeout(600)
      r = await pg.evaluate(FOOT); print(name, "credit's start, panel's foot, painting reaches the foot, writing:", r)
      assert r[0] == r[1] and r[2] and r[3] == "vertical-rl", (name, r)
    q = await pg.evaluate("""(()=>{const c=document.querySelector('.cover'); return [!!c && c.classList.contains('ctop'), (c.querySelector('.fhead .fname')||{}).textContent, !!c.querySelector('.fhead .fosvg'), !document.querySelector('#view .kicker'), (c.querySelector('.safetyq h1')||{}).textContent, document.body.classList.contains('atstart')]})()""")
    print("folder check in the cover:", q); assert q == [True, "AIC-DC licences", True, True, "Is this folder safe?", True], q
    clear = await pg.evaluate("(()=>{const d=document.querySelector('.cover .disc').getBoundingClientRect(), cx=d.left+d.width/2, cy=d.top+d.height/2, r=d.width/2; return [...document.querySelectorAll('.cover .safetyq .choice, .cover .safetyq .card, .cover .safetyq .btn, .cover .safetyq input, .cover .fhead')].filter(e=>{const b=e.getBoundingClientRect(); return [[b.right,b.top],[b.right,b.bottom]].some(([x,y])=>Math.hypot(x-cx,y-cy)<r)}).length})()")
    print("controls over the painting:", clear); assert clear == 0
    await pg.check(".cover .safetyq input[type=checkbox] >> nth=0"); await pg.check(".cover .safetyq input[type=checkbox] >> nth=1"); await pg.check(".cover .safetyq input[name=whoopen] >> nth=0")
    await pg.click("text=Use this folder"); await pg.wait_for_timeout(800)
    after = await pg.evaluate("[!!document.querySelector('.cover .clist'), !document.querySelector('.cover .safetyq'), !!(store.safety && store.safety.on_shared_drive)]"); print("answered, the folder's page:", after); assert after == [True, True, True], after
    print("errors:", errs); assert not errs, errs
    print("credit PASS")
    await b.close()
asyncio.run(main())
