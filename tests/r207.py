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
    Q = """(()=>{const d=document.querySelector('#view details.sec'); return [d.classList.contains('lone'), d.open, getComputedStyle(d.querySelector(':scope>summary')).display, [...d.querySelectorAll('.body .f>label .cl')].filter(c=>getComputedStyle(c).display!=='none').map(c=>c.textContent), document.querySelector('#view p.lead').textContent]})()"""
    await pg.click("#view .lead"); await pg.wait_for_timeout(300)
    r = await pg.evaluate(Q); print("Deliverable - lone, open, head, references shown, lead:", r)
    assert r == [True, True, "none", ["UT.2.9"], "The product or service the Deployment produces or provides."], r
    await pg.evaluate("goId('deployer')"); await pg.wait_for_timeout(400)
    r2 = await pg.evaluate(Q); print("Deployer:", r2); assert r2 == [True, True, "none", ["UT.2.12", "UT.3.1(a)"], "Who issues the licence."], r2
    await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(400)
    await pg.evaluate("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    lab = await pg.evaluate("[document.querySelector('#view [data-k=deliverable] textarea').getAttribute('aria-label'), document.querySelector('#view [data-k=deliverable]>label').className]"); print("the field's name, for screen readers, and its references alone:", lab); assert lab == ["The product or service the Deployment produces or provides", "refonly"], lab
    print("errors:", errs); assert not errs, errs
    print("r207 PASS")
    await b.close()
asyncio.run(main())
