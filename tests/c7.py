import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1300}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('C7',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence();
      const P=S.decl.entries.profiles; P.O={core:true}; P.V={core:true,parameter_values:{'the Selected Area':'Gemeente Utrecht, Netherlands'}}; S.deployment.financial_year_closes={day:31,month:12}; S.decl.signed={date:'2026-03-01',signatories:[]}; S.published='2026-03-03'; S.mode='issued'; goId('events');}""")
    await pg.wait_for_timeout(300)
    await pg.locator("select").first.select_option("incident"); await pg.wait_for_timeout(200)
    btn=pg.get_by_role("button", name="Enter it")
    print("disabled before:", await btn.is_disabled())
    await pg.locator(".f.gate").get_by_role("button", name="no").click(); await pg.wait_for_timeout(200)
    print("no:", await pg.locator(".f.gate .gatestop").inner_text(), "| disabled:", await btn.is_disabled(), "| due lines:", await pg.locator("p.small", has_text="Due ").count())
    await pg.locator(".f.gate").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(200)
    print("yes due:", await pg.locator("p.small", has_text="Due ").first.inner_text(), "| disabled:", await btn.is_disabled())
    await pg.locator(".f.yn", has_text="hand over").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(200)
    print("also due:", await pg.locator("p.small", has_text="Due ").first.inner_text())
    await pg.screenshot(path="/tmp/c7.png", full_page=True)
    await btn.click(); await pg.wait_for_timeout(200)
    print(await pg.evaluate("[S.events.map(e=>[e.kind,!!e.refused]), JSON.stringify(SCHEMAS.O.properties.incidents.items.properties).includes('grade'), JSON.stringify(record().deployment.evoked_parties.map(x=>x.determined_by))]"))
    await pg.locator("select").first.select_option("supplier-change"); await pg.wait_for_timeout(200)
    print(await pg.locator("p.small", has_text="Due ").first.inner_text())
    print(errs); await b.close()
asyncio.run(main())
