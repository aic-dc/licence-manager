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
      await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
      await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.supplied=false; ['S','O'].forEach(l=>ensureP(l).core=true); draw();}""")
      await pg.wait_for_timeout(300)
      Q = "(()=>{const s=document.querySelector('.app>svg.hereline'), t=document.querySelector('#steps li.incur button[aria-current=step] .t'), d=s&&s.querySelector('.ln').getAttribute('d'); return [!!s, s?s.querySelectorAll('circle').length:0, d, getComputedStyle(t).color, getComputedStyle(document.querySelector('#steps li.incur button[aria-current=step]'),'::after').borderBottomColor]})()"
      await pg.evaluate("goId('prep-O')"); await pg.wait_for_timeout(200); a = await pg.evaluate(Q)
      print(rm, "on arriving at Openness: line, dots laying it, path, name colour, notch colour:", a)
      ok &= a[0] and a[3] == "rgb(211, 25, 10)" and a[4] == "rgb(211, 25, 10)" and len(a[2].split()) > 4 and ((a[1] > 10) if rm == "no-preference" else a[1] == 0)
      await pg.wait_for_timeout(2000); await pg.evaluate("draw()"); await pg.wait_for_timeout(100); a2 = await pg.evaluate(Q); print(rm, "redrawn in the same step, dots:", a2[1]); ok &= a2[0] and a2[1] == 0
      await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(1900); a3 = await pg.evaluate(Q); print(rm, "at Identify, the path:", a3[2])
      LAND = "(()=>{const k=document.querySelector('#view > .kicker'), tw=document.createTreeWalker(k,NodeFilter.SHOW_TEXT); let n; while((n=tw.nextNode())) if(n.nodeValue.trim().length>1) break; const o=n.nodeValue.search(/\\S/), r1=document.createRange(), r2=document.createRange(); r1.setStart(n,o); r1.setEnd(n,o+1); r2.setStart(n,o+1); r2.setEnd(n,o+2); const A=document.querySelector('.app').getBoundingClientRect(), d=document.querySelector('.app>svg.hereline .ln').getAttribute('d').split(' '), xe=+(d.filter(x=>x.startsWith('H')).pop()||d[0]).replace(/[MH]/,''); return [Math.round((r1.getBoundingClientRect().right+r2.getBoundingClientRect().left)/2-A.left), xe]})()"
      for st8 in ("ident", "prep-O"):
        await pg.evaluate(f"goId('{st8}')"); await pg.wait_for_timeout(1900); lx = await pg.evaluate(LAND); print(rm, st8, "between the title's first two letters, the line's end:", lx); ok &= abs(lx[0] - lx[1]) <= 1
      await pg.evaluate("goId('ident')"); await pg.wait_for_timeout(1900)
      await pg.click("#view .nav .dk.n"); await pg.wait_for_timeout(150)
      f = await pg.evaluate("(()=>{const s=document.querySelector('.app>svg.footdots'), p=s&&s.querySelector('path'), A=document.querySelector('.app').getBoundingClientRect(), B=document.querySelector('#view .nav.dock').getBoundingClientRect(), y0=p?+p.getAttribute('d').split(' ')[1]:null; return [S.at, s?s.querySelectorAll('circle').length:0, !!document.querySelector('#view .nav .dk.n.going'), y0!==null && y0 < B.top-A.top]})()"); print(rm, "150 ms after a click on the foot's way forward: step, red dots, going, starting above the bar:", f)
      ok &= (f[0] == "ident" and f[1] > 5 and f[2] and f[3]) if rm == "no-preference" else (f == ["deployer", 0, False, False])
      await pg.wait_for_timeout(1300); at = await pg.evaluate("S.at"); print(rm, "then at:", at); ok &= at == "deployer"
      await pg.set_viewport_size({"width":700,"height":900}); await pg.wait_for_timeout(300); v = await pg.evaluate("getComputedStyle(document.querySelector('.app>svg.hereline')||document.body).display"); print(rm, "narrow screen, the line:", v); ok &= v == "none"
      await pg.close()
    print("errors:", errs); print("r230", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
