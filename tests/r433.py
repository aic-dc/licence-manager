import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT433")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R433'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}, {form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
COL = "[...document.querySelectorAll('#view .cdcol>.cdbox')].map(b=>[b.matches('[data-acc]') ? 'ACCESS' : b.querySelector('.nm').textContent, b.matches('[data-acc]')||b.classList.contains('cdaccm'), !!b.querySelector('.cdst')])"
TILES = "[...document.querySelectorAll('#view svg.cdlinks g.atile')].map(t=>[t.getAttribute('aria-label').toUpperCase(), Math.round(t.getBoundingClientRect().top)])"
OPEN = "allMissing().filter(x=>/^Access: uptake/.test(x[1])).map(x=>x[1])"
NQ = "Does this agreement set the terms of uptake within the Open Envelope?"
Q = "(()=>{const q=document.querySelector('#view .cdopen .accq'); if(!q) return null; const l=q.querySelector('label'); return [[...l.childNodes].filter(n=>!(n.classList&&n.classList.contains('cl'))).map(n=>n.classList&&n.classList.contains('term')?n.firstChild.textContent:n.textContent).join(''), (l.querySelector('.cl')||{}).textContent, q.parentNode.querySelectorAll('.acctick, input[type=checkbox]').length]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      await E("cdPick(1)"); await pg.wait_for_timeout(700)
      t = await E(Q); chk("%d - the question, character for character, cited A.2.6, A.2.7, no tick under it" % w, t, t == [NQ, "A.2.6, A.2.7", 0])
      t = await E(OPEN); chk("%d - unanswered: the reserved branch's item" % w, t, t == ["Access: uptake within the Open Envelope - to do"])
      if SHOT: await E("document.querySelector('#view .cdopen').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/433 - built, the question, %d.png" % w)
      await pg.locator("#view .cdopen .accq .seg button", has_text="yes").click(); await pg.wait_for_timeout(500)
      t = await E("[" + OPEN + ", allMissing().filter(x=>x[0]==='agree'&&/^Access/.test(x[1])).length, (" + Q + ")[2]]"); chk("%d - yes: no Access item at all, still no tick" % w, t, t == [[], 0, 0])
      await E("cdSel=null; draw()"); await pg.wait_for_timeout(500)
      t = await E(TILES); t2 = await E(COL); chk("%d - ACCESS on its branch; the reserved box gone" % w, [t, t2[0]], len(t) == 1 and t2[0][:2] == ["General terms of sale", True] and not any(x[0] == "ACCESS" for x in t2))
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/433 - built, answered yes, %d.png" % w)
      await E("cdPick(1)"); await pg.wait_for_timeout(700)
      await pg.locator("#view .cdopen .accq .seg button", has_text="no").click(); await pg.wait_for_timeout(500)
      t = await E(OPEN); chk("%d - answered no: the reserved branch's item back" % w, t, t == ["Access: uptake within the Open Envelope - to do"])
      await E("S.deployment.supply_agreements[0]._access={free:true, terms:false}; S.deployment.supply_agreements[1]._access={free:false, terms:true}; remember(); cdSel=null; draw()"); await pg.wait_for_timeout(300)
      await pg.wait_for_timeout(1200); await E("(async()=>{await openLicence(S.id); S.at='agree'; cdSel=null; draw()})()"); await pg.wait_for_timeout(900)
      t = [True, await E("S.deployment.supply_agreements.map(a=>a._access||null)")]
      t3 = await E(COL); t4 = await E(OPEN)
      chk("%d - a record with _access.terms: kept untouched, the marks read from free alone" % w, [t, t3[0][:2], t4], t[1][0] == {"free": True, "terms": False} and t[1][1] == {"free": False, "terms": True} and t3[0][:2] == ["Reseller agreement 2024", True] and t4 == [])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r433", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
