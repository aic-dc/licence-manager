import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    await pg.evaluate("const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; ['S','O','G'].forEach(l=>ensureP(l).core=true); draw(); goId('prep-O')")
    w = await pg.evaluate("(()=>{const out=[]; let cur=null; [...document.getElementById('steps').children].forEach(li=>{ if(li.classList.contains('grp')){cur=[]; out.push(cur);} else if(li.querySelector('button[data-step]')&&cur) cur.push(li.querySelector('.n').getBoundingClientRect()); }); return out.map(rs=>[Math.round(rs[rs.length-1].right-rs[0].left), rs.length])})()"); print("group capsule widths and steps:", w); u = [(x + 12) / max(1, k / 2) for x, k in w]; assert max(u) / min(u) < 1.06, w
    r = await pg.evaluate("""(()=>{const ts=[...document.querySelectorAll('#steps li.incur .t')], letters=ts.map(t=>getComputedStyle(t,'::before').content), shown=ts.filter(t=>t.getBoundingClientRect().width>2);
      return [shown.map(t=>t.textContent).join(''), shown.length, shown[0] && shown[0].closest('button').getAttribute('aria-current')]})()""")
    print("name shown, names shown, the one shown is current:", r); assert r == ['', 0, None], r
    await pg.click("#steps li.grp:has-text('Records')"); await pg.wait_for_timeout(700); at = await pg.evaluate("S.at"); print("a group's name goes to:", at); assert at == "prep-S", at
    pill = await pg.evaluate("[(document.querySelector('.app>.appbar .whopill .wn')||{}).textContent, !document.querySelector('.whopill').hidden]"); print("pill:", pill); assert pill == ["Amara", True], pill
    await pg.click(".whopill"); await pg.wait_for_timeout(700); await pg.fill("#me-in", "Ann"); await pg.click("text=Go on"); await pg.wait_for_timeout(700)
    back = await pg.evaluate("[S.at, document.querySelector('.whopill .wn').textContent, store.me]"); print("after changing the name:", back); assert back == ["prep-S", "Ann", "Ann"], back
    print("errors:", errs); assert not errs, errs
    print("r215 PASS")
    await b.close()
asyncio.run(main())
