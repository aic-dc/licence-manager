import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
SHOT = os.environ.get("SHOTCOMET")
HL = "(()=>{const s=document.querySelector('.app>svg.hereline'), c=s&&s.querySelector('.comet'), hd=c&&c.querySelectorAll('circle')[1]; return [!!s, s?s.querySelectorAll('.comet').length:0, c?c.querySelectorAll('path.tl').length:0, s?[...s.querySelectorAll('circle')].filter(x=>!x.closest('.comet')).length:0, hd?[+hd.getAttribute('cx'),+hd.getAttribute('cy')]:null, c?c.querySelector('path').getAttribute('stroke'):null]})()"
REST = "(()=>{const s=document.querySelector('.app>svg.hereline'), b=document.querySelector('#steps button[aria-current=step]'); return [s.querySelectorAll('.comet').length, s.querySelectorAll('circle').length, +getComputedStyle(s.querySelector('.ln')).opacity, +getComputedStyle(s.querySelector('.hd')).opacity, getComputedStyle(s.querySelector('.ln')).stroke, getComputedStyle(s.querySelector('.hd')).fill, getComputedStyle(b.querySelector('.t')).color, getComputedStyle(document.querySelector('#view > .kicker')).color, getComputedStyle(document.querySelector('.appbar .brand')).color]})()"
FT = "(()=>{const s=document.querySelector('.app>svg.footdots'); return [S.at, s?s.querySelectorAll('.comet').length:0, s?[...s.querySelectorAll('circle')].filter(x=>!x.closest('.comet')).length:0, s&&s.querySelector('.comet path')?s.querySelector('.comet path').getAttribute('stroke'):null]})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for rm in ("no-preference", "reduce"):
      pg = await b.new_page(viewport={"width": 1360, "height": 900}, reduced_motion=rm); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r421.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
      await E("S.at='rev'; draw()"); await pg.wait_for_timeout(1500)
      await E("goId('choose')"); await pg.wait_for_timeout(250); a = await E(HL)
      if rm == "no-preference":
        chk(rm + " - 250 ms after arriving at Profiles: the here-line, one vermilion comet of seven tapering strokes laying its line, no dots", a, a[0] and a[1] == 1 and a[2] == 7 and a[3] == 0 and a[5] == "#D3190A")
        if SHOT: await pg.screenshot(path=SHOT + "/comet - built, here-line under way, 1360.png", clip={"x": 0, "y": 200, "width": 1360, "height": 300})
        await pg.wait_for_timeout(200); a2 = await E(HL); chk(rm + " - 200 ms later its head has moved on", [a[4], a2[4]], a2[4] and a[4] and a2[4] != a[4])
      else:
        chk(rm + " - reduced motion: the line at once, no comet", a, a[0] and a[1] == 0 and a[3] == 0)
      await pg.wait_for_timeout(1300); r = await E(REST); chk(rm + " - at rest: the comet gone, the line and its arrowhead in vermilion, as the step's name, the kicker and the Manager's name", r, r[0] == 0 and r[1] == 0 and r[2] > .8 and r[3] > .99 and r[4] == r[5] == r[6] == r[7] == r[8] == "rgb(211, 25, 10)")
      await E("draw()"); await pg.wait_for_timeout(100); r = await E(HL); chk(rm + " - redrawn in the same step: no comet again", r, r[0] and r[1] == 0)
      await pg.click("#view .nav .dk.n"); await pg.wait_for_timeout(150); f = await E(FT)
      if rm == "no-preference":
        chk(rm + " - 150 ms after Next at the foot: still on Profiles, one vermilion comet on the connector, no dots", f, f[0] == "choose" and f[1] == 1 and f[2] == 0 and f[3] == "#D3190A")
        if SHOT: await pg.screenshot(path=SHOT + "/comet - built, foot connector, 1360.png", clip={"x": 0, "y": 600, "width": 1360, "height": 300})
      else:
        chk(rm + " - reduced motion: Next goes at once", f, f[0] != "choose" and f[1] == 0)
      await pg.wait_for_timeout(1300); at = await E("[S.at, document.querySelectorAll('.app>svg.footdots').length]"); chk(rm + " - then the next step, the connector gone", at, at[0] != "choose" and at[1] == 0)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("comet", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
