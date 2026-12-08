import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1300,"height":1300}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('M',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); ensureP('R').core=true; ensureP('O').core=true;
      S.deployment.financial_year_closes={day:31,month:12}; S.decl.signed={date:'2025-03-01',signatories:[]}; S.published='2025-03-03'; S.mode='issued';
      const out=[]; out.push(JSON.stringify(marksState())); let html=pageHTML(record(),S.look,null,{}); out.push(html.includes('No independent assurance of this deployment is current'));
      S.assurance={'2025-12-31':{R:{required:false,voluntary:true,independent:true,file:'a'},O:{required:true,independent:true,file:'b'}}}; out.push(JSON.stringify(marksState())); html=pageHTML(record(),S.look,null,{}); out.push(html.includes('No independent assurance'), 'marks' in record());
      S.events=[{id:'s1',kind:'suspension',date:'2026-06-01'}]; out.push(JSON.stringify(marksState())); html=pageHTML(record(),S.look,null,{}); out.push(html.includes('is suspended from 2026-06-01'));
      S.events.push({id:'s2',kind:'suspension-lifted',date:'2026-09-01'}); out.push(JSON.stringify(marksState()));
      S.assurance['2025-12-31'].R={required:false,file:'c',independent:false}; out.push(JSON.stringify(marksState()));
      S.events=[]; goId('assure'); return out;}""")
    for x in r: print(x)
    await pg.wait_for_timeout(400); await pg.screenshot(path="/tmp/as2.png", full_page=True)
    await pg.evaluate("goId('due')"); await pg.wait_for_timeout(300)
    await pg.evaluate("goId('events')"); await pg.wait_for_timeout(300); print("kinds:", await pg.evaluate("[...document.querySelectorAll('select option')].filter(o=>o.value.startsWith('susp')).map(o=>o.value)"))
    print(errs); await b.close()
asyncio.run(main())
