# two Pre-existing Agreements; the red panels never over the Deployment: with an agreement open they stand level with its top, but no higher than 28px under the Deployment's frame
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT494")
GEO = """(()=>{const R=s=>{const e=document.querySelector(s); return e&&e.getBoundingClientRect()}, p=R('#cdrefp'), n=R('#cdnotp'), fr=R('#view .cdframe'), dv=R('#view .cddv'), o=R('#view .cdopen'), hit=(a,b)=>a.left<b.right&&a.right>b.left&&a.top<b.bottom&&a.bottom>b.top;
  return {gap: Math.round(p.top-fr.bottom), clear: [p,n].every(x=>!hit(x,fr)&&!hit(x,dv)), dRef: o ? Math.round(p.top-o.top) : null, top: Math.round(p.top - document.querySelector('#view .cdd').getBoundingClientRect().top)}})()"""
async def hover(pg, E, word):
  x, y = await E("(w=>{const e=[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent===w); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})", word)
  await pg.mouse.move(x, y); await pg.wait_for_timeout(1000)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 1100, 900, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("cdAgs().forEach(a=>{a.carriage='to_notify'; delete a.notice_given_on}); remember(); goId('agree')"); await pg.wait_for_timeout(600); await E("cdClose(); cdPanSet(null)"); await pg.wait_for_timeout(900)
      two = await E("getComputedStyle(document.querySelector('#view .cdd')).gridTemplateColumns.trim().split(/\\s+/).length >= 2")
      if w == 420:
        before = await E(GEO); await E("cdPick(0)"); await pg.wait_for_timeout(900); t = await E(GEO)
        chk("420 - one column: the panels stand above the open box as before (494.3)", [two, t["clear"]], not two and t["clear"])
        if SHOT: await E("document.querySelector('#view .cdopen').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/494 - built, the first open, 420.png")
        await pg.close(); continue
      before = await E(GEO)
      await E("cdPick(0)"); await pg.wait_for_timeout(900)
      for state in ("collapsed", "reference hovered", "notice hovered"):
        if state != "collapsed": await hover(pg, E, state.split()[0])
        t = await E(GEO)
        chk("%d - the first agreement open, %s: both panels wholly below the Deployment's frame and the Deliverable, the first 28px under the frame" % (w, state), t, two and t["clear"] and abs(t["gap"] - 28) <= 2)
        if SHOT and w == 1440: await E("document.querySelector('#view .cdd').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/494 - built, the first open, %s, 1440.png" % state)
      await pg.mouse.move(2, 2); await E("cdPanSet(null)"); await pg.wait_for_timeout(300)
      await E("cdPick(1)"); await pg.wait_for_timeout(900); t = await E(GEO)
      chk("%d - the second agreement open: the first panel level with its top (464), or, where its top is higher than that allows, 28px under the frame (494; 512 puts it in the first row)" % w, t, t["clear"] and (abs(t["dRef"]) <= 2 or abs(t["gap"] - 28) <= 2))
      await E("cdClose()"); await pg.wait_for_timeout(900); t = await E(GEO)
      chk("%d - closed: the panels back in their place" % w, [before["top"], t["top"]], abs(before["top"] - t["top"]) <= 2)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r494", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
