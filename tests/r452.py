import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r428
LEAD = "Contracted parties that build the Deliverable into their own products or services supplied onward."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r428.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r428.SETUP); await pg.wait_for_timeout(700); await E("goId('dnop')"); await pg.wait_for_timeout(600)
    t = await E("(()=>{const l=document.querySelector('#view .lead'); return [S.at, [...l.childNodes].map(n=>n.nodeType===3 ? n.nodeValue : n.firstChild.nodeValue).join(''), !!l.querySelector('.term[data-term=Deliverable]')]})()")
    chk("the lead, character for character, Deliverable a term", t, t == ["dnop", LEAD, True])
    print("errors:", errs); ok &= not errs
    print("r452", "PASS" if ok else "FAIL")
asyncio.run(main())
