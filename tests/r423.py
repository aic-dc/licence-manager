import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT423")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R423'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}, {form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
COL = "[...document.querySelectorAll('#view .cdcol>.cdbox')].map(b=>[b.matches('[data-acc]') ? 'ACCESS' : b.querySelector('.nm').textContent, b.matches('[data-acc]')||b.classList.contains('cdaccm'), !!b.querySelector('.cdst')])"
TILES = "(()=>{const t=[...document.querySelectorAll('#view svg.cdlinks .atile')]; return t.map(g=>{const r=g.querySelector('rect').getBoundingClientRect(); return [g.querySelector('text').textContent, Math.round(r.width), Math.round(r.top)]})})()"
OPEN = "allMissing().filter(x=>/^Access: .*A\\.2\\.6/.test(x[1])).map(x=>x[1])"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      t = await E(COL); chk("%d - Access held, nothing marked: the reserved box first, To do" % w, t, t[0] == ["ACCESS", True, True] and [x[0] for x in t[1:]] == ["Reseller agreement 2024", "General terms of sale", "API terms"])
      t = await E("(()=>{const b=document.querySelector('#view .cdacc'), cs=getComputedStyle(b); return [b.querySelector('.k').textContent, b.querySelector('.nm').textContent, b.querySelector('.dl').textContent, cs.borderTopStyle, cs.borderTopColor, cs.backgroundColor, !!b.querySelector('.dl .term[data-term=\"Open Envelope\"]'), [...b.querySelectorAll('.accacts .lk')].map(x=>x.textContent)]})()")
      chk("%d - its words, dashed amber, Open Envelope a term, the two links" % w, t, t == ["Access · Free access terms", "Not yet pointed at an agreement", "The terms under which people take up the Deliverable free, within the Open Envelope (A.2.6).", "dashed", "rgb(201, 133, 26)", "rgb(255, 251, 243)", True, ["Choose an agreement", "+ Add one"]])
      t = await E("[...document.querySelectorAll('#view svg.cdlinks path.ln.acc')].length"); t2 = await E(TILES)
      chk("%d - its branch dashed amber (and, beside the frame, the trunk up to it), the A tile, 22 px" % w, [t, t2], t == (2 if w == 1440 else 1) and len(t2) == 1 and t2[0][:2] == ["A", 22])
      t = await E("(()=>{const r=document.querySelector('#view svg.cdlinks .atile rect'); return [getComputedStyle(r).fill, getComputedStyle(r.nextSibling).fontFamily]})()"); chk("%d - the tile #1F2937, the mono face" % w, t, t[0] == "rgb(31, 41, 55)" and "mono" in t[1].lower() or "Mono" in t[1])
      t = await E(OPEN); chk("%d - an open item, the step To do" % w, t, t == ["Access: the free access terms - not yet pointed at an agreement (A.2.6)"])
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, nothing marked, %d.png" % w, full_page=False)
      await pg.get_by_role("button", name="Choose an agreement").click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .cdacc .acclist button')].map(x=>x.textContent)"); chk("%d - Choose an agreement lists them" % w, t, t == ["Reseller agreement 2024", "General terms of sale", "API terms"])
      await pg.locator("#view .cdacc .acclist button", has_text="General terms of sale").click(); await pg.wait_for_timeout(400)
      t = await E(COL); chk("%d - General terms of sale first, marked, To do; the reserved box gone" % w, t, t[0] == ["General terms of sale", True, True] and not any(x[0] == "ACCESS" for x in t))
      t = await E("(()=>{const b=document.querySelector('#view .cdaccm'), c=b.querySelector('.acctick input'); return [b.querySelector('.acctick').textContent, c.checked]})()")
      chk("%d - the tick, unticked" % w, t, t == ["Its terms are the same as every other Recipient's, apart from payment, and limit nothing Access commits (A.2.6, A.2.7).", False])
      t = await E(OPEN); chk("%d - counted" % w, t, t == ["Access: General terms of sale - whether its terms are the same as every other Recipient's, apart from payment (A.2.6, A.2.7)"])
      t = await E(TILES); chk("%d - the A tile at its branch" % w, t, len(t) == 1)
      await pg.locator("#view .cdaccm .acctick input").click(); await pg.wait_for_timeout(400)
      t = await E("[" + OPEN + ", !!document.querySelector('#view .cdopen'), !!document.querySelector('#view .cdaccm .cdst')]"); chk("%d - ticking clears the item, opens nothing" % w, t, t == [[], False, False])
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, General terms of sale marked and ticked, %d.png" % w)
      # mark API terms in its open box
      await E("cdPick(2)"); await pg.wait_for_timeout(700)
      t = await E("(()=>{const q=document.querySelector('#view .cdopen .accq'); return q ? q.querySelector('label').childNodes[0].textContent : null})()"); chk("%d - in the open box: Free access terms under Access" % w, t, t == "Free access terms under Access")
      await pg.locator("#view .cdopen .accq .seg button", has_text="yes").click(); await pg.wait_for_timeout(400)
      await E("cdSel=null; draw()"); await pg.wait_for_timeout(500)
      t = await E(COL); t2 = await E(TILES)
      chk("%d - API terms too: two A boxes first, in the list's order, two tiles" % w, [t, t2], [x[0] for x in t[:2]] == ["General terms of sale", "API terms"] and t[0][1] and t[1][1] and not t[2][1] and len(t2) == 2)
      if SHOT: await pg.screenshot(path=SHOT + "/423 - built, two marked, %d.png" % w)
      # unmark both: the reserved box back
      await E("S.deployment.supply_agreements.forEach(a=>accPut(a,'free',false)); remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(COL); chk("%d - unmarking the last brings the reserved box back" % w, t[0], t[0][0] == "ACCESS")
      await E("S.deployment.supply_agreements[1]._access={free:true, terms:true}; delete S.decl.entries.profiles.A.core; tidyP('A'); remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E("[document.querySelectorAll('#view .cdacc, #view .cdaccm, #view .acctick, #view .accq, #view svg.cdlinks .atile').length, S.deployment.supply_agreements[1]._access, " + OPEN + "]")
      chk("%d - Access not held: no A anywhere, the marks kept" % w, t, t == [0, {"free": True, "terms": True}, []])
      t = await E("/Does a Person take/.test(document.body.innerText + document.documentElement.outerHTML)"); chk("%d - no text reads Does a Person take" % w, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r423", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
