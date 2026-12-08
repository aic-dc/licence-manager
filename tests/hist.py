import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    r=await pg.evaluate("""async()=>{const root=await navigator.storage.getDirectory(); for await (const [n] of root.entries()) await root.removeEntry(n,{recursive:true}); const d=await root.getDirectoryHandle('F',{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence();
      const e=S.decl.entries; e.deliverable='Flowers'; e.deployer.legal_name='Example'; S.aiAtWork=true; ensureP('R').core=true; e.profiles.R.module_version='0.97';
      S.deployment.ai_capabilities=[{name:'Bloom forecaster',version:'2',part:'Forecasts demand'}];
      S.deployment.shared_layers=[{layer:'economic',basis:'by revenue share',with_whom:'Example Holding'},{layer:'contribution',basis:'by hours',with_whom:'Example Logistics'}];
      S.deployment.scope_documents=[{title:'Payroll policy',date:'2026-05-01',layer:'contribution',shows:'Payroll and personnel files'}];
      S.decl.signed={date:'2027-01-08',signatories:[]};
      const r1=record(); S.history={records:[{date:'2027-01-10',key:'x',record:r1}],issues:[],scans:{}}; S.mode='issued';
      S.deployment.ai_capabilities[0].version='3'; S.deployment.shared_layers.pop(); S.deployment.scope_documents.push({title:'Rota',layer:'contribution',shows:'Payroll and personnel files'});
      const r2=record(); const html=pageHTML(r2,{},null,{});
      return {first: r1.deployment.ai_capabilities, now: r2.deployment, ceased: r2.ceased_entries, html};}""")
    print('first', r['first']); 
    for k in ['ai_capabilities','shared_layers']: print(k, r['now'][k])
    print('ceased', r['ceased'])
    t=re.sub(r'<style.*?</style>','',r['html'],flags=re.S); t=re.sub(r'<[^>]+>',' ',t); t=re.sub(r'\s+',' ',t)
    for k in ['AI capabilities','no longer apply','Dealings with related']:
        for m in re.finditer(k,t): print('PAGE|',t[m.start():m.end()+260])
    await pg.set_content(r['html']); await pg.screenshot(path="/tmp/hist.png", full_page=True)
    print(errs); await b.close()
asyncio.run(main())
