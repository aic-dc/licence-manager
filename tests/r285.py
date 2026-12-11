import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900}, reduced_motion="reduce")
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await remember_folder(a); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(400); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1200); ok = True
    E = pg.evaluate
    await E("const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; ensureP('R').core=true; tidyP('R'); remember()")
    await E("S.moneyRevenue=false; gateMoved()"); await E("saveNow()"); await pg.wait_for_timeout(400)
    id = await E("S.id"); sa = await E("S.setAside"); print("Profiles set aside:", sa); ok &= sa == ["R"]
    lst = await E("(async()=>{const l=await store.list(); const o=l.find(o=>o.id===S.id); return [!!o, setAsideOf(o)]})()"); print("listed, hidden:", lst); ok &= lst == [True, False]
    await E("(async()=>{HOME=true; await markAside({id:S.id}, true)})()"); await pg.wait_for_timeout(600)
    full = await E("(async()=>{const o=await store.load('%s'); return [setAsideOf(o), o.setAside, typeof o.hidden]})()" % id); print("after hiding:", full); ok &= full == [True, ["R"], "string"]
    await E("(async()=>{await markAside({id:'%s'}, false)})()" % id); await pg.wait_for_timeout(600)
    full = await E("(async()=>{const o=await store.load('%s'); return [setAsideOf(o), o.setAside, 'hidden' in o]})()" % id); print("after unhiding:", full); ok &= full == [False, ["R"], False]
    old = await E("(async()=>{const o=await store.load('%s'); o.setAside='2026-12-01'; await store.save(o); const p=await store.load('%s'); const was=setAsideOf(p); await markAside({id:'%s'}, false); const q=await store.load('%s'); return [was, setAsideOf(q), 'setAside' in q]})()" % (id,id,id,id)); print("a date under the old key:", old); ok &= old == [True, False, False]
    print("errors:", errs); print("r285", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
