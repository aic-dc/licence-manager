import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R113'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; for (const l of 'SOG') ensureP(l).core=true; S.mode='issued'; S.decl.signed.date='2026-12-01'; S.published='2026-12-01'; S.issued={on:'2026-12-01'}; S.deployment.financial_year_closes={day:31,month:12}; goId('assure')}""")
    await pg.wait_for_timeout(400)
    await pg.locator(".exam input[type=file]").set_input_files(_os.path.join(_T, "fixtures", "not-a-pdf.txt")); await pg.wait_for_timeout(300)
    print("147 txt refused:", await E("!(S.issueExam||{}).file"))
    await pg.locator(".exam input[type=file]").set_input_files(_os.path.join(_T, "fixtures", "invoice.pdf")); await pg.wait_for_timeout(400)
    print("147 pdf alone:", await E("[marksState().independent_assurance_current, document.querySelector('.exam > p:last-child')?.textContent]"))
    await pg.fill("#ex-by","Audit BV"); await pg.fill("#ex-regime","ISAE 3000, RvA"); await pg.fill("#ex-date","2026-12-02"); await pg.locator("#ex-date").dispatch_event("change"); await pg.wait_for_timeout(300)
    for q in ["independent of you", "terms of engagement"]:
      await pg.locator(".exam .f.yn", has_text=q).get_by_role("button", name="yes").click(); await pg.wait_for_timeout(200)
    print("147 open:", await E("[marksState().independent_assurance_current, pageFront(record()).assurance, JSON.stringify(S.issueExam), examOK(), issueDate(), firstClose()]"))
    await pg.locator(".exam").get_by_role("button", name="Remove").click(); await pg.wait_for_timeout(300)
    print("147 removed:", await E("marksState().independent_assurance_current"))
    print("147 (d) past first close:", await E("(()=>{const o=S.issued.on; S.issued.on='2025-03-01'; S.published='2025-03-01'; S.issueExam.file='x'; S.files.x={name:'e.pdf'}; const r=[examOK(), marksState().independent_assurance_current]; S.issued.on=o; S.published=o; return r})()"))
    fr=await E("fragmentHTML()")
    ids=re.findall(r'\sid="([^"]+)"',fr); print("148 ids:", len(ids), all(i.startswith("aicdc-") for i in ids), "hrefs ok:", all(h.startswith("#aicdc-") for h in re.findall(r'href="(#[^"]*)"',fr)), "scoped:", "closest(\".aicdc-lp\")" in fr and 'document.querySelectorAll("details")' not in fr)
    await E("goId('events')"); await pg.wait_for_timeout(300)
    await E("S._newEv={kind:'incident', unrelated:true, date:'2026-12-03'}; draw()"); await pg.wait_for_timeout(300)
    print("150:", await E("document.querySelector('.incowes') && [...document.querySelectorAll('.incowes p')].map(p=>p.textContent.slice(0,40))"))
    r=await E("""(()=>{const y=v=>sBalances(v).map(b=>b.balance+' | '+b.words); S.profiles.S=S.profiles.S||{};
      const a=y({burdens:[{boundary:'climate change',quantity:120,unit:'t'}],recoveries:[{identifier:'R1',boundary:'climate change',quantity:150,unit:'t'}]});
      const b2=y({burdens:[{boundary:'climate change',quantity:120,unit:'t',discharged_by:'R1'}],recoveries:[{identifier:'R1',boundary:'climate change',quantity:150,unit:'t'}]});
      ensureP('S').parameter_values={'the regeneration rate for climate change':'30 per cent'};
      const c=y({burdens:[{boundary:'climate change',quantity:120,unit:'t',discharged_by:'R1'}],recoveries:[{identifier:'R1',boundary:'climate change',quantity:150,unit:'t'}]});
      const d=y({burdens:[{boundary:'climate change',quantity:120,unit:'t',uncertainty:'unestablished'}]});
      return [a,b2,c,d]})()""")
    for x in r: print("151:", x)
    print("152a:", await E("(()=>{S.deployment.ai_capabilities=[{name:'Vibration model',supplied:true,supplier:{name:'X',related_party:true}}]; S.oCond={'Vibration model':{open:false}}; return [barred('O'), asideWords('O')]})()"))
    r153=await E("""(()=>{S.profiles.S={...(S.profiles.S||{}), years:[{year_ending:'2026-12-31', burdens:[{boundary:'climate change',quantity:120,unit:'t'}], recoveries:[{identifier:'R1',boundary:'climate change',quantity:150,unit:'t'}]}]}; const rec=record(); const bal=JSON.stringify(((rec.profiles.S||{}).years||[])[0].balances); const html=pageHTML(rec, S.look||{}, null, {}); return [bal, html.includes('in overshoot by 120 t (burdens 120 t, recoveries 150 t)'), SCHEMAS.S.properties.years.items.properties.burdens.items.properties.uncertainty.description]})()""")
    print("153:", r153)
    print(errs); await b.close()
asyncio.run(main())
