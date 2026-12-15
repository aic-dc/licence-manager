import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT461")
PAN = "(()=>['cdrefp','cdnotp'].map(id=>{const p=document.getElementById(id); return p ? (p.classList.contains('on') ? 'open' : 'shut') : null}))()"
WORD = "(w=>{const e=[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent===w); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})"
# the comet's line: drawn, and its end on the open panel's edge
LINE = """(id=>{const s=document.querySelector('#view .cdd>svg.cdptr'), ps=s?[...s.querySelectorAll('.ptr')]:[]; const pn=document.getElementById(id).getBoundingClientRect(), S=s?s.getBoundingClientRect():null;
  const ln=ps.find(p=>p.tagName==='path'||p.tagName==='polyline'||p.tagName==='line'); if(!ln) return [ps.length, null]; const n=ln.getTotalLength(), q=ln.getPointAtLength(n), x=q.x+S.left, y=q.y+S.top;
  const onEdge = (Math.abs(x-pn.left)<=3 || Math.abs(x-pn.right)<=3 || Math.abs(y-pn.top)<=3 || Math.abs(y-pn.bottom)<=3) && x>=pn.left-3 && x<=pn.right+3 && y>=pn.top-3 && y<=pn.bottom+3; return [ps.length, onEdge]})"""
LQ = """(()=>{const l=document.querySelector('#view .cdopen .lq'), L=l.closest('label').getBoundingClientRect(), rg=document.createRange(); rg.selectNodeContents(l); const lines=[...rg.getClientRects()]; const tops=[...new Set(lines.map(r=>Math.round(r.top)))];
  const firsts=tops.map(t=>Math.min(...lines.filter(r=>Math.round(r.top)===t).map(r=>r.left))); return [l.textContent, [...l.querySelectorAll('.term')].map(x=>x.dataset.term), getComputedStyle(l).display, tops.length, firsts.map(x=>Math.round(x-L.left))]})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("ensureP('A').core=true; remember(); goId('agree')"); await pg.wait_for_timeout(600)
      await E("cdPick(1)"); await pg.wait_for_timeout(500); await E("cdPanSet('cdnotp')"); await pg.wait_for_timeout(400)
      t = await E(PAN); chk("%d - the notice panel open, the reference panel collapsed" % w, t, t == ["shut", "open"])
      x, y = await E(WORD + "('reference')"); await pg.mouse.move(x, y); await pg.wait_for_timeout(900)
      t = [await E(PAN), await E(LINE + "('cdrefp')"), await E("document.getElementById('cdrefp').classList.contains('cdlit')"), await E("cdSel")]
      chk("%d - hovering reference: its panel opens, notice collapses, the comet's line ends on the open panel's edge, the frame at arrival, the box still open" % w, t, t[0] == ["open", "shut"] and t[1][0] > 0 and t[1][1] is True and t[2] is True and t[3] == 1)
      if SHOT: await pg.screenshot(path=SHOT + "/461 - built, reference hovered, %d.png" % w)
      await pg.mouse.move(2, 2); await pg.wait_for_timeout(400)
      t = [await E(PAN), await E("document.querySelectorAll('#view svg.cdptr .ptr').length"), await E("document.getElementById('cdrefp').classList.contains('cdlit')")]
      chk("%d - leaving: no line, no frame, the reference panel stays open" % w, t, t == [["open", "shut"], 0, False])
      x, y = await E(WORD + "('notice')"); await pg.mouse.move(x, y); await pg.wait_for_timeout(900)
      t = [await E(PAN), await E(LINE + "('cdnotp')")]; chk("%d - hovering notice swaps them, the line to the notice panel" % w, t, t[0] == ["shut", "open"] and t[1][1] is True)
      if SHOT: await pg.screenshot(path=SHOT + "/461 - built, notice hovered, %d.png" % w)
      await pg.mouse.move(2, 2); await pg.wait_for_timeout(400)
      await E("[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent==='reference').click()"); await pg.wait_for_timeout(900)
      t = [await E(PAN), await E("cdSel")]; chk("%d - a tap on reference (no hover) does the same" % w, t, t == [["open", "shut"], 1])
      await E("[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent==='notice').focus()"); await pg.wait_for_timeout(900)
      t = [await E(PAN), await E("document.activeElement.matches('#view .cdopen .cdpt') && document.activeElement.textContent")]; chk("%d - keyboard focus on notice opens its panel, the focus kept on the word" % w, t, t == [["shut", "open"], "notice"])
      await pg.keyboard.press("Tab"); await pg.wait_for_timeout(300); t = await E(PAN); chk("%d - focus moving on keeps the panel open" % w, t, t == ["shut", "open"])
      t = await E(LQ)
      chk("%d - the Access question one sentence, Open Envelope plain text within it (465), every line starting at the label's left edge" % w, t, t[0] == "Does this agreement set the terms of uptake within the Open Envelope?" and t[1] == [] and t[2] in ("inline", "block") and all(abs(f) <= 1 for f in t[4]) and (w == 1440 or t[3] > 1))
      if SHOT: await E("document.querySelector('#view .cdopen .lq').scrollIntoView({block:'center'})"); await pg.screenshot(path=SHOT + "/461 - built, the Access question, %d.png" % w)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r461", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
