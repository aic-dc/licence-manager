import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SAY = "Not yet included in this version of the Licence Manager."
LATER = lambda i: i == "scope" or i.startswith("layer-") or i.startswith("prep-") or i in ("notes", "law")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); pg = await b.new_page(viewport={"width": 1440, "height": 1000}, reduced_motion="reduce"); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("PRE_RELEASE=true"); E = pg.evaluate; ok = True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('R320',{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; for (const l of ['R','S','G']) ensureP(l).core=true; S.profiles.G={charter:{title:'The Charter kept before'}}; remember(); gateMoved(); goId('agree');}""")
    await pg.wait_for_timeout(500)
    ids = await E("steps().map(x=>x.id)"); later = [i for i in ids if LATER(i)]; print("later steps:", later); ok &= "layer-material" in later and "prep-G" in later and "notes" in later and "law" in later
    t = await E("[...document.querySelectorAll('#steps li.grp')].map(g=>[g.firstChild.textContent.trim(), !!g.querySelector('.gclock'), !!g.querySelector('.glock:not(.gclock)'), (g.querySelector('.glock .lockcard')||{}).textContent || ''])")
    print("group titles - name, clock, lock, card:", t)
    ok &= [x for x in t if x[1]] == [["Deployment Scope", True, False, SAY], ["Records", True, False, SAY]] and any(x[0] == "Issue" and x[2] and "first edition" in x[3] for x in t)
    t = await E("[...document.querySelectorAll('#steps button[data-step]')].map(b=>[b.dataset.step, b.closest('li').className.includes('later'), b.title, getComputedStyle(b.querySelector('.n')).backgroundImage.includes('repeating-linear-gradient'), getComputedStyle(b.querySelector('.n')).backgroundImage.includes('url(')])")
    seg = {x[0]: x for x in t}
    ok &= all(seg[i][1] and not seg[i][2].endswith(SAY) and seg[i][3] and not seg[i][4] for i in later); print("each later segment striped, no icon, the tip:", all(seg[i][1] and not seg[i][2].endswith(SAY) and seg[i][3] and not seg[i][4] for i in later))
    t = [seg[i][3] and not seg[i][4] for i in ("declare", "scan", "decl", "publish")]; print("Issue's segments striped, no icon:", t); ok &= all(t)
    t = await E("getComputedStyle(document.querySelector('.gclock')).color === getComputedStyle(document.querySelector('.glock:not(.gclock)')).color"); print("the clock in the lock's colour:", t); ok &= t is True
    toast = "document.getElementById('toast').textContent"
    await E("document.getElementById('toast').textContent=''"); await pg.locator("#steps button[data-step=layer-material]").click(force=True); await pg.wait_for_timeout(200)
    t = await E("[S.at, %s]" % toast); print("a click on a layer's segment:", t); ok &= t == ["agree", ""]
    await E("document.getElementById('toast').textContent=''"); await pg.locator("#steps li.grp", has_text="Records").click(position={"x": 5, "y": 5}); await pg.wait_for_timeout(200)
    t = await E("[S.at, %s]" % toast); print("a click on the Records title:", t); ok &= t == ["agree", ""]
    for i in ("layer-material", "prep-G", "notes", "law"):
      await E("document.getElementById('toast').textContent=''; goId('%s')" % i); await pg.wait_for_timeout(120)
      t = await E("[S.at, canGo('%s'), %s]" % (i, toast)); print("goId", i, t); ok &= t == ["agree", False, ""]
    t = await E("[document.querySelector('#view .nav .dk.n') ? 1 : 0, (document.querySelector('#view .nav .dk.n .nm')||{}).textContent || '']"); print("Carrying Documents' foot - a next step:", t); ok &= t[0] == 0
    t = await E("[allMissing().filter(x=>/^(scope|layer-|prep-|notes|law)/.test(x[0])).length, allMissing0().filter(x=>/^(scope|layer-|prep-|notes|law)/.test(x[0])).length]"); print("still needed from those steps - counted, held aside:", t); ok &= t[0] == 0 and t[1] > 0
    t = await E("[...document.querySelectorAll('#todo li, .todo li')].map(x=>x.textContent).filter(x=>/record|Licence Notes|Limits/i.test(x)).length"); print("in the to-do list:", t); ok &= t == 0
    code = await E("idCode(S.id)")
    await pg.goto("http://localhost:9/m.html#/x-%s/governance-record" % code); await pg.wait_for_timeout(1500)
    t = await E("[HOME, S && S.at, %s]" % toast); print("an address into Records:", t); ok &= t[0] is False and not LATER(t[1] or "") and t[2] == ""
    await E("async()=>{await idb.set('kv', placeKey(S.id), 'prep-R')}"); await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence(S.id || '%s')" % (await E("S.id")))
    await pg.wait_for_timeout(500); t = await E("S.at"); print("a remembered place inside them:", t); ok &= not LATER(t)
    await E("NOT_IN_VERSION = () => false; draw()"); await pg.wait_for_timeout(300)
    await E("goId('prep-G')"); await pg.wait_for_timeout(300)
    t = await E("[S.at, S.profiles.G.charter.title, !!document.querySelector('.gclock'), allMissing().some(x=>x[0].startsWith('prep-'))]"); print("the switch flipped - at, an earlier entry, a clock, their items counted:", t); ok &= t == ["prep-G", "The Charter kept before", False, True]
    await E("NOT_IN_VERSION = id => !!S && S.mode !== 'issued' && (id === 'scope' || id.startsWith('layer-') || id.startsWith('prep-') || id === 'notes' || id === 'law'); S.mode='issued'; S.decl.signed=S.decl.signed||{}; S.decl.signed.date='2026-12-01'; S.published='2026-12-01'; S.issued={on:'2026-12-01'}; goId('records'); draw()"); await pg.wait_for_timeout(300)
    t = await E("[S.at, !!document.querySelector('.gclock'), document.querySelectorAll('#steps li.later').length]"); print("an issued licence - at, a clock, later segments:", t); ok &= t == ["records", False, 0]
    print("errors:", errs); print("r320", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
