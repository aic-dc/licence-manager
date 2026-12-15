import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT443")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R443'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}, {form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""

ITEM = "Access: uptake within the Open Envelope - to do"
BOX = "(()=>{const b=document.querySelector('#view .cdacc'); if(!b) return null; return [b.querySelector('.k').textContent, b.querySelector('.k').innerText, b.querySelector('.nm').textContent, b.querySelector('.dl').textContent, [...b.querySelectorAll('.accacts .lk')].map(x=>x.textContent), b.getAttribute('aria-label'), !!b.querySelector('.dl .term[data-term=\"Open Envelope\"]'), b.querySelector('.cdst') && b.querySelector('.cdst').textContent]})()"
FOOT = "(()=>{const f=document.querySelector('#view .cdfoot'); return [f ? f.textContent : null, allMissing().filter(x=>x[0]==='agree').map(x=>x[1])]})()"
TODO = "(()=>{openTodo(); const t=document.getElementById('todo'); const s=t ? t.innerText : ''; if(t) t.remove(); return s})()"
Q = "(()=>{const q=document.querySelector('#view .cdopen .accq'); if(!q) return null; const l=q.querySelector('label'); return [[...l.childNodes].filter(n=>!(n.classList&&n.classList.contains('cl'))).map(n=>n.classList&&n.classList.contains('term')?n.firstChild.textContent:n.textContent).join(''), (l.querySelector('.cl')||{}).textContent]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      t = await E(BOX)
      chk("%d - Access held, the Deliverable supplied, nothing marked: the reserved box's texts and aria-label, character for character" % w, t, t == ["Access · Uptake within the Open Envelope", "ACCESS · UPTAKE WITHIN THE OPEN ENVELOPE", "No agreement yet", "Which agreements set the terms of uptake within the Open Envelope?", ["Select a listed agreement", "+ Add an agreement"], "Access, uptake within the Open Envelope: no agreement yet", False, "To do"])
      f = await E(FOOT); n = len(f[1])
      chk("%d - the foot counts the item among the entries still needed, naming no place" % w, f, ITEM in f[1] and f[0] == "%d %s still needed here. You can go on and come back." % (n, "entry is" if n == 1 else "entries are"))
      t = await E(TODO); chk("%d - the To do panel lists it in the generic words, no old wording" % w, [ITEM in t, "free access terms" in t, "A.2.6" in t], ITEM in t and "free access terms" not in t)
      if SHOT: await E("document.querySelector('#view .cdacc').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/443 - built, the reserved box, %d.png" % w)
      await E("cdPick(1)"); await pg.wait_for_timeout(700)
      t = await E(Q); chk("%d - an agreement's box asks the question, cited A.2.6, A.2.7" % w, t, t == ["Does this agreement set the terms of uptake within the Open Envelope?", "A.2.6, A.2.7"])
      if SHOT: await E("document.querySelector('#view .cdopen .accq').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/443 - built, the agreement's question, %d.png" % w)
      await pg.locator("#view .cdopen .accq .seg button", has_text="yes").click(); await pg.wait_for_timeout(400); await E("cdSel=null; draw()"); await pg.wait_for_timeout(500)
      f2 = await E(FOOT); t = await E(BOX)
      chk("%d - answered yes: the box and its item gone, the foot one fewer" % w, [t, f2], t is None and ITEM not in f2[1] and len(f2[1]) == n - 1)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r443", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
