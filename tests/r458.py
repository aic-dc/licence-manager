import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT458")
BANDS = "(()=>{const out=[]; [...document.querySelectorAll('#steps>li')].forEach(li=>{if (li.classList.contains('grp')) out.push([li.textContent, []]); else { const b=li.querySelector('button[data-step]'); if (b && out.length) out[out.length-1][1].push(b.dataset.step); }}); return out})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(700)
      t = await E("[steps().map(s=>s.id).filter(i=>['choose','pubpage','agree','map','dnop'].includes(i)), groupOf('agree'), groupOf('map'), groupOf('dnop'), groupOf('pubpage')]")
      chk("%d - the order: Profiles, Licence Page, Carrying the Licence, Component Map, Downstream Operators; the step in the Licence band" % w, t, t == [["choose", "pubpage", "agree", "map", "dnop"], "Licence", "Value Chain", "Value Chain", "Licence"])
      if w == 1440:
        t = await E(BANDS); d = dict((k.strip().lower(), v) for k, v in t)
        chk("%d - the bar: the Licence band ends with it, the Value Chain has two" % w, t, d.get("licence", [])[-1:] == ["agree"] and d.get("value chain") == ["map", "dnop"])
      if SHOT: await E("window.scrollTo(0,0)"); await pg.screenshot(path=SHOT + "/458 - built, the bar, %d.png" % w)
      await E("goId('pubpage')"); await pg.wait_for_timeout(500)
      at0 = await E("S.at"); t0 = await E("document.querySelector('#view .nav button.n').title"); await pg.locator("#view .nav button.n").click(); await E("(async a=>{for (let i=0;i<50&&S.at===a;i++) await new Promise(r=>setTimeout(r,100))})", at0); await pg.wait_for_timeout(300); t = [t0, await E("S.at")]; chk("%d - next from Licence Page opens Carrying the Licence" % w, t, t == ["Carrying the Licence", "agree"])
      at0 = await E("S.at"); t0 = await E("document.querySelector('#view .nav button.n').title"); await pg.locator("#view .nav button.n").click(); await E("(async a=>{for (let i=0;i<50&&S.at===a;i++) await new Promise(r=>setTimeout(r,100))})", at0); await pg.wait_for_timeout(300); t = [t0, await E("S.at")]; chk("%d - next from it opens Component Map" % w, t, t == ["Component Map", "map"])
      at0 = await E("S.at"); t0 = await E("document.querySelector('#view .nav button.b').title"); await pg.locator("#view .nav button.b").click(); await E("(async a=>{for (let i=0;i<50&&S.at===a;i++) await new Promise(r=>setTimeout(r,100))})", at0); await pg.wait_for_timeout(300); t = [t0, await E("S.at")]; chk("%d - back from Component Map returns to it" % w, t, t == ["Carrying the Licence", "agree"])
      await E("S.deployment.downstream_operators=[{name:'Orbit Apps', has_own_licence:false, deals:[{agreement:agId(cdAgs()[1]), signed_on:'2024-06-12'}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(600)
      await E("dnPick(0)"); await pg.wait_for_timeout(600); await pg.locator("#view .dnoprow .agpage").first.click(); await pg.wait_for_timeout(800)
      t = await E("[S.at, cdSel, (document.querySelector('#view .cdopen .cd-form')||{}).value]"); chk("%d - an agreement page beside the open Operator (492, in place of the node) still lands on its agreement" % w, t, t == ["agree", 1, "Reseller agreement 2024"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r458", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
