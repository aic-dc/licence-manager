import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT476")
RING = "(k=>{const b=document.querySelector('#view .dnbox[role=button][data-k=\"'+k+'\"]') || document.querySelectorAll('#view .dnbox[role=button]')[k]; return b && [document.activeElement===b, getComputedStyle(b).outlineStyle]})"
MINI = "(k=>{const b=document.querySelectorAll('#view .dnbox')[k], s=b&&b.querySelector('.dnspine'); return s && [!!s.querySelector('.mxmini, svg, .matrix, [class*=mx]'), s.textContent.replace(/\\s+/g,' ').trim(), s.innerHTML.length, s.innerHTML]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 400 else str(got)[:400]); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
    await pg.route("https://**/*", lambda r: r.fulfill(status=404, body="no"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
    await E("S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-03-03'}]}, {name:'Tęczowe Krasnale', has_own_licence:true, its_licence_page:'https://tecza.example/aic', deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-17'}]}]; remember(); goId('dnop')"); await pg.wait_for_timeout(600)
    await pg.locator("#view .dnbox[role=button]").first.click(); await pg.wait_for_timeout(500)
    await pg.locator("#view .dnopen .cmclose").click(); await pg.wait_for_timeout(500)
    t = await E("(()=>{const b=document.activeElement; return [b.matches('.dnbox'), getComputedStyle(b).outlineStyle]})()")
    chk("opened and closed with the mouse: the box has the focus but no outline", t, t == [True, "none"])
    if SHOT: await pg.screenshot(path=SHOT + "/476 - built, closed by a click, 1440.png")
    await pg.keyboard.press("Enter"); await pg.wait_for_timeout(500); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const b=document.activeElement; return [b.matches('.dnbox'), getComputedStyle(b).outlineStyle]})()")
    chk("opened with Enter, closed with Escape: the ring shows", t, t == [True, "solid"])
    await E("readParties(licOps().map(x=>x[0]), true)"); await pg.wait_for_timeout(2500)
    t = await E(MINI + "(1)"); 
    import re
    chk("a licence, its page not read: the empty Matrix on the spine, not read hh:mm under it", t and t[:2], t and t[0] and re.search(r"not read \d\d:\d\d", t[1]))
    before = t and t[3]
    if SHOT: await pg.screenshot(path=SHOT + "/476 - built, the empty Matrix, 1440.png")
    await E("dnPick(1)"); await pg.wait_for_timeout(500)
    n = await E("(()=>{const m=document.querySelector('#view .dnopen .nmx.big .matrix'); const c=m && m.querySelector('button, [role=checkbox], [tabindex]'); if(!c) return null; c.click(); return c.tagName})()"); await pg.wait_for_timeout(400)
    chk("a dot filled by hand in the open box", n, n)
    await E("dnClose()"); await pg.wait_for_timeout(500)
    t = await E(MINI + "(1)"); chk("the box's Matrix drawing changes with it", t and t[1], t and t[0] and t[3] != before)
    if SHOT: await pg.screenshot(path=SHOT + "/476 - built, one dot filled, 1440.png")
    print("errors:", errs); ok &= not errs
    print("r476", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
