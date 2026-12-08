import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1320,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R114'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='F'; S.decl.entries.deployer.legal_name='B'; S.supplied=true; S.moneyRevenue=true; ensureP('R').core=true; S.mode='issued'; S.decl.signed.date='2025-12-02'; S.published='2025-12-02'; S.issued={on:'2025-12-02'}; S.deployment.financial_year_closes={day:31,month:12}; S.profiles.R={proposals_voted:[{proposal:'Weight by hours', notified:'2026-01-10', result:'carried', votes_for:3, votes_against:1}, {proposal:'Later one', notified:'2026-12-10', result:'carried', votes_for:4, votes_against:1}]}; goId('rec-R')}""")
    await pg.wait_for_timeout(500)
    sec=pg.locator("details.sec", has_text="Proposals").first
    if await sec.get_attribute("open") is None: await sec.locator("summary").click()
    await pg.wait_for_timeout(200)
    print("154a:", await E("[...document.querySelectorAll('.item')].filter(i=>i.querySelector('.failline')).map(i=>[i.querySelector('.ist').textContent, i.querySelector('.failline').textContent, i.classList.contains('fails')])"))
    print("154b:", await E("document.getElementById('view').textContent.includes('applies only to allocation periods that begin after that (R.7.2)')"))
    html=await E("pageHTML(record(), S.look||{}, null, {})")
    print("154c:", "In the record since" in html, "Weight by hours" not in html, "Later one" in html)
    print(errs); await b.close()
asyncio.run(main())
