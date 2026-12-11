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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.decl.entries.deliverable='Transit'; goId('caps');}""")
    await pg.wait_for_timeout(300); ok = True
    await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(150)
    vis = "(()=>[...document.querySelectorAll('#view .segclr')].map(c=>getComputedStyle(c).display!=='none'))()"
    a = await pg.evaluate(vis); print("before any answer, Clear shown:", a); ok &= bool(a) and not any(a)
    await pg.click("#view .f.wide .seg button:has-text('Yes')"); await pg.wait_for_timeout(200); await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(150)
    lv = await pg.evaluate("(()=>{const c=[...document.querySelectorAll('#view .segclr')].find(c=>getComputedStyle(c).display!=='none'); const s=c.parentElement.getBoundingClientRect(), r=c.getBoundingClientRect(); return [S.aiAtWork, Math.abs(s.bottom - r.bottom) <= 6, r.left > s.right]})()")
    print("answered Yes: the answer, Clear level with the foot, beside:", lv); ok &= lv == [True, True, True]
    await pg.click("#view .segclr >> visible=true"); await pg.wait_for_timeout(200); c = await pg.evaluate("S.aiAtWork === undefined"); print("cleared:", c); ok &= c
    await pg.evaluate("goId('recip')"); await pg.wait_for_timeout(200); await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    h = await pg.evaluate("document.querySelector('#view .f.yn .help').textContent"); print("Supplied help:", h); ok &= h.startswith("Supplied means made available to anyone, paid or free.")
    await pg.click("#view .f.yn .seg button:has-text('no')"); await pg.wait_for_timeout(200); await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    q = await pg.evaluate("(()=>{const p=document.querySelector('#view p.conseq'); return p && [p.textContent.slice(0,40), getComputedStyle(p).fontStyle, !document.querySelector('#view details.sec[data-mk$=supply] p.conseq')]})()"); print("the line it brings, none under Supply:", q); ok &= q is not None and q[1] == "italic" and q[2]
    await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.click("#view .f.yn .segclr"); await pg.wait_for_timeout(200); c = await pg.evaluate("[S.supplied === undefined, !document.querySelector('#view details.sec[data-mk$=supply] p.conseq')]"); print("cleared, line gone:", c); ok &= c == [True, True]
    print("errors:", errs); print("r253", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
