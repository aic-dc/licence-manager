import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT428")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R428'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced', _access:{free:true, terms:true}, downstream:false}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced', downstream:true}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true, downstream:true}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
Q = "Does this agreement allow the Recipient to build the Deliverable into their own products or services?"
LABS = """(()=>{const d=document.querySelector('#view .cdd'); const bx=[...d.querySelectorAll('.cdcol>[data-i]')]; const ls=[...d.querySelectorAll('svg.cdlinks text.blab')].map(t=>{const r=t.getBoundingClientRect(); return {w:[...t.querySelectorAll('tspan')].map(s=>s.textContent), top:r.top, bottom:r.bottom, left:r.left, right:r.right}});
  const segs=[...d.querySelectorAll('svg.cdlinks path.ln')].map(p=>p.getAttribute('d')).filter(x=>/^M[\\d.]+ [\\d.]+ H[\\d.]+$/.test(x)), D=d.getBoundingClientRect();
  return bx.map(b=>{const nm=b.querySelector('.nm').textContent, r=b.getBoundingClientRect(), sg=segs.map(x=>x.slice(1).split(/ H| /).map(Number)).find(v=>Math.abs(v[2]+7-(r.left-D.left))<=1.5 && v[1]+D.top>r.top && v[1]+D.top<r.bottom); if(!sg) return [nm, null]; const ey=sg[1]+D.top, x0=sg[0]+D.left, x1=sg[2]+D.left; const mine=ls.filter(l=>(l.left+l.right)/2>=x0-1 && (l.left+l.right)/2<=x1+1 && Math.abs((l.top+l.bottom)/2-ey)<30); return [nm, mine.map(l=>[l.w.join('/'), l.bottom<=ey ? 'above' : 'under', Math.round(l.bottom<=ey ? ey-l.bottom : l.top-ey)])]})})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      t = await E("(()=>{const out=[]; [0,1,2].forEach(i=>{cdSel=i; draw(); const q=document.querySelector('#view .cdopen .cddnq'); out.push(q ? [q.querySelector('.cdqt').textContent, !!q.querySelector('.cdqt .term[data-term=Deliverable]'), [...q.querySelectorAll('.seg button[aria-pressed=true]')].map(x=>x.textContent)] : null)}); cdSel=null; draw(); return out})()")
      chk("%d - the question in each box, word for word, Deliverable a term, the answers" % w, t, [x[0] for x in t] == [Q] * 3 and all(x[1] for x in t) and [x[2] for x in t] == [["no"], ["yes"], ["yes"]])
      await pg.wait_for_timeout(400)
      t = await E(LABS)
      chk("%d - Access above the first branch; downstream/operator under the second and third" % w, t, t[0][1] and [x[:2] for x in t[0][1]] == [["ACCESS", "above"]] and [x[:2] for x in t[1][1]] == [["DOWNSTREAM/OPERATOR", "under"]] and [x[:2] for x in t[2][1]] == [["DOWNSTREAM/OPERATOR", "under"]] and all(abs(x[2] - (4 if x[1] == "above" else 5)) <= 1.5 for y in t for x in y[1]))
      E_tiles = await E("document.querySelectorAll('#view svg.cdlinks .atile').length"); t = await E("[...document.querySelectorAll('#view svg.cdlinks text.blab')].map(x=>{const c=getComputedStyle(x); return [c.fontSize, c.fontWeight, c.fill]})"); chk("%d - small labels, no tiles" % w, t, t and all(float(x[0][:-2]) <= 11 for x in t) and not E_tiles)
      t = await E("document.querySelectorAll('#view svg.cdlinks .atile').length"); chk("%d - no A tile" % w, t, t == 0)
      if SHOT: await pg.screenshot(path=SHOT + "/428 - built, three agreements, %d.png" % w)
      await E("S.deployment.supply_agreements.push({form:'Open terms', dealing:'Moon Box to everyone, free', carriage:'referenced', _access:{free:true, terms:true}, downstream:true}); remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E(LABS); o = [x for x in t if x[0] == "Open terms"][0]
      chk("%d - an agreement marked both: Access above, downstream operator under" % w, o, sorted(x[:2] for x in o[1]) == [["ACCESS", "above"], ["DOWNSTREAM/OPERATOR", "under"]])
      if SHOT: await pg.screenshot(path=SHOT + "/428 - built, both marks, %d.png" % w)
      await E("S.deployment.supply_agreements.pop(); remember(); goId('dnop')"); await pg.wait_for_timeout(700)
      t = await E("[[...document.querySelectorAll('#view .cdcol>.dnbox .dnmain>.nm')].map(x=>x.textContent), !!document.querySelector('#view .dnpick'), document.querySelectorAll('#view .dnbox .dnpre').length, !!document.querySelector('#view .dnbox[data-i=\"2\"] .dnpre'), document.querySelectorAll('#view svg.cdlinks text.blab').length]")
      chk("%d - Downstream Operators: API terms and the Reseller agreement, its Pre-existing note, no tick panel, no labels" % w, t, t == [["API terms", "Reseller agreement 2024"], False, 1, True, 0])
      if SHOT: await pg.screenshot(path=SHOT + "/428 - built, Downstream Operators, %d.png" % w)
      await E("goId('agree')"); await pg.wait_for_timeout(500)
      await E("(()=>{cdSel=1; draw(); [...document.querySelectorAll('#view .cdopen .cddnq .seg button')].find(b=>b.textContent==='no').click()})()"); await pg.wait_for_timeout(500)
      await E("cdSel=null; draw()"); await pg.wait_for_timeout(400)
      t = await E(LABS); chk("%d - no on API terms: its label goes" % w, t[1], t[1][0] == "API terms" and t[1][1] == [])
      await E("goId('dnop')"); await pg.wait_for_timeout(500)
      t = await E("[...document.querySelectorAll('#view .cdcol>.dnbox .dnmain>.nm')].map(x=>x.textContent)"); chk("%d - and its branch in Downstream Operators" % w, t, t == ["Reseller agreement 2024"])
      await E("S.buildOn=false; remember(); gateMoved(); S.at='agree'; cdSel=2; draw()"); await pg.wait_for_timeout(600)
      t = await E("[!!document.querySelector('#view .cddnq'), document.querySelectorAll('#view svg.cdlinks text.blab').length, steps().some(x=>x.id==='dnop'), S.deployment.supply_agreements.map(a=>a.downstream)]")
      chk("%d - Building on the Deliverable no: the question, the downstream labels and the step gone, the answers kept" % w, t, t[0] is False and t[1] == 1 and t[2] is False and t[3] == [False, False, True])
      t = await E("[cdSel=null, draw(), S.deployment.supply_agreements.push({form:'X'}), S.buildOn=true, gateMoved(), draw(), allMissing().filter(x=>/build the Deliverable/.test(x[1])).map(x=>x[0]+' '+x[1])][6]")
      chk("%d - an unanswered question counts under Agreements with Recipients" % w, t, t == ["agree X: whether it allows the Recipient to build the Deliverable into their own products or services"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r428", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
