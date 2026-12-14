import asyncio, os, json
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT415")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R415'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:"Moon Box's interface to developers", carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers, for resale', carriage:'to_notify'}, {form:'Enterprise agreement with the City', dealing:'Moon Box to the City', carriage:'notified', notified_on:'2026-11-02'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='dnop'; draw();}"""
WK = {"deployments": [{"page": "https://lunar.example/aic-dc/route", "record": {"matrix": [{"profile": "O", "core": True}, {"profile": "S", "core": True}]}}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 900 else str(got)[:900] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://lunar.example/.well-known/aic-dc", lambda r: r.fulfill(body=json.dumps(WK), content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      VC = await E("groupOf('agree')")
      t = await E("(()=>{const ids=steps().map(x=>x.id), i=ids.indexOf('agree'); return [ids[i+1], groupOf('dnop'), S.at, document.querySelector('#view .kicker').textContent, document.querySelector('#view .lead').textContent, !!document.querySelector('#view .lead .term[data-term=Deliverable]')]})()")
      chk("%d - Downstream Operators after Agreements with Recipients, in the Value Chain band, its lead" % w, t, t[0] == "dnop" and t[1] == VC and t[2] == "dnop" and t[3] == "Downstream Operators" and t[4] == "The agreements under which Recipients build the Deliverable into their own products or services." and t[5])
      t = await E("[...document.querySelectorAll('#view .dnpick .dnck')].map(l=>[l.querySelector('.nm').textContent, (l.querySelector('.pe')||{}).textContent||'', l.querySelector('input').checked])")
      chk("%d - a tick box for each agreement, PRE-EXISTING on the pre-existing ones" % w, t, t == [["General terms of sale", "", False], ["API terms", "", False], ["Reseller agreement 2024", "Pre-existing", False], ["Enterprise agreement with the City", "Pre-existing", False]])
      t = await E("[stepDone('dnop'), document.querySelector('#view .nav.dock .dst').textContent.trim()]")
      chk("%d - nothing ticked: To do, the foot counts one entry" % w, t, t == [False, "1 entry is still needed here. You can go on and come back."])
      t = await E("document.querySelector('#view .cdd').innerText"); chk("%d - no Related Party question in the step" % w, "Related Party" not in t, "Related Party" not in t)
      await E("ensureP('R').downstream=true; remember(); draw()"); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnck", has_text="API terms").locator("input").check(); await pg.wait_for_timeout(500)
      await pg.locator("#view .dnck", has_text="Reseller agreement 2024").locator("input").check(); await pg.wait_for_timeout(700)
      t = await E("""(()=>{const bx=[...document.querySelectorAll('#view .cdcol>.dnbox')]; return {boxes: bx.map(b=>[b.querySelector('.k').textContent, b.querySelector('.nm').textContent, (b.querySelector('.dl')||{}).textContent, (b.querySelector('.dnpre')||{}).textContent||null, (b.querySelector('.dnnone')||{}).textContent||null, !!b.querySelector('.dnadd')]), heads: document.querySelectorAll('#view svg.cdlinks path.hd').length}})()""")
      chk("%d - two branches, the second pre-existing with the UT.7.4 note" % w, t, t["heads"] == 2 and t["boxes"] == [["Carrying Agreement · Downstream Operators", "API terms", "Moon Box's interface to developers", None, "No Operator named; the agreement stands for them.", True], ["Pre-existing Agreement · Downstream Operators", "Reseller agreement 2024", "Moon Box to resellers, for resale", "Pre-existing: a Requirement of Downstream Operators cannot be set until this agreement is renewed or varied with its term (UT.7.4).", "No Operator named; the agreement stands for them.", True]])
      t = await E("[stepDone('dnop'), JSON.stringify(S.deployment.supply_agreements.map(a=>a.downstream||false))]"); chk("%d - ticked kept with the agreements; the step done" % w, t, t == [True, "[false,true,true,false]"])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/415 - built, two ticked, %d.png" % w)
      t = await E("(()=>{const w=mxGround('R','downstream'); return [!!w, w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null, allMissing().some(x=>x[0]==='choose' && /Downstream Operators/.test(x[1]))]})()")
      chk("%d - R required downstream: in conflict while the pre-existing agreement is ticked, naming it" % w, t, t[0] and "Reseller agreement 2024" in t[1] and "(UT.7.4)" in t[1] and t[2])
      await pg.locator("#view .dnbox[data-i='1'] .dnadd").click(); await pg.wait_for_timeout(400)
      await pg.locator("#view .dnopen .dnname").fill("Lunar Logistics"); await pg.locator("#view .dnopen .dnname").press("Tab"); await pg.wait_for_timeout(400)
      t = await E("[stepDone('dnop'), allMissing().filter(x=>x[0]==='dnop').map(x=>x[1])]"); chk("%d - a named Operator: its licence question open" % w, t, t == [False, ["Lunar Logistics: whether it has issued an AIC-DC licence"]])
      await pg.locator("#view .dnopen .dnlicq .seg button", has_text="yes").click(); await pg.wait_for_timeout(400)
      await pg.locator("#view .dnopen .cmurl input").fill("https://lunar.example/aic-dc/route"); await pg.locator("#view .dnopen .cmurl input").press("Tab"); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnopen input.sw").check(); await pg.wait_for_timeout(2500)
      t = await E("(()=>{const o=S.deployment.supply_agreements[1].operators[0], m=mxOf(o); return [o.name, o.has_own_licence, o.its_licence_page, !!m && m.O.core && m.S.core && !m.R.core, (document.querySelector('#view .dnopen .cmlich')||{}).textContent]})()")
      chk("%d - Lunar Logistics: a licence, its Licence Page read, its Matrix" % w, t, t[0] == "Lunar Logistics" and t[1] is True and t[2] == "https://lunar.example/aic-dc/route" and t[3] and t[4] == "AIC-DC Licence issued by Lunar Logistics")
      await pg.locator("#view .dnopen .cmclose").click(); await pg.wait_for_timeout(500)
      t = await E("(()=>{const b=document.querySelector('#view .dnbox[data-i=\"1\"]'); return [(b.querySelector('.dnlic')||{}).textContent, getComputedStyle(b.querySelector('.dnlic')).color, !!b.querySelector(':scope>.dnspine .nmx'), stepDone('dnop')]})()")
      chk("%d - the green label beside its name; the one Operator's Matrix at the box's end" % w, t, t[0] == "AIC-DC Licence" and t[2] and t[3] is True)
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/415 - built, Lunar Logistics named, %d.png" % w)
      await pg.locator("#view .dnck", has_text="Reseller agreement 2024").locator("input").uncheck(); await pg.wait_for_timeout(500)
      t = await E("(()=>{const w=mxGround('R','downstream'); return w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null})()")
      chk("%d - unticked: Lunar Logistics lacks R, so the cell stays in conflict, naming it" % w, t, t is not None and "Lunar Logistics does not hold this Profile." in t and "Reseller" not in t)
      await E("const o=S.deployment.supply_agreements[1].operators[0]; S.partyMx[partyKey(o)].matrix.R.core=true; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("[mxGround('R','downstream'), allMissing().some(x=>x[0]==='choose' && /Downstream Operators/.test(x[1]))]"); chk("%d - and with R held by Lunar Logistics, the cell is free" % w, t, t == [None, False])
      await E("S.at='recip'; draw()"); await pg.wait_for_timeout(300)
      await E("S.buildOn=false; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("steps().some(x=>x.id==='dnop')"); chk("%d - Building on the Deliverable no: the step leaves the bar" % w, t, t is False)
      await E("S.buildOn=true; S.delivIsAI=false; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("steps().some(x=>x.id==='dnop')"); chk("%d - the Deliverable not an AI Capability: not in the bar" % w, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r415", "PASS" if ok else "FAIL")
asyncio.run(main())
