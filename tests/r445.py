import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT445")
# what a point at each element's middle hits: the veil, the open box, or the element itself
HIT = """(arg)=>{const sels=arg.s||arg, still=!!arg.still; const v=document.querySelector('#view .cdw>.cdveil'); return sels.map(s=>{const e=document.querySelector(s); if(!e) return [s, null]; if (!still) e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(), t=document.elementFromPoint(r.left+Math.min(r.width/2, 40), r.top+Math.min(r.height/2, 14)); return [s, !t ? null : t===v ? 'veil' : t.closest('.cdopen, .cdraise') ? 'open' : e.contains(t) || t.contains(e) ? 'self' : t.className]})}"""
PT = "(sel=>{const e=document.querySelector(sel); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+Math.min(r.width/2, 40), r.top+Math.min(r.height/2, 14)]})(%s)"
GAP = "(()=>{const c=document.querySelector('#view .cdcol'), l=document.querySelector('#view .cdframe'), o=document.querySelector('#view .cdopen, #view .cdraise'); o.scrollIntoView({block:'center'}); const C=c.getBoundingClientRect(), L=l.getBoundingClientRect(), O=o.getBoundingClientRect(); if (C.left > L.right + 20 && O.left > L.right + 20) return [(L.right + Math.min(C.left, O.left)) / 2, O.top + 10]; const d=document.querySelector('#view .cdd'); d.scrollIntoView({block:'start'}); scrollBy(0, -120); const D=d.getBoundingClientRect(); return [D.left + 6, D.top + 6]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True); await pg.wait_for_timeout(900); await E("cdPanSet(null)"); await pg.wait_for_timeout(200)
      # Carrying the Licence
      W = "%d - Carrying the Licence" % w
      under = ["#view .cdframe", '#view .cdbox[data-i="0"]', "#cdrefp", "#cdnotp"]; above = ["#view .lead", "#view .stladdrow .cdadd", "#view .nav .cdfoot"] + (["#steps button[aria-current=step]"] if w == 1440 else [])
      t = await E(HIT, under + above + ["#view .cdopen"])
      chk(W + ": one box open - the diagram and the collapsed panels under the veil (470); the lead, the bar, the add box under the diagram (507) and the foot not, the open box above it", t, [x[1] for x in t] == ["veil"] * len(under) + ["self"] * len(above) + ["open"])
      if SHOT: await E("document.querySelector('#view .cdopen').scrollIntoView({block:'center'})"); await pg.screenshot(path=SHOT + "/445 - built, Carrying the Licence, %d.png" % w)
      for what, xy in (("on the veil over the frame", PT % "'#view .cdframe'"), ("on an empty spot", GAP), ("on another branch's box", PT % "'#view .cdbox[data-i=\"0\"]'")):
        await E("cdPick(1)"); await pg.wait_for_timeout(500); x, y = await E(xy); await pg.mouse.click(x, y); await pg.wait_for_timeout(500)
        t = await E("[cdSel, document.querySelectorAll('#view .cdopen').length, !!document.querySelector('#view .cdw>.cdveil'), S.at]")
        chk(W + ": a click %s closes it and opens nothing else" % what, t, t == [None, 0, False, "agree"])
      await E("cdPick(1)"); await pg.wait_for_timeout(500); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
      t = await E("[cdSel, !!document.querySelector('#view .cdw>.cdveil'), document.activeElement.closest('.cdbox') && document.activeElement.closest('.cdbox').dataset.i]")
      chk(W + ": Escape closes it, focus back on its box", t, t == [None, False, "1"])
      await E("cdPick(1)"); await pg.wait_for_timeout(500); await pg.locator("#view .cdopen .cd-dealing").fill("Moon Box to wholesalers"); x, y = await E(PT % "'#view .cdframe'"); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = await E("[cdSel, S.deployment.supply_agreements[1].dealing]"); chk(W + ": what was typed before closing is kept", t, t == [None, "Moon Box to wholesalers"])
      await E("cdPick(1)"); await pg.wait_for_timeout(500); await pg.locator("#view .cdopen .cdpt", has_text="reference").hover(); await pg.wait_for_timeout(700)
      t = [[x, await E("(id=>{const p=document.getElementById(id); return getComputedStyle(p).zIndex + (p.classList.contains('cdlit') ? ' lit' : '')})('%s')" % x)] for x in ("cdrefp", "cdnotp")] + [await E("!!document.querySelector('#view svg.cdptr .pl')")]
      chk(W + ": hovering reference opens and lifts its panel above the veil, the line drawn above it; the other panel collapsed beside it, under the veil: only the open panel rises (470)", t, t[0][1] == "6 lit" and t[1][1] != "6" and t[2])
      if SHOT: await pg.screenshot(path=SHOT + "/445 - built, Carrying the Licence, reference hovered, %d.png" % w)
      await pg.mouse.move(2, 2); await pg.wait_for_timeout(200); t = await E(HIT, ["#cdrefp"]); chk(W + ": the hover ended, the panel stays open above the veil (461.2)", t, t[0][1] == "self")
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
      # Downstream Operators
      W = "%d - Downstream Operators" % w
      await E("cdPanSet(null); S.buildOn=true; const g=cdAgs(); S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(g[0]), signed_on:'2025-03-03'}]}, {name:'Orbit Apps', has_own_licence:false, deals:[{agreement:agId(g[0]), signed_on:'2025-04-01'}]}]; remember(); gateMoved(); cdSel=null; goId('dnop')"); await pg.wait_for_timeout(700)
      t = await E("[S.at, !!document.querySelector('#view .cdw>.cdveil'), document.querySelectorAll('#view .dnbox').length]"); chk(W + ": two Operators, nothing open, no veil", t, t == ["dnop", False, 2])
      await pg.locator('#view .dnbox[data-k="0"]').click(); await pg.wait_for_timeout(400)
      t = await E(HIT, ["#view .cdframe", '#view .dnbox[data-k="1"]', "#view .lead", "#view .nav"] + ["#view .dnopen .dnname"])
      chk(W + ": an Operator open - the frame and the other Operator under the veil, the lead and the foot not, the open Operator above it", t, [x[1] for x in t] == ["veil", "veil", "self", "self", "open"])
      if SHOT: await E("document.querySelector('#view .dnopen').scrollIntoView({block:'center'})"); await pg.screenshot(path=SHOT + "/445 - built, Downstream Operators, %d.png" % w)
      await pg.locator("#view .dnopen .dnname").fill("Lunar Logistics GmbH"); x, y = await E(PT % "'#view .dnbox[data-k=\"1\"]'"); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = await E("[dnSel, document.querySelectorAll('#view .dnopen').length, !!document.querySelector('#view .cdw>.cdveil'), dnList()[0].name]")
      chk(W + ": a click on the other Operator closes it, opens nothing, keeps the name typed", t, t == [None, 0, False, "Lunar Logistics GmbH"])
      await pg.locator('#view .dnbox[data-k="0"]').click(); await pg.wait_for_timeout(400); x, y = await E(GAP); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = await E("[dnSel, !!document.querySelector('#view .cdw>.cdveil')]"); chk(W + ": a click on an empty spot closes it", t, t == [None, False])
      await pg.locator('#view .dnbox[data-k="0"]').click(); await pg.wait_for_timeout(400); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
      t = await E("[dnSel, !!document.querySelector('#view .cdw>.cdveil'), document.activeElement.matches('.dnbox[data-k=\"0\"]')]")
      chk(W + ": Escape closes it, focus back on the Operator's box", t, t == [None, False, True])
      await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(400); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
      t = await E("[dnSel, dnList().length]"); chk(W + ": a new Operator left unnamed goes on closing", t, t == [None, 2])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r445", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
