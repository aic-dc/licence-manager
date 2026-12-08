import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(500)
    E=pg.evaluate
    print("c start:", await E("!!document.querySelector('#view .ripart')")); await pg.screenshot(path="/tmp/rip1.png")
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R106'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Flowers'; S.decl.entries.deployer.legal_name='Bloom'; S.supplied=true; S.moneyRevenue=true; ensureP('R').core=true; ensureP('O').upstream=true; goId('choose')}""")
    await pg.wait_for_timeout(400)
    print("a figs:", await E("[...document.querySelectorAll('.pick svg.reach')].map(s=>s.querySelectorAll('.rg').length+':'+s.querySelector('.src').getAttribute('class'))"))
    print("d pulse:", await E("[...document.querySelectorAll('.rail .n.pulse')].map(n=>n.closest('button').dataset.step)"))
    await pg.screenshot(path="/tmp/rip2.png")
    await E("S.mode='preparing'; S.published='2026-12-03'; S.decl.signed.date='2026-12-03'; S._justIssued=true; S.mode='issued'; S.issued={on:'2026-12-03'}; goId('due')"); await pg.wait_for_timeout(300)
    print("b:", await E("[!!document.querySelector('#view .ripart'), !!document.querySelector('.burst')]")); await pg.screenshot(path="/tmp/rip3.png")
    await E("goId('events')"); await pg.wait_for_timeout(200); await pg.locator(".evcard").first.click(); await pg.wait_for_timeout(200); await pg.locator("button", has_text="Enter it").click(); await pg.wait_for_timeout(300)
    print("e:", await E("document.querySelectorAll('.ripplein').length"))
    print("print css hides:", await E("[...document.styleSheets].some(ss=>{try{return [...ss.cssRules].some(r=>r.media && /print/.test(r.media.mediaText) && /ripart/.test(r.cssText))}catch(e){return false}})"))
    print(errs); await b.close()
asyncio.run(main())
