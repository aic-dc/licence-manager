import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1300}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('ON',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence();
      const P=S.decl.entries.profiles; P.R={core:true}; P.O={core:true};
      S.profiles={R:{ways_in:{claiming_recognition:'claims@example.org'}, limits_of_law:[{limit:'no data on minors',law:'GDPR art 8'}], requirements_received:[{set_by:'ACME',position:'downstream operator'}]}, O:{withholdings:[{command_of_law:'Act 5 s.2',covers:'model weights of X',why_required:'export rule'}], how_to_ask_a_question:'ask@example.org', withheld:[{what:'w1',command:'c1'}]}};
      S=upgrade(S); remember();
      const rec=record(); return [JSON.stringify(S.deployment.law_limits), JSON.stringify(S.deployment.withheld), JSON.stringify(S.deployment.requirements_received), Object.keys(rec.profiles.R||{}).join(','), Object.keys(rec.profiles.O||{}).join(','), 'ways_in' in SCHEMAS.R.properties, 'other_means' in SCHEMAS.deployment.properties];}""")
    for x in r: print(x)
    await pg.evaluate("goId('law')"); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelectorAll('details.sec').forEach(d=>d.open=true)"); await pg.screenshot(path="/tmp/law.png", full_page=True)
    print(await pg.evaluate("[...document.querySelectorAll('details.sec .ti')].map(x=>x.textContent)"))
    await pg.evaluate("goId('notes')"); await pg.wait_for_timeout(300)
    print(await pg.evaluate("[[...document.querySelectorAll('details.sec .ti')].map(x=>x.textContent), [...document.querySelectorAll('.warncard h3')].map(x=>x.textContent)]"))
    await pg.evaluate("goId('prep-O')"); await pg.wait_for_timeout(300)
    print(await pg.evaluate("[...document.querySelectorAll('details.sec .ti')].map(x=>x.textContent)"))
    print(errs); await b.close()
asyncio.run(main())
