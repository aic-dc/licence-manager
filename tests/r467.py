import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("cdAgs()[1].carriage='to_notify'; S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-03-03'}, {agreement:agId(cdAgs()[1]), signed_on:'2024-05-06'}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(700)
    t = await E("document.querySelectorAll('#view .dnbox:not(.dnopen) .dndl').length"); chk("the closed box carries no deal lines (488)", t, t == 0)
    await E("dnPick(0)"); await pg.wait_for_timeout(500)
    t = await E("[...document.querySelectorAll('#view .dnopen .dndl')].map(x=>x.textContent)")
    n0, n1 = await E("[cdName(cdAgs()[0],0), cdName(cdAgs()[1],1)]")
    chk("the open box's header (475): Under <name> · from <date>; a Pre-existing one: Under <name> · Pre-existing · from <date>", t, t == ["Under %s · from 3 March 2025" % n0, "Under %s · Pre-existing · from 6 May 2024" % n1])
    t = await E("[[...document.querySelectorAll('#view .dnopen .dnsigf label')].map(x=>x.textContent), [...document.querySelectorAll('#view .dnopen .dnsig')].map(x=>x.getAttribute('aria-label'))]")
    chk("the open box: each date field labelled Date it took effect", t, t == [["Date it took effect"] * 2, ["Date it took effect"] * 2])
    await E("dnClose(); S.stView={dnop:'list'}; draw()"); await pg.wait_for_timeout(500)
    t = await E("[...document.querySelectorAll('#view .cmlist thead th')].map(x=>x.textContent)"); chk("the List's column headed Date it took effect", t, "Date it took effect" in t and "Date of signing" not in t)
    t = await E("(async()=>{const x=await xlsxSheets(new Uint8Array(await new Response(xlsxOut([DN_COLS, ...dnRowsOut().map(r=>r.cells)])).arrayBuffer())); return x[0].rows()[0]})()")
    chk("a downloaded sheet's heading row", t, t[2] == "Date it took effect")
    t = await E("[sheetBy([['Operator','Agreement','Date of signing'],['Sol Shipping','API terms','2025-04-04']], DN_COLS, DN_KEYS)[0], sheetBy([['Operator','Agreement','Date it took effect'],['Sol Shipping','API terms','2025-04-04']], DN_COLS, DN_KEYS)[0]]")
    chk("a sheet headed Date of signing still fills the date, as does the new heading", t, t[0].get("signed") == "2025-04-04" and t[1].get("signed") == "2025-04-04")
    print("errors:", errs); ok &= not errs
    print("r467", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
