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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await remember_folder(a); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1200); ok = True
    E = pg.evaluate
    await E("const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; goId('caps')"); await pg.wait_for_timeout(900)
    await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"); await pg.wait_for_timeout(200)
    a = pg.locator("#view a.clref:visible", has_text="UT.2.16").first; await a.hover(); await pg.wait_for_timeout(700)
    r = await E("(()=>{const c=document.querySelector('.clcard'); return c ? [c.querySelector('.cli').textContent, c.querySelector('.cltt').textContent, c.querySelector('.clb').textContent.includes('a party other than the Deployer'), c.querySelector('.clf a').href.endsWith('#clause-UT.2.16'), c._pinned] : null})()"); print("hover:", r); ok &= r == ["UT.2.16", "Upstream Supplier", True, True, False]
    await pg.mouse.move(5, 5); await pg.wait_for_timeout(600); r = await E("!!document.querySelector('.clcard')"); print("pointer gone, card gone:", not r); ok &= not r
    n0 = len(pg.context.pages); await a.click(); await pg.wait_for_timeout(300)
    r = await E("!!document.querySelector('.clcard') && document.querySelector('.clcard')._pinned"); print("click pins, no tab:", r, len(pg.context.pages) - n0); ok &= r and len(pg.context.pages) == n0
    await pg.mouse.move(5, 5); await pg.wait_for_timeout(600); r = await E("!!document.querySelector('.clcard')"); print("pinned stays:", r); ok &= r
    await pg.keyboard.press("Escape"); r = await E("!!document.querySelector('.clcard')"); print("Escape closes:", not r); ok &= not r
    await a.click(); await pg.wait_for_timeout(200); await pg.mouse.click(5, 500); r = await E("!!document.querySelector('.clcard')"); print("outside press closes:", not r); ok &= not r
    m = await E("(()=>{const C=DATA.CLAUSES; return [Object.keys(C).length>400, !!C['A.2.1'], (C['UT.5']||[])[3]?.length>0]})()"); print("clauses bundled:", m); ok &= m == [True, True, True]
    print("errors:", errs); print("r284", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
