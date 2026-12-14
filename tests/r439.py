import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
SHOT = os.environ.get("SHOT439")
ONE = "Something here no longer fits your answer in another step."
OTHER = "Something here no longer fits your answers in other steps."
FOOT = "(()=>{S.at='choose'; draw(); const ps=[...document.querySelectorAll('#view p')].map(p=>p.textContent.trim()).filter(t=>/no longer fits|needed here|looks complete/.test(t)); return ps})()"
DOTS = "[...document.querySelectorAll('#view .mxd.amber')].map(b=>b.closest('tr').dataset.l+':'+b.dataset.k)"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r421.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
      await E("S.moneyRevenue=false; ensureP('R').core=true; ensureP('V').core=true; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
      t = [await E(DOTS), await E(FOOT), await E("allMissing().filter(x=>x[0]==='choose').map(x=>x[1])")]
      chk("%d - Revenue no, Reciprocity and Value committed: their dots amber, the foot the one amber line, singular; the items stay for To do" % w, t, t[0] == ["R:core", "V:core"] and t[1] == [ONE] and t[2] == ["Reciprocity: not open to this Deployment (Reciprocity needs Deployment Revenue)", "Value: not open to this Deployment (Value needs Deployment Revenue)"])
      if SHOT: await E("window.scrollTo(0, document.querySelector('#view').getBoundingClientRect().top + scrollY - 20)"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/439 - built, Revenue no, %d.png" % w)
      await E("ensureP('R').upstream=true; remember(); draw()"); await pg.wait_for_timeout(500)
      t = [await E(DOTS), await E(FOOT), await E("ambSrc().map(x=>x[0])")]
      chk("%d - Reciprocity required of Upstream Suppliers too, its Suppliers without it: the plural, other steps" % w, t, "R:upstream" in t[0] and t[1] == [OTHER] and set(t[2]) == {"rev", "map"})
      if SHOT: await E("window.scrollTo(0, document.querySelector('#view').getBoundingClientRect().top + scrollY - 20)"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/439 - built, and a Supplier, %d.png" % w)
      t = await E("[...document.querySelectorAll('#view p')].some(p=>/entries are still needed|entry is still needed/.test(p.textContent))"); chk("%d - no entries line beside it" % w, t, t is False)
      await E("const P=S.decl.entries.profiles; delete P.R.core; delete P.R.upstream; delete P.V.core; tidyP('R'); tidyP('V'); remember(); draw()"); await pg.wait_for_timeout(500)
      t = [await E(DOTS), await E(FOOT)]
      chk("%d - the amber dots emptied: This step looks complete. (or the entries line where something is empty)" % w, t, t[0] == [] and (t[1] == ["This step looks complete."] or (len(t[1]) == 1 and "still needed here" in t[1][0])))
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r439", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
