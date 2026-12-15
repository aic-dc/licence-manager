import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT446")
REF = "Suggested reference to copy into each agreement"; NOT = "Suggested notice to each party to a Pre-existing Agreement"
TT = "(id=>{const p=document.getElementById(id); return [p.querySelector('.hd .t').textContent, p.querySelector('.hd .t').innerText, p.getAttribute('aria-label'), p.querySelector('.hd .cl').textContent]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r425.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True); await E("cdSel=null; draw()"); await pg.wait_for_timeout(900)
    t = await E(TT + "('cdrefp')"); chk("the UT.0.4 panel's title, character for character, in the panel's capitals, its aria-label the same", t, t == [REF, REF.upper(), REF, "UT.0.4"])
    t = await E(TT + "('cdnotp')"); chk("the UT.0.5 panel's title likewise", t, t == [NOT, NOT.upper(), NOT, "UT.0.5"])
    await E("cdPick(1)"); await pg.wait_for_timeout(600)
    t = await E("[...document.querySelectorAll('#view .cdopen .cdpt')].map(x=>[x.textContent, document.getElementById(x.getAttribute('aria-describedby')).getAttribute('aria-label')])")
    chk("reference and notice in the open box describe themselves by the new titles", t, t == [["reference", REF], ["notice", NOT]])
    t = await E("/The reference to copy into each agreement|The notice to each party to a Pre-existing Agreement/.test(document.body.innerText + [...document.querySelectorAll('[aria-label]')].map(x=>x.getAttribute('aria-label')).join(' '))"); chk("no old title shown or named", t, t is False)
    if SHOT: await E("cdSel=null; draw(); document.querySelector('#cdrefp').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(400); await pg.locator("#view .cdpanels").screenshot(path=SHOT + "/446 - built, both panels, 1440.png")
    print("errors:", errs); ok &= not errs
    print("r446", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
