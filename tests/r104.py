import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R104'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.supplied=true; S.moneyRevenue=false; ensureP('G').core=true; goId('prep-G')}""")
    await pg.wait_for_timeout(400)
    print("111 cards:", await E("[document.body.innerText.includes('Written into your founding documents'), document.body.innerText.includes('The charter states:')]"), await E("todoItems().filter(x=>/founding instruments/.test(x[1])).map(x=>whenOf(x))"))
    print("112 kept by:", await E("[...document.querySelectorAll('.constline')].map(x=>x.textContent)"))
    await E("S.gFound={done:true, how:'Articles, art. 12', lim:true}; gLimit('No entrenchment beyond a two-thirds vote'); "); print("111 limit:", await E("JSON.stringify(S.deployment.law_limits)"))
    await E("S.mode='issued'; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.issued={on:'2026-10-01'}; S._chg={l:'G', text:'x', posted:'2026-10-02'}; goId('change')"); await pg.wait_for_timeout(300)
    print("113 block:", await E("document.body.innerText.includes('The body has not yet convened')"), await E("dueItems().filter(x=>x.id==='g-first').map(x=>x.date+' '+x.cl)"))
    await E("S.events=[{id:'c1',kind:'g-convened',date:'2026-11-01'},{id:'i1',kind:'incapacity',date:'2026-11-20'}]; draw()"); await pg.wait_for_timeout(200)
    print("113 incap:", await E("document.body.innerText.includes('stands incapacitated since 20 November 2026')"), await E("keptByG()"))
    print("114:", await E("document.body.innerText.includes('Ask in writing, stating the change')"))
    print("record kept_by:", await E("record().profiles.G.kept_by"))
    print(errs); await b.close()
asyncio.run(main())
