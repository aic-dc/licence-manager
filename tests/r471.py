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
    await E("cdAgs()[1].carriage='notified'; cdAgs()[1].notified_on='2026-12-20'; remember(); goId('agree')"); await pg.wait_for_timeout(600)
    t = await E("(()=>{const c=document.querySelector('#view .cdbox[data-i=\"1\"] .cdchip'); return c && [c.textContent, c.className, !!c.querySelector('.ic')]})()")
    chk("a Pre-existing Agreement notified on 20 December 2026: the chip reads Notified, no date, no icon (511)", t, t == ["Notified", "cdchip nt", False])
    await E("S.stView={agree:'list'}; draw()"); await pg.wait_for_timeout(400)
    t = await E("document.querySelector('#view .cmlist').innerText.includes('20 December 2026')"); chk("the List still shows the date", t, t)
    print("errors:", errs); ok &= not errs
    print("r471", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
