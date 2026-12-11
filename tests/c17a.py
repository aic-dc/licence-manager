import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1300}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('DV',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.decl.entries.deliverable='Model X'; goId('status');}""")
    await pg.wait_for_timeout(300)
    print("steps:", await pg.evaluate("steps().map(s=>s.id).join(',')"))
    print("shortcut on agree:", await pg.locator(".headband, .filled-aside, aside").count())
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator(".f.yn", has_text="supplied to anyone yet").get_by_role("button", name="no").click(); await pg.wait_for_timeout(200)
    print("agree done:", await pg.evaluate("stepDone('agree')"), "| lists shown:", await pg.locator("details.sec").count())
    await pg.evaluate("goId('choose')"); await pg.wait_for_timeout(300)
    print("disabled core:", await pg.evaluate("[...document.querySelectorAll('.pick')].map(r=>r.querySelector('.pl').textContent+':'+(!r.querySelector('input.sw')||r.querySelector('input.sw').disabled))"))
    print(await pg.evaluate("[...document.querySelectorAll('.brings')].map(x=>x.textContent.slice(0,60))"))
    await pg.screenshot(path="/tmp/c17a.png", full_page=True)
    await pg.evaluate("ensureP('O').core=true; remember(); goId('prep-O')"); await pg.wait_for_timeout(300)
    print("O first-supply card:", await pg.locator(".readcard", has_text="Due at the first supply").count(), "| O cards:", await pg.evaluate("[...document.querySelectorAll('details.sec .ti')].map(x=>x.textContent).join('; ')"))
    await pg.evaluate("S.supplied=true; S.deployment.supply_agreements=[{form:'terms',dealing:'x',refers_to_licence:true}]; goId('choose')"); await pg.wait_for_timeout(300)
    print("supplied, disabled core:", await pg.evaluate("[...document.querySelectorAll('.pick')].map(r=>!r.querySelector('input.sw')||r.querySelector('input.sw').disabled).join(',')"))
    print(errs); await b.close()
asyncio.run(main())
