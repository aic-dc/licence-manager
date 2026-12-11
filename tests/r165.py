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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400)
    for name in ("Fresh cut flowers","Test - Skyrockets"):
      await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
      await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
      await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill(name)
      await pg.wait_for_timeout(900); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(500)
    assert (await pg.locator(".cover .lhead .lk").inner_text()).lower() == "licences in this folder"; assert await pg.locator(".cover .clist .licrow").count() - await pg.locator(".cover details.aside .licrow").count() == 2
    await pg.click(".licrow:has-text('Test - Skyrockets') .eye"); await pg.wait_for_timeout(800)
    lk = (await pg.locator(".cover .lhead .lk").inner_text()).lower(); print("heading:", lk); assert lk == "licences in this folder", lk; assert await pg.locator(".cover .clist .licrow").count() - await pg.locator(".cover details.aside .licrow").count() == 1
    assert await pg.locator(".cover details.aside summary").inner_text() == "Hidden (1)"
    await pg.click(".licrow:has-text('Fresh cut flowers') .lic"); await pg.wait_for_timeout(1300); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(500)
    hid = await pg.evaluate("[document.querySelector('#lichead .lmcard .lhid>summary').textContent, [...document.querySelectorAll('#lichead .lmcard .lhid .fn')].map(x=>x.textContent)]"); print("licence menu hidden fold:", hid); assert hid == ["Hidden (1)", ["Test - Skyrockets"]], hid
    await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(700)
    await pg.click(".licrow:has-text('Fresh cut flowers') .eye"); await pg.wait_for_timeout(800)
    lk = (await pg.locator(".cover .lhead .lk").inner_text()).lower(); print("all hidden:", lk); assert lk == "licences in this folder", lk; assert await pg.locator(".cover .clist .licrow").count() - await pg.locator(".cover details.aside .licrow").count() == 0; assert await pg.locator(".cover details.aside summary").inner_text() == "Hidden (2)"
    await pg.click(".cover details.aside summary"); await pg.wait_for_timeout(200)
    await pg.click(".cover details.aside .licrow:has-text('Fresh cut flowers') .eye"); await pg.wait_for_timeout(800)
    assert await pg.locator(".cover details.aside summary").inner_text() == "Hidden (1)"
    files = await pg.evaluate("(async()=>{const r=[]; for await (const [n] of store.dir.entries()) r.push(n); return r.sort()})()"); print("folder:", files); assert len([f for f in files if not f.endswith('.json') and not f.endswith('.txt')]) == 2
    await pg.reload(); await pg.wait_for_timeout(500)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); await store.useDir(await root.getDirectoryHandle('AIC-DC licences')); store.me='U'; store.safety={confirmed_on:'2026-12-10',by:'U'}; HOME=true; draw();}"""); await pg.wait_for_timeout(600)
    assert await pg.locator(".cover details.aside summary").inner_text() == "Hidden (1)"
    await pg.click(".cover details.aside summary"); await pg.wait_for_timeout(200)
    await pg.click(".cover details.aside .licrow .eye"); await pg.wait_for_timeout(800)
    lk = (await pg.locator(".cover .lhead .lk").inner_text()).lower(); print("after put back:", lk); assert lk == "licences in this folder" and await pg.locator(".cover .clist .licrow").count() - await pg.locator(".cover details.aside .licrow").count() == 2 and await pg.locator(".cover details.aside").count() == 0
    print("errors:", errs); assert not errs, errs
    print("r165 PASS")
    await b.close()
asyncio.run(main())
