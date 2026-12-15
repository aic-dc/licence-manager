import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(dv)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R333'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump care'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=dv; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; remember(); gateMoved(); goId('map');}"""
SAY = "Without an AI Capability this is not a Deployment under the Standard, and no licence can be issued for it (UT.2.8). At least one AI Capability is needed before you can go on."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    async def page(dv):
      pg = await b.new_page(viewport={"width": 1440, "height": 1200}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, dv); await pg.wait_for_timeout(500); return pg
    pg = await page(False); E = pg.evaluate
    nxt = await E("(()=>{const st=steps(), i=st.findIndex(x=>x.id==='map'); return st[i+1].id})()")
    state = "[S.at, (document.querySelector('#view .nav .dst')||{}).innerText||'', !!document.querySelector('#view .nav .dk.n'), !!(document.querySelector('#view .nav .dk.n')||{}).disabled, canGo('%s'), stepDone('map')]" % nxt
    t = await E(state); chk("no Capability - at, the warning, the arrow there, unavailable, the next open, done (no arrow where the map is the last step open)", t, t[:2] == ["map", SAY] and t[2] == t[3] and t[4:] == [False, False])
    t = await E("(()=>{const a=document.querySelector('#view .nav .dst a.clref'); const p=document.querySelector('#view .nav .dst p'); return [a && a.textContent, a && a.href, getComputedStyle(p).color === getComputedStyle(document.documentElement).getPropertyValue('--warn').trim() || p.getAttribute('style'), getComputedStyle(p).backgroundColor]})()")
    chk("UT.2.8 a citation, the warning colour, no shading", t, t[0] == "UT.2.8" and t[1].endswith("/#clause-UT.2.8") and "warn" in str(t[2]) and t[3] in ("rgba(0, 0, 0, 0)", "transparent"))
    await E("goId('%s')" % nxt); await pg.wait_for_timeout(200)
    t = await E("S.at"); chk("goId of the next step does not open it", t, t == "map")
    await E("S.at='%s'; draw()" % nxt); await pg.wait_for_timeout(300)
    t = await E("S.at"); chk("a place past the map falls back to it", t, t == "map")
    code = await E("idCode(S.id)"); slug = await E("stepSlug('%s')" % nxt)
    await pg.goto("http://localhost:9/m.html#/x-%s/%s" % (code, slug)); await pg.wait_for_timeout(1500)
    t = await E("[HOME, S && S.at]"); chk("an address into the next step opens the map", t, t == [False, "map"])
    await E("goId('map')"); await pg.wait_for_timeout(200)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
    t = await E("[canGo('%s'), (document.querySelector('#view .nav .dst')||{}).innerText||'']" % nxt); chk("a new Capability, unnamed and unanswered, does not count", t, t == [False, SAY])
    await pg.get_by_label("Name", exact=True).fill("Fault predictor"); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(300)
    t = await E("[canGo('%s'), (document.querySelector('#view .nav .dst')||{}).innerText||'', !!(document.querySelector('#view .nav .dk.n')||{}).disabled]" % nxt); chk("named - the hold lifts", t, t[0] is True and SAY not in t[1] and t[2] is False)
    await E("capRemove(0)"); await pg.wait_for_timeout(300)
    t = await E(state); chk("removed - the hold is back (no arrow where the map is the last step open)", t, t[:2] == ["map", SAY] and t[2] == t[3] and t[4:] == [False, False])
    await E("capAdd()"); await pg.wait_for_timeout(300); await pg.get_by_role("radio", name="Native Capability: developed by the Deployer").check(); await pg.wait_for_timeout(300)
    t = await E("canGo('%s')" % nxt); chk("an unnamed Capability with its source answered counts", t, t is True)
    await pg.close()
    pg = await page(True); E = pg.evaluate
    t = await E("[S.deployment.ai_capabilities.length, canGo('%s'), ((document.querySelector('#view .nav .dst')||{}).innerText||'').includes('Without an AI Capability')]" % nxt)
    chk("the Deliverable an AI Capability, nothing else - no hold", t, t == [1, True, False])
    await pg.close()
    print("errors:", errs); print("r333", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
if __name__ == "__main__": asyncio.run(main())
