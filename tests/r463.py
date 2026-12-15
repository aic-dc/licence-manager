import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425, r461
PT = "(sel=>{const e=document.querySelector(sel); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+Math.min(r.width/2, 40), r.top+Math.min(r.height/2, 14)]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("cdSet(cdAgs()[0], undefined); remember(); S.at='ident'; draw(); goId('agree')"); await pg.wait_for_timeout(700)
      t = [await E(r461.PAN), await E("cdAgs().map(a=>a.carriage||null)")]
      chk("%d - arriving with an agreement not yet carrying the reference, a Pre-existing one not yet notified: both panels collapsed" % w, t, t[0] == ["shut", "shut"] and None in t[1] and "to_notify" in t[1])
      await E("cdPick(0)"); await pg.wait_for_timeout(500); await pg.locator("#view .cdopen .cdq").first.locator(".seg button", has_text="no").click(); await pg.wait_for_timeout(500)
      t = [await E(r461.PAN), await E("cdAgs()[0].carriage")]; chk("%d - answering no to Does it carry the reference?: both still collapsed" % w, t, t == [["shut", "shut"], "to_notify"])
      x, y = await E(r461.WORD + "('reference')"); await pg.mouse.move(x, y); await pg.wait_for_timeout(900)
      t = await E(r461.PAN); chk("%d - hovering reference opens the reference panel" % w, t, t == ["open", "shut"])
      await pg.mouse.move(2, 2); await pg.wait_for_timeout(300)
      x, y = await E(PT + "('#view .cdframe')"); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = [await E(r461.PAN), await E("cdSel")]; chk("%d - a click outside closes it, the box stays open" % w, t, t == [["shut", "shut"], 0])
      await E("cdClose(); goId('map')"); await pg.wait_for_timeout(500); await E("goId('agree')"); await pg.wait_for_timeout(600)
      t = await E(r461.PAN); chk("%d - back at the step: collapsed" % w, t, t == ["shut", "shut"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r463", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
