import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    for w,hh in ((1360,900),(1100,800),(390,800)):
      pg=await b.new_page(viewport={"width":w,"height":hh}); pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
      assert await pg.evaluate("document.documentElement.scrollWidth") == w, w
      await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true});
        const hs=[]; for (let i=1;i<=8;i++) hs.push(await root.getDirectoryHandle('Test folder'+i,{create:true}));
        for (const x of hs) await remember_folder(x); await store.useDir(hs[7]); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
      await pg.wait_for_timeout(500); await pg.click(".fsw>summary"); await pg.wait_for_timeout(300)
      await pg.evaluate("document.querySelector('.fswp').scrollIntoView({block:'end'})"); await pg.wait_for_timeout(200)
      top = await pg.evaluate("(()=>{const els=[...document.querySelectorAll('.fswp button')]; const last=els[els.length-1]; const r=last.getBoundingClientRect(); const e=document.elementFromPoint(r.left+20, r.top+r.height/2); return last.contains(e)||e===last})()")
      print(w, "last item of the menu on top:", top); assert top, w
      assert await pg.evaluate("document.documentElement.scrollWidth") == w, w
    pg=await b.new_page(viewport={"width":1360,"height":900}); pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true});
      const hs=[]; for (let i=1;i<=3;i++) hs.push(await root.getDirectoryHandle('Test folder'+i,{create:true}));
      for (const x of hs) await remember_folder(x); await store.useDir(hs[2]); store.me='T'; store.safety={confirmed_on:'2026-12-10',by:'T'}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400)
    await pg.click("text=Start a new licence"); await pg.wait_for_timeout(1000); await pg.click("#lichead .lsw2>summary"); await pg.wait_for_timeout(500)
    fams = await pg.evaluate("[...new Set([...document.querySelectorAll('#lichead .lsw2 *')].filter(e=>e.childElementCount===0 && e.textContent.trim()).map(e=>getComputedStyle(e).fontFamily.split(',')[0]))]")
    sans = await pg.evaluate("getComputedStyle(document.querySelector('.appbar .apphere')).fontFamily.split(',')[0]")
    print("faces in the bar's menu:", fams, "the site's sans:", sans); assert fams == [sans], fams
    assert await pg.locator("#lichead .lsw2", has_text="Start a new licence").count() == 1 and await pg.locator(".rail .fmenu").count() == 0
    print("errors:", errs); assert not errs, errs
    print("r159 PASS")
    await b.close()
asyncio.run(main())
