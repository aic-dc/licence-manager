import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT456")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(700)
      await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(400)
      t = await E("[document.querySelector('#view .dnopen .dnidq .qt').textContent, [...document.querySelectorAll('#view .dnopen .dnidq .seg button')].map(b=>b.textContent), !!document.querySelector('#view .dnopen .dnname')]")
      chk("%d - the add box asks Operator (475), Identified / Unidentified as one control without Clear (474), nothing else yet" % w, t, t == ["Operator", ["Identified", "Unidentified"], False])
      await pg.locator("#view .dnopen .dnidq .seg button", has_text="Unidentified").click(); await pg.wait_for_timeout(300)
      t = await E("[document.querySelector('#view .dnopen').innerText.includes('Date it took effect'), !!document.querySelector('#view .dnopen .dnname'), !!document.querySelector('#view .dnopen .dnlicq'), [...document.querySelectorAll('#view .dnopen .cmrm button')].map(b=>b.textContent), [...document.querySelectorAll('#view .dnopen .rqdot')].map(d=>d.previousElementSibling.className)]")
      chk("%d - Unidentified: the agreement, no date, no name, no licence question, Remove these Operators, the dot at the agreement" % w, t, t[:4] == [False, False, False, ["Remove these Operators"]] and len(t[4]) == 1 and "dnag" in t[4][0] and "dnneed" in t[4][0])
      await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .cdklist [role=option]", has_text="API terms").first.click(); await pg.wait_for_timeout(300); await E("dnClose()"); await pg.wait_for_timeout(500)
      t = await E("(()=>{const b=document.querySelector('#view .dnbox'); return [b.querySelector('.dnmain>.k').textContent, b.querySelector('.cdst').textContent, (b.querySelector('.dnmain>.nm')||{}).textContent||null, [...b.querySelectorAll('.dndl')].map(x=>x.textContent), !!b.querySelector('.dnspine'), document.querySelectorAll('#view svg.cdlinks path.dnl').length, [...document.querySelectorAll('#view .dnnode')].map(n=>n.getAttribute('aria-label'))]})()")
      chk("%d - closed: UNIDENTIFIED OPERATORS, Done, named by its agreement, no deal lines (488), no Matrix, no node (492)" % w, t, t[:5] == ["Unidentified Operators", "Done", "API terms", [], False] and t[6] == [])
      if SHOT: await pg.screenshot(path=SHOT + "/456 - built, unidentified Operators, %d.png" % w, full_page=True)
      await E("ensureP('O').downstream=true; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("[dn74Why('O'), mxSrc('O','downstream').length, cdAgs()[1].carriage]"); chk("%d - Openness required downstream: the position open, no card names the box" % w, t, t[:2] == [None, 0])
      await E("cdAgs()[0].carriage='to_notify'; dnList()[0].deals=[{agreement:agId(cdAgs()[1])}]; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("dn74Why('O')"); chk("%d - a Pre-existing agreement with only an unidentified box under it does not close the position" % w, t, t is None)
      await E("delete S.decl.entries.profiles.O.downstream; cdAgs()[0].carriage='referenced'; dnList()[0].deals=[{agreement:agId(cdAgs()[0])}]; remember(); draw()"); await pg.wait_for_timeout(300)
      await E("dnPick(0)"); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .dnidq .seg button", has_text="Identified").first.click(); await pg.wait_for_timeout(400)
      t = await E("[!!document.querySelector('#view .dnopen .dnname'), document.querySelector('#view .dnopen button.dnag .v').textContent, [...document.querySelectorAll('#view .dnopen .rqdot')].map(d=>d.previousElementSibling.className).some(c=>/dnname/.test(c))]")
      chk("%d - switched to Identified: API terms kept, the name asked" % w, t, t == [True, "API terms", True])
      await pg.locator("#view .dnopen .dnidq .seg button", has_text="Unidentified").click(); await pg.wait_for_timeout(300); await E("dnClose(); S.stView={dnop:'list'}; draw()"); await pg.wait_for_timeout(400)
      t = await E("[...document.querySelectorAll('#view .stlist tbody tr')].map(r=>[...r.children].map(c=>c.textContent))")
      chk("%d - the List: Unidentified in its row, the rest empty" % w, t, t == [["Unidentified", "API terms", "", "", "", "", ""]])
      if SHOT: await pg.screenshot(path=SHOT + "/456 - built, the List, %d.png" % w, full_page=True)
      await E("S.deployment.downstream_operators=[]; remember(); draw()"); await pg.wait_for_timeout(200)
      await E("stDrop('dnop', new File(['Operator,Agreement\\nUnidentified,API terms\\n'], 'ops.csv', {type:'text/csv'}))"); await pg.wait_for_timeout(600)
      t = await E("JSON.stringify(dnList().map(o=>[o.unidentified, (o.deals||[]).map(d=>cdName(...dnAg(d.agreement)))]))"); chk("%d - a dropped row Unidentified · API terms makes such a box" % w, t, t == '[[true,["API terms"]]]')
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r456", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
