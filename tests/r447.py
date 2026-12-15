import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT447")
WANT = "This agreement incorporates by reference the AIC-DC licence issued by Ceres Ltd for its Deployment Moon Box, with its Licence Matrix, both as they stand from time to time, published at https://flowers.example/aic-dc/flowers. The [Recipient] takes up Moon Box as a Recipient under that licence and accepts the rights it confers on Recipients."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r425.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, False); await E("cdSel=null; draw()"); await pg.wait_for_timeout(900)
    t = await E("(()=>{const x=document.querySelector('#cdrefp .reftxt'); return [x.textContent, x.querySelectorAll('.term').length, [...x.querySelectorAll('.refph')].map(e=>e.textContent)]})()")
    chk("the reference, character for character: its Licence Matrix, both as they stand from time to time; Moon Box named twice; no term underline in it", t, t[0] == WANT and t[0].count("Moon Box") == 2 and "the Deliverable" not in t[0] and t[1] == 0 and t[2] == ["[Recipient]"])
    await E("navigator.clipboard.writeText=async x=>{window._copied=x}; 0"); await E("cdPanSet('cdrefp')"); await pg.wait_for_timeout(200); await pg.locator("#cdrefp .refcopy").click(); await pg.wait_for_timeout(150)
    c = await E("window._copied"); chk("Copy yields the same", c, c == WANT)
    await E("S.decl.entries.deliverable='Sun Box'; remember(); draw()"); await pg.wait_for_timeout(400)
    t = await E("document.querySelector('#cdrefp .reftxt').textContent"); chk("the Deliverable's name in both places follows the Deliverable", t, t == WANT.replace("Moon Box", "Sun Box"))
    await E("S.decl.entries.deliverable='Moon Box'; remember(); draw()"); await pg.wait_for_timeout(400)
    if SHOT: await E("document.querySelector('#cdrefp').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.locator("#cdrefp").screenshot(path=SHOT + "/447 - built, the reference, 1440.png")
    print("errors:", errs); ok &= not errs
    print("r447", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
