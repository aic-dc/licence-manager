import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421, r425
SHOT = os.environ.get("SHOTFILL")
Q = "(()=>{const b=document.querySelector('#steps button[aria-current=step]'), li=b.closest('li'), n=getComputedStyle(b.querySelector('.n')); return [S.at, li.className.split(' ').filter(c=>['done','inq','blocked','stop'].includes(c)).join(' '), n.backgroundColor, n.boxShadow]})()"
RING = "rgb(211, 25, 10) 0px 0px 0px 2px inset"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(setup, arg=None):
      pg = await b.new_page(viewport={"width": 1440, "height": 900}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r421.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false")
      await (E(setup) if arg is None else E(setup, arg)); await pg.wait_for_timeout(800); return pg, E
    pg, E = await page(r425.SETUP, True)
    await E("S.at='agree'; draw()"); await pg.wait_for_timeout(400); t = await E(Q)
    chk("a done step, current: filled blue inside the vermilion ring", t, t[1] == "done" and t[2] == "rgb(24, 95, 165)" and t[3] == RING)
    if SHOT: await pg.screenshot(path=SHOT + "/curfill - built, done, 1440.png", clip={"x": 180, "y": 325, "width": 1080, "height": 95})
    await pg.close()
    pg, E = await page(r421.SETUP)
    await E("S.at='declare'; draw()"); await pg.wait_for_timeout(400); t = await E(Q)
    chk("a step not started, current: the grey of the other unstarted steps, in the ring", t, t[1] == "" and t[2] == "rgb(227, 227, 222)" and t[3] == RING)
    await E("S.moneyRevenue=false; ensureP('R').core=true; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(400); t = await E(Q)
    chk("a step with something open, current: amber, in the ring", t, "inq" in t[1] and t[2] == "rgb(201, 133, 26)" and t[3] == RING)
    t = await E("(()=>{const l=[...document.querySelectorAll('#steps li.done:not(.inq)')].find(x=>!x.querySelector('button[aria-current=step]')); return l?getComputedStyle(l.querySelector('.n')).backgroundColor:null})()")
    chk("the other done steps keep their blue", t, t == "rgb(24, 95, 165)")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("curfill", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
