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
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; await newLicence(); S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.decl.entries.deployer.legal_form_and_registration='Municipality'; draw();}""")
    await pg.wait_for_timeout(700); ok = True; E = pg.evaluate
    OPEN = "document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)"
    s = await E("steps().filter(x=>groupOf(x.id)==='Deployment').map(x=>x.id+':'+shortT(x)).join(' ')"); print("the Deployment band:", s); ok &= s == "ident:Deliverable deployer:Deployer caps:AI Capabilities recip:Recipients rev:Revenue"
    d = await E("[stepDone('ident'), document.querySelectorAll('#view .f.wide .seg').length]"); print("the Deliverable done with its name, no question in it:", d); ok &= d == [True, 0]
    await E("goId('caps')"); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view details.sec .ti')].map(x=>x.textContent)"); print("AI Capabilities:", t); ok &= t == ["AI Capability", "External Supplier", "The Deliverable as an AI Capability"]
    await E(OPEN); dis = await E("[...document.querySelectorAll('#view .f.yn .seg')].map(g=>g.querySelectorAll('button:disabled').length)"); print("before the AI question, the two others open to answer:", dis); ok &= dis == [0, 0]
    await pg.click("#view .f.wide .seg button:has-text('No')"); await pg.wait_for_timeout(300)
    r = await E("[stepOK('deployer'), stepOK('caps'), stepOK('recip'), stepOK('choose'), document.querySelectorAll('#steps .gwarn').length]"); print("no AI Capability - Deployer, AI Capabilities, Recipients, Profiles open; warning:", r); ok &= r == [True, True, False, False, 1]
    await E(OPEN); await pg.click("#view .f.wide .seg button:has-text('Yes')"); await pg.wait_for_timeout(300); await E(OPEN)
    await pg.locator(".f.yn", has_text="itself an AI Capability").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(250); await E(OPEN)
    await pg.locator(".f.yn", has_text="supplied by a party external").get_by_role("button", name="no").click(); await pg.wait_for_timeout(250)
    r = await E("[stepDone('caps'), hasUp(), hasDown()]"); print("answered - done, upstream, downstream:", r); ok &= r == [True, False, None]
    await E("goId('recip')"); await pg.wait_for_timeout(300); await E(OPEN)
    bo = await E("[...document.querySelectorAll('#view .f.yn')].find(f=>/into their product or service/.test(f.textContent)).querySelectorAll('button:disabled').length"); print("building on it shut while not supplied:", bo); ok &= bo == 2
    await pg.locator(".f.yn", has_text="supplied to anyone yet").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(250); await E(OPEN)
    r = await E("[stepDone('recip'), allMissing().filter(x=>x[0]==='recip').map(x=>x[1]), document.querySelectorAll('#view .f.yn').length]"); print("supplied - done, still needed, questions:", r); ok &= r[0] is False and r[1] == ["Whether any external party builds the Deliverable into their product or service"] and r[2] == 2
    await pg.locator(".f.yn", has_text="into their product or service").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(250)
    r = await E("[hasDown(), stepDone('recip')]"); print("downstream, done:", r); ok &= r == [True, True]
    await E("S.moneyRevenue=true; goId('choose')"); await pg.wait_for_timeout(300)
    t = await E("[...document.querySelectorAll('#view .mxt tr[data-l]')].map(r=>[...r.querySelectorAll('.mxd:not(.shut):not([data-k=core])')].map(b=>b.dataset.k).join('+'))[0]"); print("the party positions open:", t); ok &= t == "downstream"
    await E("S.delivIsAI=false; draw()"); await pg.wait_for_timeout(250)
    r = await E("[hasDown(), document.querySelectorAll('#view .mxd:not(.shut):not([data-k=core])').length]"); print("the Deliverable not an AI Capability - downstream, open party positions:", r); ok &= r == [False, 0]
    await E("delete S.moneyRevenue; goId('rev')"); await pg.wait_for_timeout(300)
    r = await E("[document.querySelector('#view .kicker').textContent, [...document.querySelectorAll('#view details.sec .ti')].map(x=>x.textContent), stepDone('rev')]"); print("Revenue:", r); ok &= r == ["Revenue", ["Revenue"], False]
    await E(OPEN); await pg.locator(".f.yn", has_text="generate revenue").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(250)
    r = await E("[stepDone('rev'), atOf('deployment-status'), stepSlug('recip')]"); print("done, the old address, the new one:", r); ok &= r == [True, "recip", "recipients"]
    print("errors:", errs); print("r259", "PASS" if ok and not errs else "FAIL")
    await b.close()
asyncio.run(main())
