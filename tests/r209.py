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
    r = await pg.evaluate("""(()=>{const lis=[...document.querySelectorAll('#steps li')].filter(l=>l.querySelector('button[data-step]')); const vis=l=>{const t=l.querySelector('.t').getBoundingClientRect(); return t.width>2};
      const cur=lis.find(l=>l.querySelector('button[aria-current=step]')), n=getComputedStyle(cur.querySelector('.n')), ag=lis.find(l=>l.querySelector('[data-step=agree]')), sh=lis.find(l=>l.querySelector('[data-step=publish]'));
      return [lis.filter(vis).map(l=>l.querySelector('[data-step]').dataset.step).join(','), n.borderRadius, parseFloat(n.height) <= 10, n.boxShadow.includes('inset'), getComputedStyle(sh.querySelector('.n')).backgroundImage.includes('repeating-linear-gradient'), sh.classList.contains('shut'), sh.querySelector('button').dataset.name.startsWith('Publish'), document.querySelector('#steps li.grp.gcur').textContent.trim().toLowerCase().startsWith('deployment')]})()""")
    print("names shown, segment radius, thin, current outlined, shut hatched, shut marked, folded name on tooltip, current group:", r)
    assert r[0] == "" and r[2:] == [True, True, True, True, True, True], r
    await pg.evaluate("goId('agree')"); await pg.wait_for_timeout(700)
    shown = await pg.evaluate("[...document.querySelectorAll('#steps li')].filter(l=>l.querySelector('button[data-step]') && l.querySelector('.t').getBoundingClientRect().width>2).map(l=>l.querySelector('[data-step]').dataset.step).join(',')"); print("on Carrying the Licence, names shown:", shown); assert shown == "", shown
    print("errors:", errs); assert not errs, errs
    print("r209 PASS")
    await b.close()
asyncio.run(main())
