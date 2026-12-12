import asyncio, os, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
STEPS = ["ident","deployer","status","choose","params","map","agree","layer-material","layer-contribution","layer-information","layer-economic","layer-delivery","prep-R","prep-S","prep-O","prep-G","prep-A","prep-V","notes","law"]
RE = re.compile(r"\b(UT|[RSOGAV])\.(\d+(?:\.\d+)?)(\([a-z]\))?")
async def main():
  ids = set(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "clause-ids.json"))))
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1360,"height":900})
    errs=[]; pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.evaluate("NOT_IN_VERSION=()=>false"); await pg.wait_for_timeout(400)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const a=await root.getDirectoryHandle('AIC-DC licences',{create:true}); await store.useDir(a); store.me='Amara'; store.safety={confirmed_on:'2026-12-10',by:'Amara',on_shared_drive:true,backed_up:true,more_than_one_person_can_open_it:true}; HOME=true; draw();}""")
    await pg.wait_for_timeout(500); await pg.click(".cover .clist .newlic"); await pg.wait_for_timeout(1500)
    await pg.evaluate("""()=>{ const e=S.decl.entries; e.deployer.legal_name='X B.V.'; e.deliverable='Thing'; S.aiAtWork=true; S.supplied=true; S.moneyRevenue=true; S.deployment.supply_agreements=[{form:'Terms',dealing:'sale',refers_to_licence:false}];
      LETTERS.forEach(l=>{ ensureP(l).core=true; ensureP(l).upstream=true; ensureP(l).downstream=true; }); S.deployment.ai_capabilities=[{name:'Model',supplied:true,supplier:{name:'Sup'}}]; remember(); draw(); }""")
    seen=set(); bare=[]
    for s in STEPS:
      await pg.evaluate("s=>{S.at=s; draw();}", s); await pg.wait_for_timeout(350)
      r = await pg.evaluate("""()=>{ const t=e=>e?e.textContent.trim():''; const boxes=[...document.querySelectorAll('#view details.sec')].map(d=>[t(d.querySelector(':scope>summary .ti')), t(d.querySelector(':scope>summary .cl'))]); const cards=[...document.querySelectorAll('#view .card>h3')].map(h=>[t(h).replace(t(h.querySelector('.cl')),''), t(h.querySelector('.cl'))]); const picks=[...document.querySelectorAll('#view .pick .pn b')].map(h=>[t(h), t(h.querySelector('.cl'))]); return {boxes, cards, picks, all:[...document.querySelectorAll('#view .cl')].map(t)}; }""")
      for kind in ("boxes","picks"):
        for title, cl in r[kind]:
          if not RE.search(cl) and not title.startswith("No longer asked for"): bare.append((s, kind, title))
      for c in r["all"]:
        for m in RE.finditer(c): seen.add(m.group(1)+"."+m.group(2)+(m.group(3) or ""))
      if s == "deployer": assert r["boxes"][0] == ["Deployer", "UT.3.1(a), UT.2.12"], r["boxes"]
      if s == "choose": assert len(r["picks"]) == 0 and "UT.2.21, UT.6.1" in r["all"], r
      if s.startswith("layer-"): assert len(r["cards"]) == 1 and all(c[1].startswith("UT.2.11, ") for c in r["cards"]), r["cards"]
    print("boxes and Profile boxes without a reference:", bare); assert not bare, bare
    unknown = sorted(c for c in seen if c not in ids); print(len(seen), "distinct references shown; not in the Standard:", unknown); assert not unknown and 60 < len(seen) < 110, (len(seen), unknown)
    src = await pg.evaluate("JSON.stringify(SCHEMAS)"); assert "UT.4.3" not in src and "UT.4.4" not in src
    print("errors:", errs); assert not errs, errs
    print("r232 PASS")
    await b.close()
asyncio.run(main())
