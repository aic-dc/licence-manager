import asyncio, os, json
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT415")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R415'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:"Moon Box's interface to developers", carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers, for resale', carriage:'to_notify'}, {form:'Enterprise agreement with the City', dealing:'Moon Box to the City', carriage:'notified', notified_on:'2026-11-02'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='dnop'; draw();}"""
WK = {"deployments": [{"page": "https://lunar.example/aic-dc/route", "record": {"deliverable": "Route Planner", "matrix": [{"profile": "O", "core": True}, {"profile": "S", "core": True}], "deployment": {"ai_capabilities": [{"name": "Sorter", "supplier": {"name": "Flowers B.V.", "its_licence_page": "https://flowers.example/aic-dc/8owers"}}]}}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 900 else str(got)[:900] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://lunar.example/.well-known/aic-dc", lambda r: r.fulfill(body=json.dumps(WK), content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      t = await E("[S.at, document.querySelector('#view .kicker').textContent, document.querySelectorAll('#view .dnpick, #view .dnck').length, document.querySelectorAll('#view .dncol>.dnbox').length, stepDone('dnop')]")
      chk("%d - the step: no tick panel, no Operator, nothing open here" % w, t, t == ["dnop", "Downstream Operators", 0, 0, True])
      t = await E("document.querySelector('#view .cdd').innerText"); chk("%d - no Related Party question in the step" % w, "Related Party" not in t, "Related Party" not in t)
      await E("ensureP('R').downstream=true; S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/aic-dc/route', watch_page:true, deals:[{agreement:agId(cdAgs()[1]), signed_on:'2025-03-03'}]}]; remember(); draw()"); await pg.wait_for_timeout(300)
      await E("readParties(dnNamed().map(x=>x[0]))"); await pg.wait_for_timeout(2500)
      t = await E("(()=>{const o=dnList()[0], m=(o.found||[])[0]&&o.found[0].matrix; return [!!m && m.O.core && m.S.core && !m.R.core, stepDone('dnop')]})()"); chk("%d - Lunar Logistics: its Licence Page read, its Deployment built on ours found with its Matrix (492); the step done" % w, t, t == [True, True])
      t = await E("(()=>{const w=mxGround('R','downstream'); return [w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null, allMissing().some(x=>x[0]==='choose' && /Downstream Operators/.test(x[1]))]})()")
      chk("%d - R required downstream: Lunar Logistics lacks R, so the cell is in conflict, naming it" % w, t, t[0] is not None and t[0].startswith("Closed by your answer under Downstream Operators: ") and "Lunar Logistics does not hold this Profile." in t[0] and t[1])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/415 - built, Lunar Logistics named, %d.png" % w)
      await E("const o=dnList()[0]; o.found[0].matrix.R.core=true; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("[mxGround('R','downstream'), allMissing().some(x=>x[0]==='choose' && /Downstream Operators/.test(x[1]))]"); chk("%d - and with R held by Lunar Logistics, the cell is free" % w, t, t == [None, False])
      await E("S.at='recip'; draw()"); await pg.wait_for_timeout(300)
      await E("S.buildOn=false; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("steps().some(x=>x.id==='dnop')"); chk("%d - Building on the Deliverable no: the step leaves the bar" % w, t, t is False)
      await E("S.buildOn=true; S.delivIsAI=false; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("steps().some(x=>x.id==='dnop')"); chk("%d - the Deliverable not an AI Capability: not in the bar" % w, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r415", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
