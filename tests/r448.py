import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT448")
# each panel: open or shut, its glyph, whether its text shows
PAN = "(()=>['cdrefp','cdnotp'].map(id=>{const p=document.getElementById(id); if(!p) return null; return [id, p.classList.contains('on') ? 'open' : 'shut', getComputedStyle(p.querySelector('.hd .pm'), '::before').content, !!p.querySelector('.reftxt').getClientRects().length, p.querySelector('.hd').getAttribute('aria-expanded')]}))()"
ST = lambda pan: [x[1] if x else None for x in pan]
HITP = "(id=>{const e=document.getElementById(id); const r=e.getBoundingClientRect(), t=document.elementFromPoint(r.left+r.width/2, r.top+Math.min(r.height/2, 30)); return !!t && e.contains(t)})"
PT = "(sel=>{const e=document.querySelector(sel); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+Math.min(r.width/2, 40), r.top+Math.min(r.height/2, 14)]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("navigator.clipboard.writeText=async x=>{window._copied=x}; const g=cdAgs(); cdSet(g[1], 'notified'); g[1].notified_on='2026-12-10'; cdSel=null; remember(); S.at='ident'; draw(); goId('agree')"); await pg.wait_for_timeout(700)
      t = await E(PAN); chk("%d - arriving with the reference carried and notice given: both panels collapsed, + before the title, no text, no Show the text" % w, t, ST(t) == ["shut", "shut"] and all(x[2] == '"+"' and not x[3] and x[4] == "false" for x in t) and not await E("/Show the text|Hide the text/.test(document.body.innerText)"))
      if SHOT: await E("document.querySelector('#view .cdpanels').scrollIntoView({block:'center'})"); await pg.screenshot(path=SHOT + "/448 - built, both collapsed, %d.png" % w)
      await E("cdSet(cdAgs()[0], undefined); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E(PAN); chk("%d - an agreement's reference question left unanswered: the reference panel opens, with –" % w, t, ST(t) == ["open", "shut"] and t[0][2] == '"–"' and t[0][3] and t[0][4] == "true")
      if SHOT: await E("document.querySelector('#view .cdpanels').scrollIntoView({block:'center'})"); await pg.screenshot(path=SHOT + "/448 - built, the reference needed, %d.png" % w)
      await E("cdPick(0)"); await pg.wait_for_timeout(500); await pg.locator("#view .cdopen .cdq").first.locator(".seg button", has_text="no").click(); await pg.wait_for_timeout(400)
      t = await E(PAN); chk("%d - answered no: notice is now needed for the open agreement, the notice panel opens and the reference panel closes" % w, t, ST(t) == ["shut", "open"])
      await E("document.querySelector('#cdrefp .hd').scrollIntoView({block:'center'})"); await pg.locator("#cdrefp .hd .t").click(); await pg.wait_for_timeout(300)
      t = await E(PAN); chk("%d - opening the reference panel by its title closes the notice panel" % w, t, ST(t) == ["open", "shut"])
      t = [await E(HITP + "('cdrefp')"), await E("cdSel")]; chk("%d - with the box open the panel stands above the veil" % w, t, t == [True, 0])
      x, y = await E(PT + "(" + "'#view .cdframe'" + ")"); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = [ST(await E(PAN)), await E("cdSel")]; chk("%d - a click outside closes the panel and does nothing else: the box stays open" % w, t, t == [["shut", "shut"], 0])
      await E("cdClose()"); await pg.wait_for_timeout(500)
      await E("document.querySelector('#cdrefp .hd').scrollIntoView({block:'center'})"); await pg.locator("#cdrefp .hd .t").click(); await pg.wait_for_timeout(300)
      x, y = await E(PT + "(" + "'#view .cdbox[data-i=\"1\"]'" + ")"); await pg.mouse.click(x, y); await pg.wait_for_timeout(400)
      t = [ST(await E(PAN)), await E("cdSel"), await E("!!document.querySelector('#view .cdw>.cdveil')")]; chk("%d - no box open: a click on an agreement's box closes the panel and opens nothing" % w, t, t == [["shut", "shut"], None, False])
      await E("draw()"); await pg.wait_for_timeout(200); await E("cdPick(1)"); await pg.wait_for_timeout(500); await E("cdClose()"); await pg.wait_for_timeout(500)
      t = await E(PAN); chk("%d - a needed panel closed stays closed through redrawing and opening a box, no answer changed" % w, t, ST(t) == ["shut", "shut"])
      await E("cdPick(1)"); await pg.wait_for_timeout(500); await pg.locator("#view .cdopen .cdpt", has_text="notice").click(); await pg.wait_for_timeout(700)
      t = [ST(await E(PAN)), await E(HITP + "('cdnotp')"), await E("cdSel")]; chk("%d - a click on notice in the open box opens the notice panel above the veil" % w, t, t == [["shut", "open"], True, 1])
      if SHOT: await pg.screenshot(path=SHOT + "/448 - built, notice opened from its word, %d.png" % w)
      await pg.locator("#cdnotp .refcopy").click(); await pg.wait_for_timeout(300)
      t = [ST(await E(PAN)), await E("cdSel"), (await E("window._copied") or "")[:20]]; chk("%d - Copy there keeps the panel and the box open" % w, t, t == [["shut", "open"], 1, "To [Recipient]: Cere"])
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300); t = [ST(await E(PAN)), await E("cdSel")]; chk("%d - Escape closes the panel first" % w, t, t == [["shut", "shut"], 1])
      await E("cdClose(); cdSet(cdAgs()[1], 'to_notify'); remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E(PAN); chk("%d - an answer changes: the needed panel opens again" % w, t, ST(t) == ["shut", "open"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r448", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
