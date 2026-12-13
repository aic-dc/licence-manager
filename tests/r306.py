import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=false"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R306'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; remember(); gateMoved(); goId('choose');}""")
    await pg.wait_for_timeout(400)
    bar = "[...document.querySelectorAll('#steps li:not(.later) button[data-step]')].map(x=>x.dataset.step)"
    t = await E("[steps().map(x=>x.id).join(' '), %s, steps().length]" % bar); print("no mark - steps, the bar:", t); ok &= "params" not in t[0].split() and t[1] == t[0].split()
    await pg.get_by_label("Governance: a Requirement of Upstream Suppliers").click(); await pg.wait_for_timeout(300)
    t = await E("[steps().map(x=>x.id).join(' '), %s, held().length, stepDone('choose'), canGo('map'), canGo('params')]" % bar); print("only a Requirement - steps, the bar, held, Profiles done, Component Map open, Parameters open:", t)
    ok &= "params" not in t[0].split() and t[0].split()[t[0].split().index("choose") + 1] == "pubpage" and t[1] == t[0].split() and t[2] == 0 and t[3] is True and t[4] is True and t[5] is False
    t = await E("[allMissing().filter(x=>x[0]==='params').length, stepDone('params'), stepStarted('params'), groupOf('map')]"); print("Parameters absent - missing, done, started, the Component Map's group:", t); ok &= t == [0, False, False, "Value Chain"]
    t = await E("[document.querySelector('#view .nav .dk.n .nm').textContent]"); print("Profiles' next:", t); ok &= t == ["Licence Page"]
    await E("goId('params')"); await pg.wait_for_timeout(200)
    t = await E("[S.at, document.getElementById('toast').textContent]"); print("asked for Parameters - where, the notice:", t); ok &= t[0] == "choose" and t[1] == ""
    await E("S.at='params'; draw()"); await pg.wait_for_timeout(300)
    t = await E("[S.at, document.querySelector('#view .kicker').textContent, location.hash.includes('param')]"); print("a licence standing at Parameters with no Commitment opens at:", t); ok &= t == ["choose", "Profiles", False]
    await pg.get_by_label("Access: a Commitment").click(); await pg.wait_for_timeout(300)
    t = await E("[steps().map(x=>x.id).join(' '), %s]" % bar); print("a Commitment - steps, the bar:", t)
    ok &= t[0].split()[t[0].split().index("choose") + 1] == "params" and t[1] == t[0].split()
    await E("goId('params')"); await pg.wait_for_timeout(300)
    t = await E("[S.at, document.querySelector('#view .kicker').textContent, [...document.querySelectorAll('#view details.sec .ti')].map(x=>x.textContent)]"); print("Parameters:", t); ok &= t[0] == "params" and t[2] == ["Access"]
    print("errors:", errs); print("r306", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
