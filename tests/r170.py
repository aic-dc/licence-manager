import asyncio, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate; ok=True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R170'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.supplied=true; S.moneyRevenue=true; for (const l of LETTERS) { const q=ensureP(l); q.core=true; } S.deployment.financial_year_closes={day:31,month:12}; S.decl.signed.date='2026-10-01'; S.published='2026-10-01'; S.mode='issued'; S.issued={on:'2026-10-01'}; draw();}""")
    c1=await E("chipHTML(true)"); c0=await E("chipHTML(false)")
    circles=any(ch in c1+c0 for ch in "●○❍")
    t1=re.sub(r"<script[\s\S]*","",c1); t0=re.sub(r"<script[\s\S]*","",c0)
    print("170 (a) no circles:", not circles, "| (b) consumer, no assurance:", re.sub(r"<[^>]+>","",t1), "| other page:", re.sub(r"<[^>]+>","",t0))
    ok = ok and not circles and "AIC-DC" not in re.sub(r"<[^>]+>","",t1) and "licence page" in t1 and re.sub(r"<[^>]+>","",t0).startswith("AIC-DC")
    await E("goId('page')"); await pg.wait_for_timeout(250)
    q=await E("document.getElementById('view').innerText"); print("170 (b) asks:", "Is the page it goes on addressed to consumers?" in q)
    ok = ok and "Is the page it goes on addressed to consumers?" in q and "Copy the chip" not in q
    await pg.locator(".f.yn", has_text="addressed to consumers").locator("button", has_text="yes").click(); await pg.wait_for_timeout(150)
    await E("navigator.clipboard.writeText=async()=>{}"); await pg.click("text=Copy the chip"); await pg.wait_for_timeout(150)
    q=await E("document.getElementById('view').innerText"); ok = ok and "Copied: the chip for a page addressed to consumers." in q
    for w in ["Showing the Deployment Code or claiming","The Deployment Matrix keeps its fixed form.","within the Deployment's Scope, and its use and disposal"]:
      if w not in q: print("MISSING page |", w); ok=False
    due=json.loads(await E("JSON.stringify(dueItems().map(x=>x.what))"))
    for w in ["The year's records are published and assured: the records of the Deployment and each held Profile's","by basis","The quarter's entries in the reciprocity record: the Deployment Revenue, the Pool accrued, the persons informed, and the claims","The year's Deployment Revenue, the amounts contributed, and the complaints enter the remittance record"]:
      if not any(w in x for x in due): print("MISSING due |", w); ok=False
    await E("goId('records')"); await pg.wait_for_timeout(250); await E("document.querySelectorAll('details').forEach(d=>d.open=true)")
    q=await E("document.getElementById('view').innerText")
    for w in ["Close the entry when that Requirement ends.","Where a Scope Layer is drawn from a larger whole","Every amount in the reciprocity record and the remittance record is in this currency"]:
      if w not in q: print("MISSING records |", w); ok=False
    ev=await E("EVENTS.filter(x=>['distributor-R','v-distributor-recorded'].includes(x.k)).map(x=>x.what).join(' | ')")
    if "the reciprocity record's distributors" not in ev or "the remittance record's scheme" not in ev: print("MISSING events |", ev); ok=False
    print("errors:",errs); print("R170","PASS" if ok and not errs else "FAIL")
asyncio.run(main())
