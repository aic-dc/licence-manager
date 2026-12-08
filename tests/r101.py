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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R101'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Pumps'; S.decl.entries.deployer.legal_name='Morgenfeld'; S.supplied=true; S.moneyRevenue=true; ensureP('R').core=true; S.decl.entries.profiles.R.parameter_values={'the remuneration rate':'6 per cent'}; S.mode='issued'; S.decl.signed.date='2026-12-02'; S.published='2026-12-02'; S.issued={on:'2026-12-02'}; S.deployment.financial_year_closes={day:31,month:12}; S.events=[{id:'o1',kind:'question',date:'2026-11-01',p:'O'}]; goId('events')}""")
    await pg.wait_for_timeout(300)
    await pg.locator(".evcard", has_text="A question or a complaint").click(); await pg.wait_for_timeout(200)
    print("94 clean:", await E("JSON.stringify(S._newEv)"))
    await pg.locator(".f select").filter(has=pg.locator("option", has_text="The licence generally")).first.select_option("R"); await pg.wait_for_timeout(200)
    print("92:", await E("document.body.innerText.includes('It is also notice of the failure (UT.10.3)')"), await E("document.body.innerText.includes('Decide it, with reasons')"))
    print("91 hidden in first:", await E("(()=>{const Q=SCHEMAS.R.properties.quarters.items.properties; const e={quarter:'2027-Q2', revenue:1000}; return [Q.paid['x-when'](e), Q.paid['x-when']({quarter:'2027-Q4'}), Q.pool_accrued['x-compute'](e)]})()"))
    print("89:", await E("(()=>{const ap=SCHEMAS.R.properties.rule_changes.items.properties.applies_from['x-compute']; return [ap({dated:'2027-02-01', notified:'2027-02-01'}), ap({dated:'2026-11-01'})]})()"))
    await E("S.profiles.R={rule_changes:[{dated:'2027-01-01', notified:'2027-01-02', period_months:6, time_to_pay_days:30, applies_from:'2028-Q1'}]}")
    print("89 due:", await E("dueItems().filter(x=>/^r-(alloc|pay)/.test(x.id)).map(x=>x.id+' '+x.date).join(' | ')"))
    await E("S.profiles.R.proposals_voted=[{notified:'2027-03-01', proposal:'Early', result:'carried'},{notified:'2028-01-10', proposal:'Late', result:'carried'}]; goId('rec-R')"); await pg.wait_for_timeout(300)
    print("90:", await E("document.body.innerText.includes('too early')"), await E("document.body.innerText.includes('no vote was cast')"), await E("(record().profiles||{}).R ? (record().profiles.R.proposals_voted||[]).length : 'x'"))
    print("84:", await E("[Object.keys(SCHEMAS.R.properties.reviewer.properties), SCHEMAS.R.properties.reviewer.properties.not_related.title]"))
    print(errs); await b.close()
asyncio.run(main())
async def t2():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R101b'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.supplied=true; ['A','O'].forEach(l=>ensureP(l).core=true); S.mode='issued'; S.decl.signed.date='2026-09-02'; S.published='2026-09-02'; S.events=[{id:'b0',kind:'breach',date:'2026-10-01',p:'O'}]; goId('events')}""")
    await pg.wait_for_timeout(300)
    await pg.locator(".evcard", has_text="notice of a breach").click(); await pg.wait_for_timeout(200)
    await pg.locator(".f select").filter(has=pg.locator("option", has_text="The licence generally")).first.select_option("O"); await pg.wait_for_timeout(200)
    print("77 same:", await E("document.body.innerText.includes('Is it the same obligation?')"))
    await pg.locator(".evcard", has_text="A question or a complaint").click(); await pg.wait_for_timeout(200)
    await pg.locator(".f select").filter(has=pg.locator("option", has_text="The licence generally")).first.select_option("A"); await pg.wait_for_timeout(200)
    print("70:", await E("document.body.innerText.includes('Is it a complaint about an envelope suspended or ended?')"))
    print(errs); await b.close()
asyncio.run(t2())
