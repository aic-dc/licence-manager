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
    await E("""async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R102'+Math.random(),{create:true}); await store.useDir(d); store.me=store.me||'Tester'; store.safety={by:'t',confirmed_on:'2026-11-29'}; await newLicence(); S.aiAtWork=true; S.decl.entries.deliverable='Pumps'; S.decl.entries.deployer.legal_name='Morgenfeld'; S.supplied=true; S.moneyRevenue=true; ensureP('O').core=true; S.deployment.ai_capabilities=[{name:'Vibration model', part:'x', supplied:false},{name:'ModelCo LLM', part:'y', supplied:true, supplier:{name:'ModelCo', related_party:false}}]; goId('prep-O')}""")
    await pg.wait_for_timeout(400)
    print("96 rows:", await E("['code_and_weights','specifications','evaluations'].map(k=>(S.profiles.O[k]||[]).map(e=>e.capability).join('/'))"))
    print("96 panel:", await E("todoItems().filter(x=>x[0]==='prep-O').map(x=>[whenOf(x), x[1].slice(0,70)]).slice(0,6)"))
    print("96 provides own:", await E("S.profiles.O.code_and_weights.find(e=>e.capability==='Vibration model').provides"))
    print("97:", await E("document.body.textContent.includes('Does your published code list what it depends on')"), await E("document.body.innerText.includes('no non-commercial or no-derivatives')"))
    print("98/99:", await E("[SCHEMAS.O.properties.methods['x-clause'], SCHEMAS.O.properties.inferences['x-clause'], SCHEMAS.O.required.includes('information_layer'), SCHEMAS.O.properties.how_incidents_are_found.description.includes('grave')]"))
    print("102:", await E("[SCHEMAS.O.properties.interaction_pack.properties.kept_for_months.minimum, SCHEMAS.O.properties.interaction_pack.properties.open_to.enum.length]"))
    await E("S.mode='issued'; S.decl.signed.date='2026-11-02'; S.published='2026-11-02'; goId('events')"); await pg.wait_for_timeout(300)
    await pg.locator(".evcard", has_text="Something went wrong with an AI").click(); await pg.wait_for_timeout(200)
    await pg.locator(".f.gate .seg button", has_text="yes").click(); await pg.wait_for_timeout(200)
    print("100 form:", await E("[document.body.innerText.includes('Would describing it show how to trigger'), document.body.innerText.includes('Due at once: enter it in the incidents record')]"))
    await pg.locator(".f.yn", has_text="Would describing").locator("button", has_text="yes").click(); await pg.wait_for_timeout(100)
    await pg.locator("button", has_text="Enter it").click(); await pg.wait_for_timeout(200)
    print("101 log:", await E("JSON.stringify(S.profiles.O.incidents)"), await E("dueItems().filter(x=>/-cure$/.test(x.id)).length"))
    print("pool ro:", await E("(()=>{S.profiles.R={quarters:[{quarter:'2027-Q1', revenue:100}]}; return 1})()"))
    print(errs); await b.close()
asyncio.run(main())
