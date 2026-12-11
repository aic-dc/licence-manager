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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true});
      const hs=[]; for (const n of ['Other folder','AIC-DC licences']) hs.push(await root.getDirectoryHandle(n,{create:true})); for (const x of hs) await remember_folder(x); await store.useDir(hs[1]); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400)
    for name,who in (("Fresh cut flowers","Example Flowers B.V."),("Route planning","Transit Lab SRL")):
      await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
      await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
      await pg.evaluate("goId('deployer')"); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.locator("xpath=//label[starts-with(normalize-space(.), 'Legal name')]/following-sibling::*[self::textarea or self::input][1]").first.fill(who); await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(300)
      await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
      await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill(name)
      await pg.wait_for_timeout(900); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(500)
    sh = await pg.evaluate("getComputedStyle(document.querySelector('.cover .clist .lic:not(.newlic)')).boxShadow"); print("card shadow:", sh[:60]); assert sh != "none"
    await pg.click(".cover .clist .lic:has-text('Fresh cut flowers')"); await pg.wait_for_timeout(500)
    assert await pg.evaluate("document.getElementById('fmenu').childElementCount") == 0
    assert await pg.locator(".todo-top").count() == 0 and await pg.locator("#home").count() == 0
    assert await pg.locator(".rail .lsw").count() == 0
    head = await pg.evaluate("[document.querySelector('#lichead .lk2').textContent, document.querySelector('#lichead .lt').textContent, !!document.querySelector('#lichead .lopen .lsvg')]"); print("head:", head); assert head == ["Licence", "Fresh cut flowers", True], head
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(500)
    items = await pg.locator("#lichead .lmcard .fn").all_inner_texts(); print("licence menu:", items); assert items[0] == "Close this licence" and "Route planning" in items and "Fresh cut flowers" not in items and items[-1] == "Start a new licence", items
    await pg.click("#lichead .lmcard .fi:has-text('Route planning')"); await pg.wait_for_timeout(900)
    assert await pg.evaluate("stateOf(S).title") == "Route planning"
    assert (await pg.inner_text("#lichead .lt")).strip() == "Route planning"
    assert await pg.evaluate("S.at") == "ident"
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(400); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(700)
    assert await pg.evaluate("HOME") and await pg.locator(".cover .clist .licrow").count() == 2
    print("errors:", errs); assert not errs, errs
    print("r161 PASS")
    await b.close()
asyncio.run(main())
