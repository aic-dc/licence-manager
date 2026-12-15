import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT473")
PAN = "(()=>{const p=document.querySelector('#view .cmsyncp:not(.one)'); return p ? [p.querySelector('input.sw').checked, [...p.querySelectorAll('.cmsline .cmsname')].map(x=>x.textContent)] : null})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.route("https://**/*", lambda r: r.fulfill(status=404, body="no"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("""(()=>{capsOf().push({name:'Sun Box', part:'Lights the yard', supplied:true, supplier:{name:'Helios', related_party:false, has_own_licence:true, its_licence_page:'https://helios.example/l'}}); S.deployment.downstream_operators=[{name:'Tęczowe Krasnale', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-17'}]}]; S.syncLast={at:Date.now()}; remember()})()""")
    await E("goId('dnop')"); await pg.wait_for_timeout(600)
    t = await E(PAN); chk("one Operator without a licence: no sync panel in Downstream Operators", t, t is None)
    if SHOT: await pg.screenshot(path=SHOT + "/473 - built, no licence downstream, 1440.png")
    await E("goId('map')"); await pg.wait_for_timeout(600)
    t = await E(PAN); chk("no Sync all on the Component Map either: it is on Propagation (484)", t, t is None)
    await E("(()=>{const o=dnList()[0]; o.has_own_licence=true; o.its_licence_page='https://tecza.example/aic'; remember(); goId('dnop')})()"); await pg.wait_for_timeout(600)
    await E("readParties(licSups().concat(licOps().map(x=>x[0])).filter(x=>pageNorm(x.its_licence_page)), true)"); await pg.wait_for_timeout(2500)
    t = await E(PAN); chk("the Operator with a licence: still no Sync all in Downstream Operators (484); its own box keeps its sync panel", [t, await E("dnPick(0), new Promise(r=>setTimeout(()=>r(!!document.querySelector('#view .dnopen .cmsyncp.one')),500))")], t is None)
    await E("dnClose()"); await pg.wait_for_timeout(400)
    if SHOT: await pg.screenshot(path=SHOT + "/473 - built, the Operator's licence, 1440.png")
    await E("(()=>{const o=dnList()[0]; o.has_own_licence=false; delete o.its_licence_page; remember(); draw()})()"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const m=document.querySelector('#view .dnbox .cdst'); const c=m&&getComputedStyle(m), b=m&&getComputedStyle(m,'::before'); return m && [m.textContent, c.backgroundColor, c.color, b.content]})()")
    chk("a complete Operator's box: ✓ Done in green", t, t == ["Done", "rgb(230, 242, 234)", "rgb(31, 107, 58)", '"✓"'])
    if SHOT: await pg.screenshot(path=SHOT + "/473 - built, Done, 1440.png")
    print("errors:", errs); ok &= not errs
    print("r473", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
