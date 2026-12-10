import asyncio, os
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(); errs=[]
    for w in (1600,1360,1100,980,900,390):
      pg=await b.new_page(viewport={"width":w,"height":800}); pg.on("pageerror",lambda e:errs.append("PAGEERROR "+str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda route: route.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(400)
      r = await pg.evaluate("(()=>{const L=s=>Math.round(document.querySelector(s).getBoundingClientRect().left), R=s=>Math.round(document.querySelector(s).getBoundingClientRect().right); return [L('.dcm-btn'),L('.app'),L('.dcf'),R('.app'),R('.dcf')]})()")
      print(w, r); assert r[0]==r[1]==r[2] and r[3]==r[4], (w, r)
    print("errors:", errs); assert not errs, errs
    print("r148 PASS")
    await b.close()
asyncio.run(main())
