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
    await pg.evaluate("['S','O','G'].forEach(l=>ensureP(l).core=true); draw(); goId('prep-O')"); await pg.wait_for_timeout(900)
    w = await pg.evaluate("[...document.querySelectorAll('#steps li.grp')].map(g=>Math.round(g.getBoundingClientRect().width))"); print("group widths:", w); assert max(w) - min(w) <= 12, w
    r = await pg.evaluate("""(()=>{const ts=[...document.querySelectorAll('#steps li.incur .t')], bs=ts.map(t=>t.getBoundingClientRect()), letters=ts.map(t=>getComputedStyle(t,'::before').content); const tops=bs.map(b=>b.top), oneLine=Math.max(...tops)-Math.min(...tops)<=3, apart=bs.every((b,i)=>i===0||b.left>=bs[i-1].right+8);
      return [letters.join(''), oneLine, apart]})()""")
    print("letters, one line, apart:", r); assert r == ['"S""O""G"', True, True], r
    await pg.click("#steps li.grp:has-text('Records')"); await pg.wait_for_timeout(700); at = await pg.evaluate("S.at"); print("a group's name goes to:", at); assert at == "notes", at
    pill = await pg.evaluate("[(document.querySelector('.app>.appbar .whopill .wn')||{}).textContent, !document.querySelector('.whopill').hidden]"); print("pill:", pill); assert pill == ["Amara", True], pill
    await pg.click(".whopill"); await pg.wait_for_timeout(700); await pg.fill("#me-in", "Ann"); await pg.click("text=Go on"); await pg.wait_for_timeout(700)
    back = await pg.evaluate("[S.at, document.querySelector('.whopill .wn').textContent, store.me]"); print("after changing the name:", back); assert back == ["notes", "Ann", "Ann"], back
    print("errors:", errs); assert not errs, errs
    print("r215 PASS")
    await b.close()
asyncio.run(main())
