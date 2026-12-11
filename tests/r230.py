import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); ok=True; errs=[]
    for rm in ("no-preference", "reduce"):
      pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion=rm); pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
      await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.aiAtWork=true; S.supplied=false; ['S','O'].forEach(l=>ensureP(l).core=true); draw();}""")
      await pg.wait_for_timeout(300)
      Q = "(()=>{const s=document.querySelector('.app>svg.hereline'), t=document.querySelector('#steps li.incur button[aria-current=step] .t'), d=s&&s.querySelector('.ln').getAttribute('d'); return [!!s, s?s.querySelectorAll('circle').length:0, d, getComputedStyle(t).color, getComputedStyle(document.querySelector('#steps li.incur button[aria-current=step]'),'::after').borderBottomColor]})()"
      await pg.evaluate("goId('prep-O')"); await pg.wait_for_timeout(200); a = await pg.evaluate(Q)
      print(rm, "on arriving at Openness: line, dots laying it, path, name colour, notch colour:", a)
      ok &= a[0] and a[3] == "rgb(211, 25, 10)" and a[4] == "rgb(211, 25, 10)" and len(a[2].split()) > 4 and ((a[1] > 10) if rm == "no-preference" else a[1] == 0)
      await pg.wait_for_timeout(2000); await pg.evaluate("draw()"); await pg.wait_for_timeout(100); a2 = await pg.evaluate(Q); print(rm, "redrawn in the same step, dots:", a2[1]); ok &= a2[0] and a2[1] == 0
      await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(1900); a3 = await pg.evaluate(Q); print(rm, "at Identify, the path:", a3[2]); ok &= a3[2].count("V") == 1 and "H" not in a3[2]
      await pg.click("#view .nav .dk.n"); await pg.wait_for_timeout(150)
      f = await pg.evaluate("[S.at, document.querySelectorAll('.app>svg.footdots circle').length, !!document.querySelector('#view .nav .dk.n.going')]"); print(rm, "150 ms after a click on the foot's way forward: step, red dots, going:", f)
      ok &= (f == ["ident", f[1], True] and f[1] > 5) if rm == "no-preference" else (f == ["agree", 0, False])
      await pg.wait_for_timeout(600); at = await pg.evaluate("S.at"); print(rm, "then at:", at); ok &= at == "agree"
      await pg.set_viewport_size({"width":700,"height":900}); await pg.wait_for_timeout(300); v = await pg.evaluate("getComputedStyle(document.querySelector('.app>svg.hereline')||document.body).display"); print(rm, "narrow screen, the line:", v); ok &= v == "none"
      await pg.close()
    print("errors:", errs); print("r230", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
