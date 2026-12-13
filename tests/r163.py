import asyncio
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); pg=await b.new_page(viewport={"width":1440,"height":1100}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
    E=pg.evaluate; ok=True
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R163'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); const _e=S.decl.entries; _e.deliverable=_e.deliverable||'Transit'; _e.deployer.legal_name=_e.deployer.legal_name||'City'; _e.deployer.legal_form_and_registration=_e.deployer.legal_form_and_registration||'Municipality'; if(S.aiAtWork===undefined)S.aiAtWork=true; if(S.delivIsAI===undefined)S.delivIsAI=false; if(S.delivIsAI!==true && !((S.deployment||{}).ai_capabilities||[]).length){S.deployment=S.deployment||{}; S.deployment.ai_capabilities=[{name:'Walk model',part:'Works',supplied:false}]}; if(S.hasUp===undefined)S.hasUp=false; if(S.supplied===undefined)S.supplied=true; if(S.supplied&&!S.supplyTo)S.supplyTo='external'; if(S.moneyRevenue===undefined)S.moneyRevenue=true; S.aiAtWork=true; S.decl.entries.deliverable='Transit'; S.decl.entries.deployer.legal_name='City'; S.supplied=true; S.moneyRevenue=false; ensureP('G').core=true; S.mode='issued'; S.decl.signed.date='2026-12-02'; S.published='2026-12-02'; S.issued={on:'2026-12-02'}; goId('rec-G')}""")
    await pg.wait_for_timeout(500)
    q=await E("(()=>{const x=document.querySelector('details.layerq'); return x ? [x.querySelector('summary').textContent, x.closest('details.sec').dataset.mk, x.querySelector('p').textContent] : null})()")
    print("163 (a):", q); ok = ok and bool(q) and q[0]=="Finding them, Scope Layer by Scope Layer" and q[1].endswith("/affected_groups") and "layer " not in q[2].replace("Scope Layer","")
    await E("(()=>{const t=[...document.querySelectorAll('details.sec')].find(d=>/affected_groups$/.test(d.dataset.mk)).querySelector('.ti'); t.textContent='Something else entirely'; document.querySelector('details.layerq').remove(); groupHelp(document.getElementById('view'))})()")
    print("163 (b) title changed:", await E("!!document.querySelector('details.layerq')")); ok = ok and await E("!!document.querySelector('details.layerq')")
    await E("S.mode='preparing'; goId('ident')"); await pg.wait_for_timeout(300)
    k=await E("!!document.querySelector('#view .f[data-k=\"deliverable\"]')"); print("163 (b) deliverable keyed:", k)
    src=open(PAGE,encoding="utf-8").read()
    for s in ["A new Body is selected under the Charter","or a new Body was selected"]:
      if s not in src: print("MISSING",s); ok=False
    for s in ["a new body ", "A new body "]:
      if s in src: print("LEFT",s); ok=False
    print("errors:",errs); print("R163","PASS" if ok and k and not errs else "FAIL")
asyncio.run(main())
