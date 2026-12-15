import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT435")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R435'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}, {form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
COL = "[...document.querySelectorAll('#view .cdcol>.cdbox')].map(b=>[b.matches('[data-acc]') ? 'ACCESS' : b.querySelector('.nm').textContent, b.matches('[data-acc]')||b.classList.contains('cdaccm'), !!b.querySelector('.cdst')])"
TILES = "[...document.querySelectorAll('#view svg.cdlinks g.atile')].map(t=>[t.getAttribute('aria-label').toUpperCase(), Math.round(t.getBoundingClientRect().top)])"
OPEN = "allMissing().filter(x=>/^Access: uptake/.test(x[1])).map(x=>x[1])"
DL = "Which agreements set the terms of uptake within the Open Envelope?"
BOX = "(()=>{const b=document.querySelector('#view .cdacc'); if(!b) return null; return [b.querySelector('.k').textContent, b.querySelector('.nm').textContent, b.querySelector('.dl').textContent, [...b.querySelectorAll('.accacts .lk')].map(x=>x.textContent), b.getAttribute('aria-label'), !!b.querySelector('.dl .term[data-term=\\'Open Envelope\\']'), !b.querySelector('.term[data-term=Deliverable]'), !!b.querySelector('.cdst'), getComputedStyle(b.querySelector('.k')).textTransform]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      await E("S.deployment.supply_agreements=S.deployment.supply_agreements.slice(1,2); cdSel=null; remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E(BOX); chk("%d - the four texts, character for character; Open Envelope plain text in the line under the name (465); To do; the aria-label" % w, t, t and t[:5] == ["Access · Uptake within the Open Envelope", "No agreement yet", DL, ["Select a listed agreement", "+ Add an agreement"], "Access, uptake within the Open Envelope: no agreement yet"] and not t[5] and t[6] and t[7] and t[8] == "uppercase")
      t = await E("document.querySelector('#view .cdacc .k').innerText"); chk("%d - the kind line reads in capitals" % w, t, t == "ACCESS · UPTAKE WITHIN THE OPEN ENVELOPE")
      t = await E(OPEN); chk("%d - the open item stays" % w, t, t == ["Access: uptake within the Open Envelope - to do"])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/435 - built, the reserved box, %d.png" % w)
      await E("cdPanSet(null)"); await pg.wait_for_timeout(200); await pg.get_by_role("button", name="Select a listed agreement").click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .cdacc .acclist button')].map(x=>x.textContent)"); chk("%d - Select a listed agreement opens the list" % w, t, t == ["General terms of sale"])
      await pg.locator("#view .cdacc .acclist button", has_text="General terms of sale").click(); await pg.wait_for_timeout(500)
      t = [await E("!!document.querySelector('#view .cdacc')"), await E(TILES), await E("S.deployment.supply_agreements[0]._access"), await E(OPEN)]
      chk("%d - picking it marks it: ACCESS on its branch, the box gone, no item" % w, t, t[0] is False and len(t[1]) == 1 and t[2] == {"free": True} and t[3] == [])
      await E("delete S.deployment.supply_agreements[0]._access; cdSel=null; remember(); draw()"); await pg.wait_for_timeout(400)
      await pg.locator("#view .cdacc .accacts button", has_text="+ Add an agreement").click(); await pg.wait_for_timeout(900)
      t = await E("[S.deployment.supply_agreements.length, S.deployment.supply_agreements[1]._access, cdSel, !!document.querySelector('#view .cdopen')]"); chk("%d - + Add an agreement opens a new agreement answered yes" % w, t, t == [2, {"free": True}, 1, True])
      t = await E("(()=>{const q=document.querySelector('#view .cdopen .accq .seg button.on, #view .cdopen .accq .seg button[aria-pressed=true]'); return q ? q.textContent.trim() : null})()"); chk("%d - its question shows yes" % w, t, t == "yes")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r435", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
