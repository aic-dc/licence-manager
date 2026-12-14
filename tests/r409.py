import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = open(os.path.join(_T, "r407.py")).read().split('SETUP = """')[1].split('"""')[0].replace("R407", "R409")
Q = "(sel => { const q = document.querySelector(sel); if (!q) return null; const c = q.cloneNode(true); c.querySelectorAll('.cl').forEach(x => x.remove()); return c.textContent.trim(); })"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    await E("supPick(supKey({name:'OpenAI'}))"); await pg.wait_for_timeout(700)
    t = await E(Q, "#view .cmsupopen .cmsoq .qt"); c = await E("(document.querySelector('#view .cmsupopen .cmsoq .qt .cl')||{}).textContent")
    chk("OpenAI's open box asks exactly", [t, c], t == "Is OpenAI a Related Party?" and c == "UT.2.15")
    await pg.locator("#view .cmsupopen .cmhf.nm").fill("Open AI Labs"); await pg.wait_for_timeout(200)
    t = await E(Q, "#view .cmsupopen .cmsoq .qt"); chk("it follows the name as it is typed", t, t == "Is Open AI Labs a Related Party?")
    await E("supClose()"); await pg.wait_for_timeout(500); await E("capPick(1)"); await pg.wait_for_timeout(600)
    await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(500)
    t = await E(Q, "#view .cmnewbox .cmnq .qt"); chk("a new Supplier's box, no name yet", t, t == "Is the Supplier a Related Party?")
    await pg.keyboard.type("Lumen"); await pg.wait_for_timeout(200)
    t = await E(Q, "#view .cmnewbox .cmnq .qt"); chk("then the name typed", t, t == "Is Lumen a Related Party?")
    print("errors:", errs); ok &= not errs
    print("r409", "PASS" if ok else "FAIL")
asyncio.run(main())
