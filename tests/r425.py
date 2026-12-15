import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT425")
SETUP = """async(pre)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R425'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=pre ? [{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}] : [{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; cdSel=pre ? 1 : 0; draw();}"""
STATE = """(()=>{const lit=[...document.querySelectorAll('#view .cdref.cdlit')].map(x=>x.id), pl=document.querySelector('#view svg.cdptr .pl'), dots=document.querySelectorAll('#view svg.cdptr .pd').length; let ends=null; if (pl) { const d=pl.getAttribute('d').split(' L').map(p=>p.replace('M','').split(' ').map(Number)); ends=[d[0], d[d.length-1]]; } return [lit, !!pl, dots, ends, pl ? getComputedStyle(pl).strokeDasharray : null]})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, True); await pg.wait_for_timeout(900)
      t = await E("[...document.querySelectorAll('#view .cdopen .cdq label')].map(l=>[l.querySelector('.cdqt').textContent, (()=>{const c=getComputedStyle(l.querySelector('.cdpt')); return [c.textDecorationLine, c.textDecorationColor, c.textDecorationStyle, c.textUnderlineOffset, l.querySelector('.cdpt').getAttribute('aria-describedby'), l.querySelector('.cdpt').tabIndex]})()])")
      chk("%d - the two questions, their wording, the word underlined red, solid, Tab, describedby" % w, t, [x[0] for x in t] == ["Does it carry the reference?", "Has notice been given?"] and t[0][1] == ["underline", "rgb(200, 16, 46)", "solid", "3px", "cdrefp", 0] and t[1][1][4] == "cdnotp")
      await pg.locator("#view .cdopen .cdpt", has_text="reference").hover(); await pg.wait_for_timeout(700)
      t = await E(STATE); c = await E("[getComputedStyle(document.querySelector('#view .cdopen .cdpt.on')).color, (()=>{const w=document.querySelector('#view .cdopen .cdpt.on').getBoundingClientRect(), r=document.createRange(), t=document.querySelector('#view .cdopen .cdqt').firstChild; r.setStart(t, t.length-1); r.setEnd(t, t.length); return Math.round(w.left - r.getBoundingClientRect().right)})(), getComputedStyle(document.getElementById('cdrefp')).boxShadow]")
      chk("%d - hovering reference: the word red, no space around it, its panel framed with a halo, once laid, the solid line with two dots" % w, [t, c], t[0] == ["cdrefp"] and t[1] and t[2] == 2 and t[4] == "none" and c[0] == "rgb(200, 16, 46)" and 0 <= c[1] <= 1 and "rgba(200, 16, 46, 0.12)" in c[2])
      t2 = await E("(()=>{const o=document.querySelector('#view .cdopen').getBoundingClientRect(), p=document.getElementById('cdrefp').getBoundingClientRect(), D=document.querySelector('#view .cdd').getBoundingClientRect(), w=document.querySelector('#view .cdopen .cdpt.on').getBoundingClientRect(); return [Math.round(o.left-D.left), Math.round(w.top+w.height/2-D.top), Math.round(p.right-D.left), Math.round(p.top-D.top), Math.round(p.bottom-D.top)]})()")
      chk("%d - from the box's left edge (kept 4px inside the diagram) at the question's height, to the panel" % w, [t[3], t2], abs(t[3][0][0] - max(t2[0], 4)) <= 1 and abs(t[3][0][1] - t2[1]) <= 1 and (abs(t[3][1][0] - t2[2]) <= 1 or t2[3] - 1 <= t[3][1][1] <= t2[4] + 1))
      if SHOT: await pg.screenshot(path=SHOT + "/425 - built, reference hovered, %d.png" % w)
      await pg.mouse.move(5, 5); await pg.wait_for_timeout(300)
      t = await E(STATE); chk("%d - leaving clears it" % w, t, t[:3] == [[], False, 0])
      await pg.locator("#view .cdopen .cdpt", has_text="notice").hover(); await pg.wait_for_timeout(700)
      t = await E(STATE); chk("%d - hovering notice: the notice panel framed, the line drawn" % w, t, t[0] == ["cdnotp"] and t[1] and t[2] == 2)
      if SHOT: await pg.screenshot(path=SHOT + "/425 - built, notice hovered, %d.png" % w)
      await pg.mouse.move(5, 5); await pg.wait_for_timeout(300)
      await pg.locator("#view .cdopen .cdpt", has_text="reference").focus(); await pg.wait_for_timeout(700)
      t = await E(STATE); chk("%d - focus by keyboard does the same" % w, t, t[0] == ["cdrefp"] and t[1])
      await E("document.activeElement.blur()"); await pg.wait_for_timeout(300); t = await E(STATE); chk("%d - and leaving focus clears it" % w, t, t[:3] == [[], False, 0])
      await pg.close()
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, False); await pg.wait_for_timeout(900)
      await E("cdSet(S.deployment.supply_agreements[0], 'to_notify'); S.deployment.supply_agreements.push({form:'Other'}); cdSet(S.deployment.supply_agreements[0], 'referenced'); draw()"); await pg.wait_for_timeout(400)
      t = await E("[!!document.getElementById('cdnotp'), document.querySelectorAll('#view .cdopen .cdpt').length, [...document.querySelectorAll('#view .cdopen .cdpt')].map(x=>x.textContent)]")
      chk("%d - no Pre-existing Agreement: no notice panel, only reference underlined" % w, t, t == [False, 1, ["reference"]])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r425", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
