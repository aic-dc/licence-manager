import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
OPS = "S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{}]}]; remember(); goId('dnop')"
async def open_op(pg, E):
  await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
  await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
  await E(OPS); await pg.wait_for_timeout(600); await E("dnPick(0)"); await pg.wait_for_timeout(500)
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await open_op(pg, E)
    t = await E("(()=>{const s=document.querySelector('#view .dnopen select.dnag'), k=[...s.children]; return [k.map(x=>x.tagName), k.at(-1).textContent, k.at(-1).value, k.at(-2).tagName]})()")
    chk("the dropdown ends with + Add an agreement after the agreements, a line between", t, t[1] == "+ Add an agreement" and t[3] == "HR" and t[0].count("OPTION") == 4)
    t = await E("(()=>{const o=[...document.querySelectorAll('#view .dnopen select.dnag option')].at(-1); return [o.disabled, o.parentElement.tagName, o.index === o.parentElement.options.length - 1]})()")
    chk("it is an ordinary option of the same select, so the arrow keys and Enter reach it as they reach the agreements", t, t == [False, "SELECT", True])
    await pg.locator("#view .dnopen select.dnag").select_option("+"); await pg.wait_for_timeout(500)
    t = await E("[!!document.querySelector('#view .dnopen .dnagnew'), S.at, dnSel, cdAgs().length]")
    chk("choosing it does not leave the step (469 in place of 468.2): a name field opens in the Operator's box", t, t[0] and t[1] == "dnop" and t[2] == 0 and t[3] == 2)
    print("errors:", errs); ok &= not errs
    print("r468", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
