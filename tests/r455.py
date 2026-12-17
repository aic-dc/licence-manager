import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R455'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; ensureP('A').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced', _access:{free:true, terms:true}, downstream:false}, {form:'API terms', dealing:'Moon Box to developers', carriage:'referenced', downstream:true}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true, downstream:true}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
SHOT = os.environ.get("SHOT455")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      t = await E("(()=>{const out=[]; [0,1,2].forEach(i=>{cdSel=i; draw(); out.push([!!document.querySelector('#view .cdopen .cddnq'), /build the Deliverable into their own/.test(document.querySelector('#view .cdopen').innerText)])}); cdSel=null; draw(); return out})()")
      chk("%d - no agreement's box asks the building question" % w, t, t == [[False, False]] * 3)
      await pg.wait_for_timeout(500)
      t = await E("[/DOWNSTREAM|OPERATOR/.test([...document.querySelectorAll('#view svg.cdlinks text')].map(x=>x.textContent).join(' ')), document.querySelectorAll('#view svg.cdlinks text.blab').length, allMissing().filter(x=>/build the Deliverable/.test(x[1])).length]")
      chk("%d - no DOWNSTREAM OPERATOR label, no item for the question" % w, t, t == [False, 0, 0])
      t = await E("(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), dv=d.querySelector('.cddv').getBoundingClientRect(), col=d.querySelector('.cdcol').getBoundingClientRect(), fr=d.querySelector('.cdframe').getBoundingClientRect(), tr=[...d.querySelectorAll('svg.cdlinks path.ln')][0].getAttribute('d').match(/-?[\\d.]+/g).map(Number); const side=col.left>=fr.right-1; return side ? [tr[2], Math.round(((dv.right-D.left)+(Math.min(...[...d.querySelectorAll('.cdcol>[data-i], .cdcol>[data-acc]')].map(b=>b.getBoundingClientRect().left))-D.left))/2*2)/2] : [tr[3]+20, Math.round(col.left-D.left)]})()")
      chk("%d - the trunk where it stood before 429: halfway between the Deliverable and the boxes (narrow: 20px left of the column)" % w, t, abs(t[0] - t[1]) <= 1)
      t = await E("(()=>{const g=[...document.querySelectorAll('#view svg.cdlinks g.atile')]; return g.map(x=>{const r=x.querySelector('rect'), s=getComputedStyle(r), tx=x.querySelector('text'), ts=getComputedStyle(tx); return [x.querySelector('title').textContent, x.getAttribute('aria-label'), r.getAttribute('width'), r.getAttribute('rx'), s.fill, s.stroke, s.strokeWidth, tx.textContent, ts.fill, ts.fontSize, ts.fontWeight]})})()")
      chk("%d - the agreement answered yes to Access carries the mark (495): titled Access, a white pill 22px high, radius 11, a 1.3px #4B5563 line, the word Access 12.5px 600 #181816" % w, t, len(t) == 1 and t[0][:2] == ["Access", "Access"] and 50 <= int(t[0][2]) <= 72 and t[0][3:] == ["11", "rgb(255, 255, 255)", "rgb(75, 85, 99)", "1.3px", "Access", "rgb(24, 24, 22)", "12.5px", "600"])
      t = await E("(()=>{const g=document.querySelector('#view svg.cdlinks g.atile rect'), x=+g.getAttribute('x')+(+g.getAttribute('width'))/2, y=+g.getAttribute('y')+11, segs=[...document.querySelectorAll('#view svg.cdlinks path.ln')].map(p=>p.getAttribute('d')).filter(d=>/^M[\\d.]+ [\\d.]+ H[\\d.]+( V[\\d.]+)?$/.test(d)).map(d=>d.slice(1).split(/ V/)[0].split(/ H| /).map(Number)); const s=segs.filter(v=>Math.abs(v[1]-y)<=.5).sort((a,b)=>a[2]-b[2])[0]; return s ? [Math.abs((s[0]+s[2])/2-x) <= 1, s, x, y] : [false, null, x, y]})()")
      chk("%d - in the middle of the piece before the first Access arrow turns down (511)" % w, t, t[0])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView({block:'start'})"); await pg.screenshot(path=SHOT + "/455 - built, Carrying the Licence, %d.png" % w, full_page=True)
      await E("S.deployment.downstream_operators=[]; goId('dnop')"); await pg.wait_for_timeout(600)
      await E("dnAdd()"); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .dnidq .seg button", has_text="Identified").first.click(); await pg.wait_for_timeout(300)
      await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300)
      t = await E("[...document.querySelectorAll('#view .dnopen .cdklist [role=option]')].map(x=>x.textContent)")
      chk("%d - the Manager's dropdown (470) lists every agreement, then + Add an agreement (468)" % w, t, len(t) == 4 and t[0].startswith("General terms of sale") and t[1].startswith("API terms") and t[2].startswith("Reseller agreement 2024") and "Pre-existing" in t[2] and t[3] == "+ Add an agreement")
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(200)
      await E("dnClose()"); await pg.wait_for_timeout(300)
      t = await E("[document.querySelectorAll('#view .dnnode').length, dn74Why('O')]"); chk("%d - no Operator: no node; the Pre-existing agreement leaves the Downstream position open" % w, t, t == [0, None])
      await E("S.deployment.downstream_operators=[{name:'Orbit Apps', has_own_licence:true, hand_matrix: mxNorm([{profile:'O',core:true}]), deals:[{agreement:agId(cdAgs()[2]), signed_on:'2024-06-12'}]}]; remember(); draw()"); await pg.wait_for_timeout(500)
      t = await E("[[...document.querySelectorAll('#view .dnnode')].map(n=>n.getAttribute('aria-label')), (()=>{const w=dn74Why('O'); return w ? w.map(x=>typeof x==='string'?x:x.textContent).join('') : null})()]")
      chk("%d - an Operator under it: no node (492), and the Pre-existing agreement closes the position" % w, t, t[0] == [] and t[1] and t[1].startswith("Reseller agreement 2024 is a Pre-existing Agreement"))
      if SHOT: await pg.screenshot(path=SHOT + "/455 - built, Downstream Operators, %d.png" % w, full_page=True)
      await E("goId('agree'); S.stView={agree:'list'}; draw()"); await pg.wait_for_timeout(400)
      t = await E("[...document.querySelectorAll('#view .stlist thead th')].map(x=>x.textContent)")
      chk("%d - the Agreements List's columns" % w, t, t == ["Agreement", "Kind", "The dealing it covers", "Pre-existing", "Carries the reference", "Date of the notice", "Access", "Still open"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r455", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
