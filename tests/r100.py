import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R100'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Pumps'; S.decl.entries.deployer.legal_name='Morgenfeld Pumps GmbH'; S.decl.entries.published_at={domain:'morgenfeld.example', page:'https://morgenfeld.example/aic-dc/'}; S.supplied=true; S.moneyRevenue=true; ['R','O'].forEach(l=>{ensureP(l).core=true}); goId('agree');}""")
    await pg.wait_for_timeout(300)
    print("71:", await E("document.body.innerText.includes('This agreement incorporates by reference the AIC-DC licence issued by')"))
    print("78 roll:", await E("[rollWeekend('2027-06-05'), rollWeekend('2027-06-06'), rollWeekend('2027-06-07')]"))
    await E("S.mode='issued'; S.decl.signed.date='2027-03-01'; S.published='2027-03-02'; S._chg={l:'R', text:'Reciprocity no longer held', posted:today()}; goId('change')"); await pg.wait_for_timeout(300)
    print("78 change:", await E("[[...document.querySelectorAll('button')].filter(b=>/Prepare the re-issue/.test(b.textContent)).map(b=>b.disabled), document.body.innerText.includes('The notice has not run'), document.body.innerText.includes('runs to the close of')]"))
    await E("S.deployment.requirements_received=[{profile:'R', set_by:'X', runs_from:'2027-01-01'}]; draw()"); await pg.wait_for_timeout(200)
    print("78 UT.8.4:", await E("[[...document.querySelectorAll('button')].filter(b=>/Record the notice/.test(b.textContent)).map(b=>b.disabled), document.body.innerText.includes('may not be given up')]"))
    await E("S.deployment.requirements_received=[]; S.noticeRuns={'weakening-2027-04-01':'2027-07-01'}"); print("78 due:", await E("dueItems().filter(x=>/notice-run/.test(x.id)).map(x=>x.date+' '+x.what)"))
    await E("S.events=[{id:'b1',kind:'breach',date:'2027-04-01',tier:'3'}, {id:'q1',kind:'question',date:'2027-04-02'}]"); print("77/76:", await E("dueItems().filter(x=>/^ev-/.test(x.id)).map(x=>[x.atOnce, x.p, x.what.slice(0,40)])"))
    await E("S._newEv={kind:'breach', date:'2027-05-01'}; goId('events')"); await pg.wait_for_timeout(200); print("77 same:", await E("document.body.innerText.includes('Is it the same obligation?')"), await E("[...document.querySelectorAll('select option')].some(o=>/Sustained, wilful/.test(o.textContent))"))
    await E("S.events=[{id:'m1',kind:'suspension',date:'2026-10-01'},{id:'m2',kind:'suspension-lifted',date:'2026-11-01'}]"); print("79:", await E("JSON.stringify(marksState().history)"), await E("pageHTML(record(), S.look||{}, '').includes('the suspension was lifted on')"))
    await E("goId('assure')"); await pg.wait_for_timeout(200); print("79 card:", await E("document.body.innerText.includes('Use the marks of your organization only with the deployment named')"))
    await E("goId('transfer')"); await pg.wait_for_timeout(200); print("83:", await E("[document.body.innerText.includes('Name the successor and the date'), document.body.innerText.includes('twelve months after the transfer'), [...document.querySelectorAll('option')].some(o=>/conversion or re-incorporation/.test(o.textContent))]"))
    await E("goId('end')"); await pg.wait_for_timeout(200); print("82:", await E("document.body.innerText.includes('at least six years after the ending')"))
    print("73:", await E("Object.keys(SCHEMAS.deployment.properties.requirements_received.items.properties)"))
    print(errs); await b.close()
asyncio.run(main())
async def t81():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R81'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Pumps'; S.decl.entries.deployer.legal_name='M'; S.mode='issued'; S.decl.signed.date='2026-09-01'; S.published='2026-09-02'; S.deployment.shared_layers=[{layer:'one', how_divided:'x'}]; S.history={records:[{date:'2026-10-01', record:{deployment:{shared_layers:[{layer:'one', how_divided:'x'},{layer:'two', how_divided:'y'}]}}}], issues:[], scans:{}};}""")
    html=await E("pageHTML(record(), S.look||{}, '')")
    print("81 page:", 'class="closed"' in html, 'entries that no longer apply' in html)
    print("81 button:", await E("[wasPublished({layer:'one', how_divided:'x'}), wasPublished({layer:'new'})]"))
    print(errs); await b.close()
asyncio.run(t81())
