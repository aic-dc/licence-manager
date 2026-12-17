import asyncio, os, json
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT451")
SETUP = """async(old)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R451'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-15'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify'}];
  if (old) { S.deployment.supply_agreements[0].downstream=true; S.deployment.supply_agreements[1].downstream=true; S.deployment.supply_agreements[0].operators=[{name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/aic-dc/route'}, {name:'Orbit Apps', has_own_licence:false}]; S.deployment.supply_agreements[1].operators=[{name:'orbit apps'}]; }
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='dnop'; draw();}"""
WK = {"deployments": [{"page": "https://lunar.example/aic-dc/route", "record": {"deliverable": "Route Planner", "matrix": [{"profile": "O", "core": True}, {"profile": "S", "core": True}], "deployment": {"ai_capabilities": [{"name": "Moon Box", "supplier": {"name": "Ceres Ltd", "its_licence_page": "https://flowers.example/aic-dc/flowers"}}]}}}]}
BOX = "(k=>{const b=document.querySelector('#view .dnbox[data-k=\"'+k+'\"]'); if(!b) return null; return {k:b.querySelector('.dnmain>.k').textContent, st:(b.querySelector('.cdst')||{}).textContent||null, nm:b.querySelector('.dnmain>.nm') ? b.querySelector('.dnmain>.nm').firstChild.nodeValue : null, lic:(b.querySelector('.dnlic')||{}).textContent||null, lines:b.querySelectorAll('.dndl').length, deals:((dnList()[k]||{}).deals||[]).map(d=>{const g=dnAg(d.agreement); return 'Under '+(g?cdName(g[0], g[1]):'?')+(g&&dnPre(g[0])?' · Pre-existing':'')+(d.signed_on?' · from '+d.signed_on:'')}), mx:!!b.querySelector('.dnspine .mxmini, .dnspine svg, .dnspine table, .dnspine > *')}})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://lunar.example/.well-known/aic-dc", lambda r: r.fulfill(body=json.dumps(WK), content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, False); await pg.wait_for_timeout(800)
      t = await E("[S.at, document.querySelectorAll('#view .dnbox').length, !!document.querySelector('#view .stladdrow .cdadd'), document.querySelectorAll('#view .dnnode').length]")
      chk("%d - the step with no Operator: the add box, no box, no node" % w, t, t == ["dnop", 0, True, 0])
      if SHOT: await pg.screenshot(path=SHOT + "/451 - built, no Operator yet, %d.png" % w)
      await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(400)
      await pg.locator("#view .dnopen .dnidq .seg button", has_text="Identified").first.click(); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnopen .dnname").fill("Lunar Logistics"); await pg.locator("#view .dnopen .dnname").press("Tab"); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .dnopen .cdklist [role=option]')].map(x=>x.textContent)")
      chk("%d - the Manager's dropdown (470) offers every agreement, a Pre-existing one marked, then + Add an agreement" % w, t, len(t) == 3 and t[0].startswith("API terms") and t[1].startswith("Reseller agreement 2024") and "Pre-existing" in t[1] and t[2] == "+ Add an agreement")
      await pg.locator("#view .dnopen .cdklist [role=option]").first.click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .dnopen .rqdot')].map(d=>d.previousElementSibling.className)")
      chk("%d - the date left empty: the amber dot at the date, and at the licence question" % w, t, any("dnsig" in x for x in t) and any("seg" in x for x in t))
      await pg.locator("#view .dnopen input.dnsig").fill("2025-03-03"); await pg.locator("#view .dnopen input.dnsig").dispatch_event("change"); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnopen .dnlicq .seg button", has_text="yes").click(); await pg.wait_for_timeout(300)
      u = pg.locator("#view .dnopen .cmurl input"); await u.fill("https://lunar.example/aic-dc/route"); await u.dispatch_event("change"); await pg.wait_for_timeout(300)
      await E("dnClose()"); await pg.wait_for_timeout(500)
      t = await E(BOX + "(0)")
      chk("%d - Lunar Logistics closed: kind line, Done, name; no licence label or deal lines on the closed box (488); under API terms from 3 March 2025" % w, t, t and t["k"] == "Downstream Operator" and t["st"] == "Done" and t["nm"] == "Lunar Logistics" and t["lic"] is None and t["lines"] == 0 and t["deals"] == ["Under API terms · from 2025-03-03"])
      t = await E("!!document.querySelector('#view .dnd .cmsyncp:not(.one)')"); chk("%d - no Sync all here: it is on Propagation (484)" % w, t, t is False)
      await E("readParties(licOps().map(x=>x[0]), true)"); await pg.wait_for_timeout(1800)
      t = await E("[JSON.stringify((dnList()[0].found||[]).map(f=>f.deliverable)), [...document.querySelectorAll('#view .dncard')].filter(c=>/Route Planner/.test(c.textContent) && c.querySelector('.matrix')).length]")
      chk("%d - synced: its Deployment built on ours found, a card with its Matrix (492)" % w, t, t[0] == '["Route Planner"]' and t[1] == 1)
      if SHOT: await pg.screenshot(path=SHOT + "/451 - built, Lunar Logistics synced, %d.png" % w)
      await E("""(()=>{const L=S.deployment.downstream_operators; L.push({name:'Orbit Apps', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-04-01'},{agreement:agId(cdAgs()[1]), signed_on:'2024-06-12'}]}); remember(); draw()})()"""); await pg.wait_for_timeout(500)
      t = await E(BOX + "(1)"); chk("%d - Orbit Apps under both agreements: two lines" % w, t, t and t["deals"] == ["Under API terms · from 2025-04-01", "Under Reseller agreement 2024 · Pre-existing · from 2024-06-12"] and t["st"] == "Done")
      await E("delete dnList()[1].deals[1].signed_on; remember(); dnPick(1)"); await pg.wait_for_timeout(500)
      t = await E("[...document.querySelectorAll('#view .dnopen .rqdot')].map(d=>d.previousElementSibling.className)")
      chk("%d - a date left empty: the dot at that date" % w, t, len(t) == 1 and "dnsig" in t[0])
      await E("dnClose()"); await pg.wait_for_timeout(400); t = await E(BOX + "(1)"); chk("%d - the box To do" % w, t["st"], t["st"] == "To do")
      t = await E("allMissing().filter(x=>x[0]==='dnop').map(x=>x[1])"); chk("%d - the item counted in the foot" % w, t, t == ["Orbit Apps: the date it took effect under Reseller agreement 2024"])
      if SHOT: await pg.screenshot(path=SHOT + "/451 - built, a date left empty, %d.png" % w)
      await E("ensureP('O').downstream=false; S.decl.entries.profiles.O.downstream=false; S.at='choose'; draw()"); await pg.wait_for_timeout(600)
      t = await E("(()=>{const w=dn74Why('O'); return w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null})()")
      chk("%d - Openness at Downstream: the card names the Pre-existing agreement and Orbit Apps" % w, t, t and "Reseller agreement 2024 is a Pre-existing Agreement" in t and "Orbit Apps does not hold this Profile" in t)
      await E("goId('agree')"); await pg.wait_for_timeout(500); await E("cdRemove(0)"); await pg.wait_for_timeout(700); await E("goId('dnop')"); await pg.wait_for_timeout(600)
      t = [await E(BOX + "(0)"), await E("JSON.stringify(dnList()[0].deals||null)")]
      chk("%d - API terms removed in Agreements: Lunar Logistics' row gone, the box To do" % w, t, t[0]["deals"] == [] and t[0]["st"] == "To do" and t[1] == "null")
      await pg.close()
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, True); await pg.wait_for_timeout(800)
      t = await E("[dnList().map(o=>[o.name, (o.deals||[]).map(d=>cdName(...[dnAg(d.agreement)].map(g=>g)[0]))]), cdAgs().map(a=>a.operators||null), dnList().map(o=>o.has_own_licence)]")
      chk("%d - a record saved before: its Operators migrated, the same name under two agreements one Operator with two, no dates" % w, t, t[0] == [["Lunar Logistics", ["API terms"]], ["Orbit Apps", ["API terms", "Reseller agreement 2024"]]] and t[1] == [None, None] and t[2] == [True, False])
      t = [await E(BOX + "(0)"), await E(BOX + "(1)")]; chk("%d - migrated boxes To do, for want of a date" % w, [x["st"] for x in t], [x["st"] for x in t] == ["To do", "To do"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r451", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
