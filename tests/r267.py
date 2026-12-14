import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":1300}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.decl.entries.deliverable='Flowers in the Box'; S.aiAtWork=false; goId('caps');}""")
    await pg.wait_for_timeout(800); ok = True; E = pg.evaluate
    r = await E("""(()=>{const f=document.querySelector('#view .f.wide.aiq'), h=f.querySelector('.help'), p=f.querySelector('.stopbox p'), box=f.closest('details.sec'), a=p.querySelector('a.clref');
      return [[...f.querySelectorAll('.seg>button:not(.segclr)')].map(x=>x.textContent), h.getBoundingClientRect().width <= parseFloat(getComputedStyle(h).maxWidth) + 1, getComputedStyle(p).fontSize, Math.round(p.getBoundingClientRect().top - f.querySelector('.seg').getBoundingClientRect().bottom) >= 30, Math.round(box.getBoundingClientRect().bottom - p.getBoundingClientRect().bottom) <= 32, a ? [a.textContent, a.getAttribute('href')] : null]})()""")
    print("answers, shorter help, stop line's size, set low, near the edge, its clause linked:", r)
    ok &= r[0] == ["yes", "no"] and r[1] and r[2] == "14px" and r[3] and r[4] and r[5] == ["UT.2.8", "https://aic-dc.net/standard/chapter-3/#clause-UT.2.8"]
    await E("draw()"); await pg.wait_for_timeout(500)
    o = await E("document.querySelector('#view details.sec[data-mk$=\"/ai\"]').open"); print("the box that stops the licence, open on arrival:", o); ok &= o is False
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); d = await E("[[...document.querySelectorAll('#view .f.yn .seg button:disabled')].length, stepOK('recip'), document.querySelector('#view .nav .dk.n') ? document.querySelector('#view .nav .dk.n').getAttribute('aria-disabled') || String(document.querySelector('#view .nav .dk.n').disabled) : 'none']"); print("with no AI Capability - buttons shut, Recipients open, the way forward:", d); ok &= d[0] == 4 and d[1] is False
    n = await E("[...document.querySelectorAll('#view details.sec.na')].map(d=>[d.querySelector('summary .ti').textContent, d.querySelector('summary .st').textContent, !!d.querySelector('p.conseq button.lk')])"); print("closed by the first answer:", n); ok &= n == [["External Supplier", "Does not apply", True], ["The Deliverable as an AI Capability", "Does not apply", True]]
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=false)")
    await pg.click("#view details.sec[data-mk$='/ai'] > summary"); await pg.wait_for_timeout(200); await pg.click("#view .f.wide.aiq .seg button:has-text('yes')"); await pg.wait_for_timeout(400)
    o = await E("[S.aiAtWork, document.querySelector('#view details.sec[data-mk$=\"/ai\"]').open]"); print("opened, answered yes - the answer, still open:", o); ok &= o == [True, True]
    await E("S.aiAtWork=true; S.supplied=false; goId('recip')"); await pg.wait_for_timeout(600); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(200)
    await E("S.aiAtWork=false; goId('caps')"); await pg.wait_for_timeout(500); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(200)
    c = await E("[...document.querySelectorAll('#view p.conseq a.clref')].map(a=>a.textContent)"); print("the clause in the closing lines:", c); ok &= c == ["UT.2.8", "UT.2.8"]
    print("errors:", errs); print("r267", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
