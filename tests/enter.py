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
    await pg.wait_for_timeout(500)
    await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(80)
    g = await pg.evaluate("[document.querySelectorAll('.licghost').length, document.querySelectorAll('.openghost,.flytitle').length]"); print("new licence opening (gliding box, old ghosts):", g); assert g == [1, 0], g
    await pg.wait_for_timeout(1000)
    await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
    await pg.locator("xpath=//label[starts-with(normalize-space(.), 'The product or service the Deployment produces')]/following-sibling::*[self::textarea or self::input][1]").first.fill("Fresh cut flowers")
    await pg.wait_for_timeout(1200); assert (await pg.inner_text("#lichead .lt")).strip() == "Fresh cut flowers"
    await pg.wait_for_timeout(900); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(600)
    await pg.click(".licrow:has-text('Fresh cut flowers') .lic"); await pg.wait_for_timeout(80)
    g = await pg.evaluate("(()=>{const gh=document.querySelector('.licghost'), a=document.querySelector('#lichead .lsvg'); return [document.querySelectorAll('.licghost').length, document.querySelectorAll('.flytitle').length, a && getComputedStyle(a).visibility]})()"); print("opening (gliding box, flying title, the head's box while it glides):", g); assert g == [1, 0, "hidden"], g
    await pg.wait_for_timeout(1000)
    left = await pg.evaluate("[document.querySelectorAll('.openghost,.flytitle,.licghost').length + (getComputedStyle(document.querySelector('#lichead .lsvg')).visibility === 'hidden' ? 1 : 0), getComputedStyle(document.querySelector('.app main')).opacity, document.querySelector('.app main').className]"); print("after:", left); assert left == [0, "1", ""], left
    assert (await pg.inner_text("#view .kicker")).strip().lower() == "deliverable" and await pg.locator("#view h1").count() == 0
    head = (await pg.inner_text("#lichead .lt")).strip(); print("head:", head); assert head == "Fresh cut flowers", head
    same = await pg.evaluate("getComputedStyle(document.querySelector('#lichead .lt')).fontFamily"); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(300); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(900)
    card = await pg.evaluate("getComputedStyle(document.querySelector('.cover .clist .lic:not(.newlic) .lt')).fontFamily"); print("one face for the name:", card == same); assert card == same
    await pg.click(".licrow:has-text('Fresh cut flowers') .lic"); await pg.wait_for_timeout(1300)
    ph = await pg.evaluate("Math.round(document.querySelector('.app>.paint').getBoundingClientRect().height)"); print("strip:", ph); assert ph == 3, ph
    fs = await pg.evaluate("(()=>{const a=getComputedStyle(document.querySelector('#lichead .lt')), b=getComputedStyle(document.querySelector('#view .kicker')), c=getComputedStyle(document.querySelector('.appbar .apphere')); return [parseFloat(a.fontSize) > parseFloat(b.fontSize) + 6, b.fontFamily === c.fontFamily, a.fontFamily !== b.fontFamily]})()"); print("step title quieter, in the sans:", fs); assert fs == [True, True, True], fs
    await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(250); await pg.click("#lichead .lmcard .fclose"); await pg.wait_for_timeout(600); assert await pg.evaluate("document.getElementById('lichead').hidden")
    await pg.click(".licrow:has-text('Fresh cut flowers') .lic"); await pg.wait_for_timeout(1300)
    sec = await pg.evaluate("(()=>{ensureP('S').core=true; draw(); const L=[...document.querySelectorAll('#steps li')].map(li=>li.classList.contains('grp')?'#'+li.firstChild.textContent.trim():li.querySelector('.t')?.textContent); return [L.indexOf('#Scope Layers') > L.indexOf('#Value Chain'), L[L.indexOf('#Value Chain')+1], L[L.indexOf('#Scope Layers')+1], L[L.indexOf('#Scope Layers')+2], scopeMissing().length > 0, stepDone('layer-material')]})()"); print("deployment scope:", sec); assert sec == [True, "Component Map", "Material", "Delivery", True, False], sec
    done = await pg.evaluate("(()=>{S.scopeDocs={}; scopeLayers().forEach(ly=>S.scopeDocs[ly]=[{title:'Doc'}]); return [scopeMissing().length, stepDone('layer-material'), stepDone('layer-delivery')]})()"); assert done == [0, True, True], done
    print("errors:", errs); assert not errs, errs
    print("enter PASS")
    await b.close()
asyncio.run(main())
