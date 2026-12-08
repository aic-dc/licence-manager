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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R103'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Flowers'; S.decl.entries.deployer.legal_name='Bloom'; S.supplied=true; S.moneyRevenue=true; ensureP('V').core=true; S.decl.entries.profiles.V.parameter_values={'the remittance rate':'2 per cent'}; S.areas=[{country:'Kenya', unit:'Siaya County'},{country:'Kenya', unit:'Kisumu County'}]; goId('prep-V')}""")
    await pg.wait_for_timeout(400)
    print("103 list:", await E("S.profiles.V.areas_selected.map(e=>e.administrative_unit)"))
    await E("S.profiles.V.areas_selected[0].share_for_the_area=30; S.profiles.V.areas_selected[0].share_for_the_world=9; S.profiles.V.areas_selected[1].share_for_the_area=10; S.profiles.V.areas_selected[1].share_for_the_world=9; draw()"); await pg.wait_for_timeout(300)
    print("103 test:", await E("S.profiles.V.areas_selected.map(vTest)"), await E("prepMissing('V').filter(x=>/qualify/.test(x))"))
    print("105 chips:", await E("[...document.querySelectorAll('details.sec')].filter(d=>/scheme|Schedule|How often/i.test(d.querySelector('summary').textContent)).map(d=>d.querySelector('.st').textContent)"))
    print("106:", await E("SCHEMAS.V.properties.report_cadence.enum"))
    print("104:", await E("[Object.keys(SCHEMAS.V.properties.scheme.properties), SCHEMAS.V.properties.scheme.properties.distributor_unrelated.title]"))
    await E("S.mode='issued'; S.decl.signed.date='2026-01-10'; S.published='2026-01-10'; S.issued={on:'2026-01-10'}; S.deployment.financial_year_closes={day:31,month:12}; S.profiles.V.years=[{year_ending:'2026-12-31', revenue:100000, contributed:1500}]; goId('rec-V')"); await pg.wait_for_timeout(300)
    print("109:", await E("yearEnds()"), await E("S.profiles.V.years[0].remittance_due"))
    print("record strips:", await E("JSON.stringify(record().profiles.V.years[0])"), await E("JSON.stringify(record().profiles.V.areas_selected[0])"))
    print("108:", await E("EVENTS.find(x=>x.k==='area-test').t"))
    await E("goId('events')"); await pg.wait_for_timeout(200); await pg.locator(".evcard", has_text="We contracted the income distributor").click(); await pg.wait_for_timeout(200)
    print("107:", await E("document.body.innerText.includes('It runs the scheme as an unconditional basic income')"))
    print(errs); await b.close()
asyncio.run(main())
