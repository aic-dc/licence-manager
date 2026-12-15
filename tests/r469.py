import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r468
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await r468.open_op(pg, E)
      await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .cdklist [role=option]").last.click(); await pg.wait_for_timeout(400)
      t = await E("(()=>{const i=document.querySelector('#view .dnopen .dnagnew'); return i && [i.placeholder, document.activeElement===i]})()")
      chk("%d - choosing + Add an agreement turns the dropdown into a name field, focused" % w, t, t == ["Name of the agreement", True])
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)
      t = await E("[!!document.querySelector('#view .dnopen button.dnag'), !document.querySelector('#view .dnopen .dnagnew'), cdAgs().length, dnSel]")
      chk("%d - Escape restores the dropdown with nothing added, the box still open" % w, t, t == [True, True, 2, 0])
      await pg.locator("#view .dnopen button.dnag").click(); await pg.wait_for_timeout(300); await pg.locator("#view .dnopen .cdklist [role=option]").last.click(); await pg.wait_for_timeout(400)
      await pg.keyboard.type("Partner terms"); await pg.keyboard.press("Enter"); await pg.wait_for_timeout(500)
      t = await E("(()=>{const s=document.querySelector('#view .dnopen button.dnag .v'); return [dnSel, s && s.textContent, document.activeElement && document.activeElement.classList.contains('dnsig'), cdAgs().length, JSON.stringify(Object.keys(cdAgs()[2]).filter(k=>k!=='_id')), cdAgs()[2].form]})()")
      chk("%d - typing Partner terms and Enter: the box stays open, Partner terms chosen, focus on the date; the agreement has its name alone, at the end" % w, t, t == [0, "Partner terms", True, 3, '["form"]', "Partner terms"])
      await E("goId('agree')"); await pg.wait_for_timeout(600)
      t = await E("(()=>{const b=[...document.querySelectorAll('#view .cdbox')].at(-1); return b && [b.querySelector('.nm').textContent, !!b.querySelector('.cdst.missing'), b.querySelector('.cdst') && b.querySelector('.cdst').textContent]})()")
      chk("%d - Carrying the Licence lists Partner terms last, To do" % w, t, t == ["Partner terms", True, "To do"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r469", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
