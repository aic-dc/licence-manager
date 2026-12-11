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
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Fresh cut flowers")
    await pg.evaluate("goId('deployer')"); await pg.wait_for_timeout(400); await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator("xpath=//label[starts-with(normalize-space(.), 'Legal name')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Example Flowers B.V.")
    await pg.wait_for_timeout(1300)
    part = await pg.evaluate("(()=>{const li=document.querySelector('#steps button[data-step=deployer]').closest('li'); return [li.classList.contains('part'), li.classList.contains('done')]})()"); print("Identify partly done, done:", part)
    await pg.evaluate("goId('agree')"); await pg.wait_for_timeout(700)
    seg = await pg.evaluate("(()=>{const li=document.querySelector('#steps button[data-step=deployer]').closest('li'); return [li.classList.contains('part'), getComputedStyle(li.querySelector('.n')).backgroundColor]})()"); print("Identify seen from the next step:", seg)
    assert seg == [True, "rgb(201, 219, 238)"], seg
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(900)
    await pg.click(".cover .licrow:has-text('Fresh cut flowers') .eye"); await pg.wait_for_timeout(800)
    await pg.click(".cover details.aside summary"); await pg.wait_for_timeout(300)
    await pg.click(".cover details.aside .licrow:has-text('Fresh cut flowers') .lic"); await pg.wait_for_timeout(1200)
    r = await pg.evaluate("[HOME, document.getElementById('lichead').hidden, document.querySelectorAll('.cover details.aside .licrow').length, [...document.querySelectorAll('.cover .clist > .licrow')].some(r=>r.textContent.includes('Fresh cut flowers'))]"); print("after clicking the hidden draft (home, head hidden, still hidden, back in the list):", r)
    assert r == [True, True, 0, True], r
    print("errors:", errs); assert not errs, errs
    print("r211 PASS")
    await b.close()
asyncio.run(main())
