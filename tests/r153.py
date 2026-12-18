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
    assert await pg.evaluate("[...document.querySelector('.ccorner').children].map(x=>x.textContent.trim())[1]") == "Works in Chrome or Edge, on a computer."
    assert await pg.evaluate("getComputedStyle(document.querySelector('.cover')).justifyContent") in ("flex-start", "flow-start", "start")
    t1 = await pg.evaluate("document.querySelector('.ctitle').getBoundingClientRect().top-document.querySelector('.cover').getBoundingClientRect().top"); assert await pg.evaluate("getComputedStyle(document.querySelector('.cover .chome')).color") == "rgb(211, 25, 10)"
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('F',{create:true}); await store.useDir(a); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400); t2 = await pg.evaluate("document.querySelector('.ctitle').getBoundingClientRect().top-document.querySelector('.cover').getBoundingClientRect().top"); print("title top:", t1, t2); assert t1 == t2, (t1, t2)
    assert await pg.evaluate("(()=>{const i=document.querySelector('.cover .chome').getBoundingClientRect(),c=document.querySelector('.cover').getBoundingClientRect();return i.left-c.left<40&&i.top-c.top<40})()")
    await pg.click(".cover .chome"); await pg.wait_for_timeout(500)
    st = await pg.evaluate("[store.kind, [...document.querySelectorAll('.cover .tiles .tile .tn')].map(x=>x.textContent), document.querySelectorAll('.cover .fhead').length]"); print("after home:", st); assert st == [None, ["F", "A new folder"], 0], st
    await pg.click(".cover .tiles .tile[title='Open “F”']"); await pg.wait_for_timeout(500); assert await pg.evaluate("store.kind") == "folder"
    await pg.evaluate("store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw()"); await pg.wait_for_timeout(400)
    await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000)
    marks = await pg.evaluate("[...document.querySelectorAll('#steps .n')].map(x=>x.textContent)"); print("marks:", marks)
    assert all(m in ("", "✓", "!") for m in marks), marks
    assert await pg.locator("#steps li.mode").count() == 0
    assert await pg.locator(".todo-top .bar").count() == 0
    assert await pg.locator("#steps .rh", has_text="optional").count() == 0 and await pg.locator("#steps li.grp", has_text="Scope").count() == 1
    assert await pg.locator("#steps .rh", has_text="at release").count() == 0 and await pg.locator("#steps li.grp .glock:not(.gclock)").count() == 1
    assert await pg.evaluate("['declare','scan','decl','publish'].every(id=>{const b=document.querySelector('#steps button[data-step='+id+']'); return b.closest('li').classList.contains('shut') && !b.disabled && !stepOK(id)})")
    br = await pg.evaluate("(()=>{const r=getComputedStyle(document.querySelector('#steps li:not(.blocked) .n')); return [r.display, r.borderRadius]})()"); print("n mark:", br); assert br[0] == "block" and br[1].startswith("999px"), br
    assert await pg.locator("#brand svg.bhome").count() == 1
    assert await pg.locator(".todo-top").count() == 0
    bg = await pg.evaluate("[getComputedStyle(document.querySelector('#paint')).backgroundImage.slice(0,80), getComputedStyle(document.querySelector('.app>.paintc')).backgroundImage.slice(0,80)]"); assert bg[0] == bg[1] and bg[0].startswith('url('), bg
    await pg.click("#brand"); await pg.wait_for_timeout(700); assert await pg.evaluate("[HOME, store.dir === null, !!document.querySelector('.cover .tiles, .cover .firstgo')]") == [True, True, True]
    print("errors:", errs); assert not errs, errs
    print("r153 PASS")
    await b.close()
asyncio.run(main())
