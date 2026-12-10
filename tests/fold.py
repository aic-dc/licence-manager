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
      const hs=[]; for (const n of ['AIC-DC licences','Other']) hs.push(await root.getDirectoryHandle(n,{create:true}));
      const f=await (await hs[0].getFileHandle('folder-check.json',{create:true})).createWritable(); await f.write(JSON.stringify({confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true})); await f.close();
      for (const x of hs) await remember_folder(x); store.me='Amara'; store.dir=null; store.kind=null; store.pending=null; HOME=true; draw();}""")
    await pg.wait_for_timeout(600)
    tab = await pg.evaluate("getComputedStyle(document.querySelector('.cover .tile:not(.new)'),'::before').content"); print("tab:", tab); assert tab not in ("none", "normal")
    cr = await pg.evaluate("(()=>{const c=document.querySelector('.cover-credit'); return [getComputedStyle(c).writingMode, Math.round(c.getBoundingClientRect().left) >= Math.round(document.querySelector('.cover').getBoundingClientRect().right)]})()"); print("credit upright beside the panel:", cr); assert cr == ["vertical-rl", True], cr
    await pg.click(".tile[title='Open “AIC-DC licences”']"); await pg.wait_for_timeout(120)
    ghosts = await pg.evaluate("document.querySelectorAll('.flyghost').length"); print("gliding:", ghosts); assert ghosts == 1
    await pg.wait_for_timeout(900); assert await pg.evaluate("document.querySelectorAll('.flyghost').length") == 0
    pos = await pg.evaluate("(()=>{const f=document.querySelector('.cover .fopen .fosvg').getBoundingClientRect(), h=document.querySelector('.cover .fhead').getBoundingClientRect(), sw=document.querySelector('.cover .fopen .fsw').getBoundingClientRect(); return [Math.round(h.right-f.right), sw.top>f.top && sw.bottom<f.bottom]})()"); print("open folder:", pos); assert pos[0] < 30 and pos[1]
    line = (await pg.inner_text(".cover .fsafe")).strip(); print("line:", line); assert line.startswith("Checked by Amara on 10 December 2026: safe."), line
    kick = (await pg.inner_text(".cover .fhead .fk2")).strip().lower(); assert kick == "folder", kick
    await pg.click(".cover .fopen .fsw>summary"); await pg.wait_for_timeout(300)
    menu = await pg.evaluate("[...document.querySelectorAll('.cover .fswp .fn, .cover .fswp .fk')].map(x=>x.textContent.trim())"); print("menu:", menu)
    assert menu[0] == "Close this folder" and menu[1].lower() == "open another" and menu[-1] == "A new folder" and "AIC-DC licences" not in menu and "Other" in menu, menu
    assert await pg.locator(".cover .fswp .x").count() == 0 and await pg.locator(".cover .fswp .fic svg").count() == len(menu) - 1
    await pg.click(".cover .fopen .fsw>summary"); await pg.wait_for_timeout(200)
    bar = await pg.inner_text(".cover .coverhere"); assert bar.startswith("Works on your drive"), bar
    await pg.evaluate("store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:false,more_than_one_person_can_open_it:true}; HOME=true; draw();"); await pg.wait_for_timeout(500)
    line = (await pg.inner_text(".cover .fsafe")).strip(); print("line:", line); assert line == "Checked by Amara on 10 December 2026: not yet safe. Check it now", line
    print("errors:", errs); assert not errs, errs
    print("fold PASS")
    await b.close()
asyncio.run(main())
