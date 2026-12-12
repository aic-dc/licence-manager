import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('R309',{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence();}""")
    await pg.wait_for_timeout(400)
    t = await E("S.at"); print("a new licence opens at:", t); ok &= t == "ident"
    await E("""async()=>{const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; remember(); gateMoved(); await store.save(S); draw();}""")
    await pg.wait_for_timeout(500)
    id0 = await E("S.id"); print("the licence:", id0)
    work = "async()=>{const f=await store.read(S.id, WORK); return f ? await f.text() : null}"
    before = await E(work)
    await E("goId('choose')"); await pg.wait_for_timeout(200); await E("goId('recip')"); await pg.wait_for_timeout(1500)
    after = await E(work)
    t = [before == after, '"at"' in (after or "")]; print("only the step changed - the file the same, the file names no step:", t); ok &= t == [True, False]
    t = await E("async()=>await idb.get('kv', placeKey(S.id))"); print("the place kept on the device:", t); ok &= t == "recip"
    await E("goHome()"); await pg.wait_for_timeout(500)
    t = await E("[HOME, S.at]"); print("closed:", t); ok &= t[0] is True
    after2 = await E("async()=>{const f=await store.read('%s', WORK); return f ? await f.text() : null}" % id0)
    t = '"at"' in (after2 or ""); print("closing saved no step into the file:", t); ok &= t is False
    await E("openLicence('%s')" % id0); await pg.wait_for_timeout(600)
    t = await E("[S.at, document.querySelector('#steps button[data-step].on, #steps button[aria-current]') ? 1 : 0, stepDone('recip')]"); print("opened again - at, the bar marks it, recip done:", t); ok &= t[0] == "recip" and t[2] is True
    await E("goHome()"); await pg.wait_for_timeout(300)
    await E("async()=>{await idb.del('kv', placeKey('%s'))}" % id0)
    await E("openLicence('%s')" % id0); await pg.wait_for_timeout(600)
    t = await E("[S.at, steps().map(x=>x.id).filter(canGo).find(x=>!stepDone(x)), stepDone('ident'), stepDone(S.at)]"); print("no remembered place - at, the first open step not done, ident done, this one done:", t)
    ok &= t[0] == t[1] == "choose" and t[2] is True and t[3] is False
    await E("goId('rev')"); await pg.wait_for_timeout(300); await E("goHome()"); await pg.wait_for_timeout(300)
    await E("async()=>{const st=await store.load('%s'); st.at='ident'; await store.write('%s', WORK, JSON.stringify(st));}" % (id0, id0))
    await E("openLicence('%s')" % id0); await pg.wait_for_timeout(600)
    t = await E("S.at"); print("an older file naming a step - the device's place wins:", t); ok &= t == "rev"
    await E("goHome()"); await pg.wait_for_timeout(300)
    await E("async()=>{await idb.set('kv', placeKey('%s'), 'publish')}" % id0)
    await E("openLicence('%s')" % id0); await pg.wait_for_timeout(600)
    t = await E("[S.at, canGo('publish')]"); print("a remembered step not open - at, publish open:", t); ok &= t[1] is False and t[0] != "publish"
    code = await E("idCode(S.id)"); await E("goHome()"); await pg.wait_for_timeout(300)
    await E("async()=>{await idb.set('kv', placeKey('%s'), 'recip')}" % id0)
    await pg.goto("http://localhost:9/m.html#/x-%s/" % code); await pg.wait_for_timeout(1500); await E("PRE_RELEASE=false")
    t = await E("[HOME, S && S.at]"); print("the address names the licence but no step - at:", t); ok &= t == [False, "recip"]
    await pg.goto("http://localhost:9/m.html#/x-%s/caps" % code); await pg.wait_for_timeout(1500)
    t = await E("[HOME, S && S.at]"); print("the address names a step - at:", t); ok &= t == [False, "caps"]
    print("errors:", errs); print("r309", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
