import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
SHOT = os.environ.get("SHOT438")
LINE_TXT = "The Licence Page could not be read; keep it up to date manually until it can be."
FAIL = """(()=>{const sp=capsOf()[1].supplier; sp.its_licence_page='https://openai.example/licence'; sp.watch_page=true;
  const a=S.deployment.supply_agreements[0]; a.downstream=true; a.operators=[{name:'Lunar Logistics', has_own_licence:true, its_licence_page:'https://lunar.example/licence', watch_page:true}];
  S.partyMx=S.partyMx||{}; for (const p of ['https://openai.example/licence','https://lunar.example/licence']) S.partyMx[pageNorm(p)]={failed:true, matrix:mxNorm([{profile:'O',core:true}])};
  remember(); draw()})()"""
LINE = "(sel=>{const p=document.querySelector(sel); return p ? [p.textContent, getComputedStyle(p).color] : null})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r421.PAGE, content_type="text/html"))
    await pg.route("https://**", lambda r: r.abort())
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    await E(FAIL); await pg.wait_for_timeout(400)
    await E("S.at='map'; capSel=1; draw()"); await pg.wait_for_timeout(900)
    t = await E(LINE + "('#view .cmopen .cmmx .qh')"); chk("the Supplier's box: the line, character for character, in red", t, t == [LINE_TXT, "rgb(211, 25, 10)"])
    if SHOT: await E("document.querySelector('#view .cmopen').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/438 - built, the read line, 1440.png")
    await E("capSel=null; S.at='dnop'; dnSel=0; draw()"); await pg.wait_for_timeout(900)
    t = await E(LINE + "('#view .dnopen .cmmx .qh')"); chk("the Operator's box: the line, character for character, in red", t, t == [LINE_TXT, "rgb(211, 25, 10)"])
    t = await E("document.body.innerText.includes('filled in manually until it can be')"); chk("the old wording nowhere", t, t is False)
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r438", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
