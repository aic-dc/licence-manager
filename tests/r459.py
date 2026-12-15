import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT459")
LEAD = "Carrying and Pre-existing Agreements under which the Deliverable is supplied to the Recipients."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(500); await E("goId('agree')"); await pg.wait_for_timeout(600)
      t = await E("(()=>{const l=document.querySelector('#view .lead'); return [document.querySelector('#view .kicker').textContent, [...l.childNodes].map(n=>n.nodeType===3 ? n.nodeValue : n.firstChild.nodeValue).join(''), [...l.querySelectorAll('.term')].map(x=>[x.firstChild.nodeValue, x.dataset.term]), (document.querySelector('#steps button[data-step=agree]')||{}).title || null]})()")
      chk("%d - the kicker, the lead character for character with its four term cards, the bar's label" % w, t, t[0] == "Carrying the Licence" and t[1] == LEAD and t[2] == [["Carrying and", "Carrying Agreement"], ["Pre-existing Agreements", "Pre-existing Agreement"], ["Deliverable", "Deliverable"], ["Recipients", "Recipients"]] and (w == 420 or t[3] == "Carrying the Licence"))
      await pg.locator("#view .lead .term[data-term='Carrying Agreement']").hover(); await pg.wait_for_timeout(300)
      t = await E("document.querySelector('#view .lead .term[data-term=\"Carrying Agreement\"] .termcard').textContent"); chk("%d - the Carrying Agreement card" % w, t, t.startswith("A Carrying Agreement") and "UT.2.26" in t)
      if SHOT: await E("window.scrollTo(0,0)"); await pg.screenshot(path=SHOT + "/459 - built, %d.png" % w)
      for frm in ("pubpage", "map"):
        await E("goId('%s')" % frm); await pg.wait_for_timeout(500); t = await E("[...document.querySelectorAll('#view .nav a, #view .nav button')].map(x=>x.textContent.trim()).filter(Boolean)")
        chk("%d - the foot's link from %s reads Carrying the Licence" % (w, frm), t, any(x.endswith("Carrying the Licence") for x in t))
      for st in ("agree", "pubpage", "map", "dnop"):
        await E("goId('%s')" % st); await pg.wait_for_timeout(400); t = await E("document.body.innerText.includes('Agreements with Recipients')"); chk("%d - no visible Agreements with Recipients on %s" % (w, st), t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r459", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
