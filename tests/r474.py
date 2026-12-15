import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT474")
CTL = """(() => { const q = document.querySelector('#view .dnopen .dnidq'), s = q.querySelector('.seg'), bs = [...s.querySelectorAll('button:not(.segclr)')], d = document.querySelector('#view .dnopen .dnagdd') || document.querySelector('#view .dnopen .dnname');
  return {w: Math.round(s.getBoundingClientRect().width), dd: Math.round(d.getBoundingClientRect().width), halves: bs.map(b => Math.round(b.getBoundingClientRect().width)), tops: bs.map(b => Math.round(b.getBoundingClientRect().top)), lines: bs.map(b => Math.round(b.getBoundingClientRect().height / parseFloat(getComputedStyle(b).lineHeight || 20))), wrap: bs.some(b => b.scrollWidth > b.clientWidth + 1 || b.getClientRects().length > 1), clear: !!q.querySelector('.segclr'), labels: bs.map(b => b.textContent)}; })()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
      await E("S.deployment.downstream_operators=[{name:'Tęczowe Krasnale', deals:[{agreement:agId(cdAgs()[1]), signed_on:'2026-12-17'}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(500)
      await E("dnPick(0)"); await pg.wait_for_timeout(600); await E("document.querySelector('#view .dnopen').scrollIntoView({block:'start'})")
      t = await E(CTL)
      chk("%d: the control as wide as the agreement's dropdown, two equal halves on one line, no Clear" % w, t, abs(t["w"] - t["dd"]) <= 1 and abs(t["halves"][0] - t["halves"][1]) <= 1 and t["tops"][0] == t["tops"][1] and not t["wrap"] and not t["clear"] and t["labels"] == ["Identified", "Unidentified"])
      if SHOT: await pg.screenshot(path=SHOT + "/474 - built, %d.png" % w)
      if w == 1440:
        await pg.locator("#view .dnopen .dnidq .seg button", has_text="Unidentified").click(); await pg.wait_for_timeout(500)
        await pg.locator("#view .dnopen .dnidq .seg button", has_text="Identified").first.click(); await pg.wait_for_timeout(500)
        t = await E("dnList()[0].deals.map(d => d.agreement === agId(cdAgs()[1]))")
        chk("switching halves keeps the agreements", t, t == [True])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r474", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
