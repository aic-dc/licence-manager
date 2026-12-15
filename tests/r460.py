import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
LEADS = {"dnop": ("Who builds the Deliverable into their own products or services supplied onward.", [["Deliverable", "Deliverable"]]), "map": ("The map of AI Capabilities involved in producing or providing the Deliverable, and the Upstream Suppliers they come from.", [["Deliverable", "Deliverable"], ["Upstream Suppliers", "Upstream Supplier"]])}
NAME = os.path.basename(__file__)[:-3]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(600)
    st = "dnop" if NAME == "r457" else "map"; lead, terms = LEADS[st]
    await E("goId('%s')" % st); await pg.wait_for_timeout(600)
    t = await E("(()=>{const l=document.querySelector('#view .lead'); return [S.at, [...l.childNodes].map(n=>n.nodeType===3 ? n.nodeValue : n.firstChild.nodeValue).join(''), [...l.querySelectorAll('.term')].map(x=>[x.firstChild.nodeValue, x.dataset.term])]})()")
    chk("the lead of %s, character for character, with its term cards" % st, t, t == [st, lead, terms])
    if st == "map":
      await pg.locator("#view .lead .term[data-term='Upstream Supplier']").hover(); await pg.wait_for_timeout(300)
      t = await E("document.querySelector('#view .lead .term[data-term=\"Upstream Supplier\"] .termcard').textContent"); chk("the Upstream Supplier card", t, t.startswith("An Upstream Supplier") and "UT.2.16" in t)
    print("errors:", errs); ok &= not errs
    print(NAME, "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
