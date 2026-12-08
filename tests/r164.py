import asyncio, re, sys
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
TERMS = ["(?:[Mm]aterial|[Cc]ontribution|[Ii]nformation|[Ee]conomic|[Dd]elivery) layer", "deliverable", "carrying document", "upstream supplier", "downstream operator", "scope layer", "affected group", "ai capabilit", "evoked part", "related part"]
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R164'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.supplied=true; S.moneyRevenue=true; for (const l of LETTERS) { const q=ensureP(l); q.core=true; q.upstream=true; q.downstream=true; } draw();}""")
    await pg.wait_for_timeout(400)
    ids = await E("[...document.querySelectorAll('[data-step], .rail [data-id], nav [data-id]')].map(x=>x.dataset.step||x.dataset.id).filter(Boolean)")
    ids = list(dict.fromkeys(ids + ["ident","agree","scope","choose","require","notes","law","declare"] + ["prep-"+l for l in "RSOGAV"] + ["scan","decl","publish"]))
    found = {}
    for i in ids:
      try: await E(f"goId({i!r})")
      except Exception: continue
      await pg.wait_for_timeout(150)
      await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(80)
      t = await E("document.getElementById('view') ? document.getElementById('view').innerText : ''")
      for term in TERMS:
        for m in re.finditer(r"(?<![\w-])" + term + r"[a-z]*", t):
          found.setdefault(i, set()).add(t[max(0, m.start()-50):m.end()+30].replace("\n", " "))
    await E("S.mode='issued'; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.issued={on:'2026-10-01'}; draw()"); await pg.wait_for_timeout(300)
    for i in ["due","events","records","assure","change","transfer","end","page"]:
      try: await E(f"goId({i!r})")
      except Exception: continue
      await pg.wait_for_timeout(150)
      await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(80)
      t = await E("document.getElementById('view') ? document.getElementById('view').innerText : ''"); ids.append(i)
      for term in TERMS:
        for m in re.finditer(r"(?<![\w-])" + term + r"[a-z]*", t):
          found.setdefault(i, set()).add(t[max(0, m.start()-50):m.end()+30].replace("\n", " "))
    kinds = await E("EVENTS.map(x=>x.k)")
    for k in kinds:
      await E(f"S._newEv={{kind:{k!r}, date:'2026-11-01'}}; goId('events')"); await pg.wait_for_timeout(120)
      await E("document.querySelectorAll('details').forEach(d=>d.open=true)"); await pg.wait_for_timeout(60)
      t = await E("document.getElementById('view') ? document.getElementById('view').innerText : ''"); ids.append("event " + k)
      for term in TERMS:
        for m in re.finditer(r"(?<![\w-])" + term + r"[a-z]*", t):
          found.setdefault("event " + k, set()).add(t[max(0, m.start()-50):m.end()+30].replace("\n", " "))
    print("event forms drawn:", len(kinds))
    for i, s in found.items():
      for x in sorted(s)[:6]: print("LOWER", i, "|", x)
    print("steps read:", len(ids), "errors:", errs); print("R164", "PASS" if not found and not errs else "FAIL")
asyncio.run(main())
