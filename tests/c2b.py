import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('G',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); ensureP('R').core=true;
      S.decl.signed={date:'2026-03-01',signatories:[]}; S.published='2026-03-03';
      S.history={records:[{date:'2026-03-03', record:{deployment:{scope_documents:[{layer:'material',shows:'x',title:'Energy contract',applied_from:'2026-03-03'}]}}}]};
      const rec=record(); const html=pageHTML(rec,S.look,null,{}); return [JSON.stringify((rec.ceased_entries||{}).deployment), html.includes('Energy contract')];}""")
    print(r, errs); await b.close()
asyncio.run(main())
