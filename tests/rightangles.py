import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOTRA")
SEGS = """(()=>{const pl=document.querySelector('#view svg.cdlinks .pl'); if (!pl) return null; const d=pl.getAttribute('d').replace('M','').split(' L').map(p=>p.split(' ').map(Number)); const bad=[]; for (let i=1;i<d.length;i++){ const [a,b]=[d[i-1],d[i]]; if (Math.abs(a[0]-b[0])>.01 && Math.abs(a[1]-b[1])>.01) bad.push([a,b]); } return [d.length, bad]})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 1100):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True); await pg.wait_for_timeout(900)
      for word, panel in (("notice", "cdnotp"), ("reference", "cdrefp")):
        await pg.locator("#view .cdopen .cdpt", has_text=word).hover(); await pg.wait_for_timeout(350)
        t = await E(SEGS); g = await E("(()=>{const w=document.querySelector('#view .cdopen .cdpt.on').getBoundingClientRect(), p=document.getElementById('%s').getBoundingClientRect(); return [Math.round(w.top+w.height/2), Math.round(p.top+18), Math.round(p.bottom-18)]})()" % panel)
        chk("%d - hovering %s: the dotted line runs only across and down, no slant (points, slanted segments; the word's height against the panel's reach)" % (w, word), [t, g], t and t[1] == [] and (t[0] == 2) == (g[1] <= g[0] <= g[2]))
        if SHOT: await pg.screenshot(path=SHOT + "/rightangles - built, %s hovered, %d.png" % (word, w))
        await pg.mouse.move(5, 5); await pg.wait_for_timeout(300)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("rightangles", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
