import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("cdAgs()[1].carriage='notified'; delete cdAgs()[1].notified_on; remember(); goId('agree')"); await pg.wait_for_timeout(600); await E("cdPick(1)"); await pg.wait_for_timeout(600)
    DOT = "(()=>{const i=document.querySelector('#view .cdopen input.cd-date'), f=i.closest('.f')||i.parentElement; return [!!f.querySelector('.rqdot'), allMissing().filter(x=>x[0]==='agree').length]})()"
    empty = await E(DOT); chk("Date of the notice empty: the amber dot, counted", empty, empty[0] and empty[1] >= 1)
    await pg.locator("#view .cdopen input.cd-date").fill("0020-12-20"); await pg.locator("#view .cdopen input.cd-date").dispatch_event("change"); await pg.wait_for_timeout(600)
    t = await E(DOT); v = await E("cdAgs()[1].notified_on"); chk("20/12/0020: kept as typed, the dot and the count unchanged from empty", [v, t], v == "0020-12-20" and t == empty)
    await pg.locator("#view .cdopen input.cd-date").fill("2026-12-20"); await pg.locator("#view .cdopen input.cd-date").dispatch_event("change"); await pg.wait_for_timeout(600)
    t = await E(DOT); chk("20/12/2026: the dot gone, one fewer to do", t, not t[0] and t[1] == empty[1] - 1)
    await E("cdClose(); cdAgs()[1].notified_on='0020-12-20'; remember(); S.at='map'; draw(); goId('agree')"); await pg.wait_for_timeout(600); await E("cdPick(1)"); await pg.wait_for_timeout(600)
    t = await E(DOT); v = await E("[cdAgs()[1].notified_on, document.querySelector('#view .cdopen input.cd-date').value]"); chk("a record saved with 0020-12-20 opens with the dot, the date kept", [v, t], v == ["0020-12-20", "0020-12-20"] and t == empty)
    await E("cdClose(); S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'0025-03-03'}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(600)
    t = await E("allMissing().filter(x=>x[0]==='dnop').map(x=>x[1])"); chk("an Operator's Date it took effect in year 25: still needed", t, any("the date it took effect" in x for x in t))
    print("errors:", errs); ok &= not errs
    print("r472", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
