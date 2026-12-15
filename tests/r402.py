import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT402")
N = "Carrying the Licence"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R402'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}]; remember(); gateMoved(); goId('agree');}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 600 else str(got)[:600] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await E(SETUP); await pg.wait_for_timeout(700)
      t = await E("[S.at, steps().find(x=>x.id==='agree').t, [...document.querySelectorAll('#steps li')].map(li=>(li.querySelector('.t')||{}).textContent).filter(Boolean).filter(x=>/Agreement|Carrying/.test(x)), document.querySelector('#view .kicker').textContent]")
      chk("%d - the step bar, the rail and the heading" % w, t, t == ["agree", N, [N], N])
      t = await E("(()=>{const l=document.querySelector('#view .lead'); return [l.textContent, [...l.querySelectorAll('.term')].map(x=>x.dataset.term)]})()")
      chk("%d - the lead with its four term links" % w, t, t[0] == "Carrying and Pre-existing Agreements under which the Deliverable is supplied to the Recipients." and t[1] == ["Carrying Agreement", "Pre-existing Agreement", "Deliverable", "Recipients"])
      t = await E("document.querySelector('#view .cdadd').textContent"); chk("%d - the add control" % w, t, t == "+ Add an agreement")
      if SHOT: await pg.screenshot(path=SHOT + "/402 - built, %d.png" % w)
      nb = await E("(()=>{const st=steps(), i=st.findIndex(x=>x.id==='agree'); return [st[i-1].id, st[i+1].id]})()")
      foot = []
      for sid in nb:
        await E("goId('%s')" % sid); await pg.wait_for_timeout(500); foot.append(await E("(document.querySelector('#view .nav.dock')||{}).innerText||''"))
      chk("%d - the neighbouring steps' links: %s and %s" % (w, nb[0], nb[1]), foot, all(N in f for f in foot))
      seen = []
      for st in await E("steps().map(x=>x.id)"):
        await E("goId('%s')" % st); await pg.wait_for_timeout(200); seen.append([st, await E("/Carrying Documents|Add a Carrying/.test(document.body.innerText)")])
      chk("%d - no Carrying Documents, no Add a Carrying anywhere" % w, [x for x in seen if x[1]], not any(x[1] for x in seen))
      t = await E("[atOf('carrying-documents'), atOf('carrying-agreements'), atOf('agreements-with-recipients'), stepSlug('agree')]"); chk("%d - the old addresses still lead to the step" % w, t, t == ["agree", "agree", "agree", "carrying-the-licence"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r402", "PASS" if ok else "FAIL")
asyncio.run(main())
