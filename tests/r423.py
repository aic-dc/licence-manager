import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT423")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R423'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}, {form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
COL = "[...document.querySelectorAll('#view .cdcol>.cdbox')].map(b=>[b.matches('[data-acc]') ? 'ACCESS' : b.querySelector('.nm').textContent, b.matches('[data-acc]')||b.classList.contains('cdaccm'), !!b.querySelector('.cdst.missing')])"
TILES = "[...document.querySelectorAll('#view svg.cdlinks g.atile')].map(t=>[t.getAttribute('aria-label').toUpperCase(), Math.round(t.getBoundingClientRect().top)])"
OPEN = "allMissing().filter(x=>/^Access: uptake/.test(x[1])).map(x=>x[1])"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      t = await E(COL); chk("%d - Access held, nothing marked: the reserved box first, To do" % w, t, t[0] == ["ACCESS", True, True] and [x[0] for x in t[1:]] == ["Reseller agreement 2024", "General terms of sale", "API terms"])
      t = await E("(()=>{const b=document.querySelector('#view .cdacc'), cs=getComputedStyle(b); return [b.querySelector('.k').textContent, b.querySelector('.nm').textContent, b.querySelector('.dl').textContent, cs.borderTopStyle, cs.borderTopColor, cs.backgroundColor, !!b.querySelector('.dl .term[data-term=\"Open Envelope\"]'), [...b.querySelectorAll('.accacts .lk')].map(x=>x.textContent)]})()")
      chk("%d - its words, dashed amber, Open Envelope plain text (465), the two links" % w, t, t == ["Access · Uptake within the Open Envelope", "No agreement yet", "Which agreements set the terms of uptake within the Open Envelope?", "dashed", "rgb(201, 133, 26)", "rgb(255, 251, 243)", False, ["Select a listed agreement", "+ Add an agreement"]])
      t = await E("[...document.querySelectorAll('#view svg.cdlinks path.ln.acc')].length"); t2 = await E(TILES)
      chk("%d - its branch dashed amber (and, beside the frame, the trunk up to it), the Access label" % w, [t, t2], t == (2 if w == 1440 else 1) and len(t2) == 1)
      t = await E(OPEN); chk("%d - an open item, the step To do" % w, t, t == ["Access: uptake within the Open Envelope - to do"])
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, nothing marked, %d.png" % w, full_page=False)
      await E("cdPanSet(null)"); await pg.wait_for_timeout(200); await pg.get_by_role("button", name="Select a listed agreement").click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .cdacc .acclist button')].map(x=>x.textContent)"); chk("%d - Select a listed agreement lists them" % w, t, t == ["Reseller agreement 2024", "General terms of sale", "API terms"])
      await pg.locator("#view .cdacc .acclist button", has_text="General terms of sale").click(); await pg.wait_for_timeout(400)
      t = await E(COL); chk("%d - General terms of sale first, marked, nothing to do; the reserved box gone" % w, t, t[0] == ["General terms of sale", True, False] and not any(x[0] == "ACCESS" for x in t))
      t = await E("[document.querySelectorAll('#view .acctick, #view .cdaccm input[type=checkbox]').length, " + OPEN + "]"); chk("%d - no tick; nothing counted for Access" % w, t, t == [0, []])
      t = await E(TILES); chk("%d - the Access label at its branch" % w, t, len(t) == 1)
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, General terms of sale marked, %d.png" % w)
      # mark API terms in its open box
      await E("cdPick(2)"); await pg.wait_for_timeout(700)
      t = await E("(()=>{const q=document.querySelector('#view .cdopen .accq'); return q ? (l=>[...l.childNodes].filter(n=>!(n.classList&&n.classList.contains('cl'))).map(n=>n.classList&&n.classList.contains('term')?n.firstChild.textContent:n.textContent).join(''))(q.querySelector('label')) : null})()"); chk("%d - in the open box: the Access question" % w, t, t == "Does this agreement set the terms of uptake within the Open Envelope?")
      await pg.locator("#view .cdopen .accq .seg button", has_text="yes").click(); await pg.wait_for_timeout(400)
      await E("cdSel=null; draw()"); await pg.wait_for_timeout(500)
      t = await E(COL); t2 = await E(TILES)
      chk("%d - API terms too: two marked boxes first, in the list's order, one Access label a row (511): one row wide, two stacked" % w, [t, t2], [x[0] for x in t[:2]] == ["General terms of sale", "API terms"] and t[0][1] and t[1][1] and not t[2][1] and len(t2) == (1 if w > 700 else 2))
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, two marked, %d.png" % w)
      # unmark both: the reserved box back
      await E("S.deployment.supply_agreements.forEach(a=>accPut(a,'free',false)); remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(COL); chk("%d - unmarking the last brings the reserved box back" % w, t[0], t[0][0] == "ACCESS")
      await E("S.deployment.supply_agreements[1]._access={free:true, terms:true}; delete S.decl.entries.profiles.A.core; tidyP('A'); remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E("[document.querySelectorAll('#view .cdacc, #view .cdaccm, #view .acctick, #view .accq, #view svg.cdlinks text.blab, #view svg.cdlinks g.atile').length, S.deployment.supply_agreements[1]._access, " + OPEN + "]")
      chk("%d - Access not held: no A anywhere, the marks kept" % w, t, t == [0, {"free": True, "terms": True}, []])
      t = await E("/Does a Person take/.test(document.body.innerText + document.documentElement.outerHTML)"); chk("%d - no text reads Does a Person take" % w, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r423", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
