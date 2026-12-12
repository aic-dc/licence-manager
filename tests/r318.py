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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R318'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.moneyRevenue=true; ensureP('R').core=true; ensureP('S').core=true; ensureP('V').core=true; remember(); gateMoved(); goId('params');}""")
    await pg.wait_for_timeout(400); await E("document.querySelectorAll('#view details.sec').forEach(d=>d.open=true)")
    for l, name, floor in (("R", "the remuneration rate", "5 per cent"), ("S", "the regeneration rate for climate change", "0 per cent"), ("V", "the remittance rate", "5 per cent")):
      row = pg.locator("#view .prow", has_text=name[0].upper() + name[1:]).first; inp = row.locator("input.pvin")
      val = "((S.decl.entries.profiles.%s||{}).parameter_values||{})['%s']" % (l, name)
      await inp.fill("110"); await pg.wait_for_timeout(150)
      t = await E("[%s, document.querySelectorAll('#view .floormsg')[0] && [...document.querySelectorAll('#view .floormsg')].map(x=>x.textContent).join('|'), entryProblems().filter(x=>/%s/.test(x[0])).map(x=>x[1])]" % (val, name)); print(l, "110 typed - stored, messages, problems with the declaration:", t)
      ok &= t[0] == "110 per cent" and "100" not in (t[1] or "") and t[2] == []
      await inp.fill("250.5"); await pg.wait_for_timeout(150)
      t = await E(val); print(l, "250.5 typed:", t); ok &= t == "250.5 per cent"
      if floor != "0 per cent":
        await inp.fill("3"); await pg.wait_for_timeout(150)
        t = await E("[%s, [...document.querySelectorAll('#view .floormsg')].map(x=>x.textContent).filter(Boolean)]" % val); print(l, "under the floor - stored, message:", t); ok &= t[0] is None and any("The minimum is " + floor in x for x in t[1])
      else:
        await inp.fill("-1"); await pg.wait_for_timeout(150)
        t = await E("[%s, [...document.querySelectorAll('#view .floormsg')].map(x=>x.textContent).filter(Boolean)]" % val); print(l, "under the floor (-1) - stored, message:", t); ok &= t[0] is None and len(t[1]) > 0
      await inp.fill("110"); await pg.wait_for_timeout(150)
    print("errors:", errs); print("r318", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
