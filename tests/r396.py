import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R396'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
IDX = lambda host: {"format": "aic-dc-index", "deployments": [{"page": "https://%s/licence" % host, "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      await E("capAdd()"); await pg.wait_for_timeout(500)
      await pg.locator("#view .cmopen").get_by_role("radio", name="Upstream Supplier's", exact=False).first.check(); await pg.wait_for_timeout(400)
      t = await E("[capSel, capsOf()[capSel].supplied, !!document.querySelector('#view .cmopen select.cmwho')]"); chk("%d - a new card, answered Upstream Supplier's" % w, t, t[1] is True and t[2])
      await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(400)
      t = await E("(()=>{const i=document.querySelector('#view .cmnewbox .cmnewname'); return i ? [i.placeholder, i.getAttribute('aria-label')] : null})()")
      chk("%d - a new card, Upstream Supplier's, a new Supplier: the field reads Supplier's name" % w, t, t == ["Supplier's name", "The Upstream Supplier's name"])
      t = await E("[...document.querySelectorAll('[placeholder]')].map(e=>e.placeholder).filter(x=>x==='Its name')"); chk("%d - no placeholder reads Its name" % w, t, t == [])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r396", "PASS" if ok else "FAIL")
asyncio.run(main())
