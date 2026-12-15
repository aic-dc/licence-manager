import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT444")
ST = """(id)=>{const v=document.querySelector('#view svg.cdptr'), g=v.querySelector('g.comet'), l=g&&g.querySelector('.laid'), pl=v.querySelector('.pl'), pn=document.getElementById(id);
  return {comet: v.querySelectorAll('g.comet').length, laid: l ? [Math.round(parseFloat(l.getAttribute('stroke-dasharray'))), Math.round(l.getTotalLength()), l.getAttribute('stroke')] : null, head: g ? +g.querySelector('.head').getAttribute('r') : null,
    pl: pl ? [getComputedStyle(pl).strokeDasharray, getComputedStyle(pl).stroke, +getComputedStyle(pl).opacity] : null, dots: v.querySelectorAll('.pd').length, lit: pn.classList.contains('cdlit'), halo: /rgba\\(200, 16, 46, 0.12\\)/.test(getComputedStyle(pn).boxShadow)}}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for rm in ("no-preference", "reduce"):
      ctx = await b.new_context(viewport={"width": 1440, "height": 1300}, reduced_motion=rm, record_video_dir=SHOT + "/_v444" if SHOT and rm == "no-preference" else None, record_video_size={"width": 1440, "height": 1300} if SHOT and rm == "no-preference" else None)
      pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True); await pg.wait_for_timeout(900)
      for word, pid in (("reference", "cdrefp"), ("notice", "cdnotp")):
        W = "%s - %s" % (rm, word); wd = pg.locator("#view .cdopen .cdpt", has_text=word)
        if rm == "reduce":
          await wd.hover(); await pg.wait_for_timeout(60); t = await E(ST, pid)
          chk(W + ": the line, both dots and the frame at once, no comet", t, t["comet"] == 0 and t["pl"] and t["dots"] == 2 and t["lit"])
          await pg.mouse.move(5, 5); await pg.wait_for_timeout(100); continue
        await wd.hover(); await pg.wait_for_timeout(200); t = await E(ST, pid)
        chk(W + ", 200 ms: the line part-laid behind the comet's head, the box's dot shown, no frame yet", t, t["comet"] == 1 and 0 < t["laid"][0] < t["laid"][1] and t["laid"][2] == "#D3190A" and t["head"] > 3 and not t["pl"] and t["dots"] == 1 and not t["lit"])
        if SHOT: await pg.screenshot(path=SHOT + "/444 - built, %s at 0.2 s, 1440.png" % word)
        await pg.wait_for_timeout(500); t = await E(ST, pid)
        chk(W + ", 700 ms: the solid line, both dots, the panel framed with its halo, no comet", t, t["comet"] == 0 and t["pl"] == ["none", "rgb(211, 25, 10)", .88] and t["dots"] == 2 and t["lit"] and t["halo"])
        await pg.mouse.move(5, 5); await pg.wait_for_timeout(300)
        await wd.hover(); await pg.wait_for_timeout(200); await pg.mouse.move(5, 5); await pg.wait_for_timeout(50); t = await E(ST, pid)
        chk(W + ": left at 200 ms, nothing left behind", t, t["comet"] == 0 and not t["pl"] and t["dots"] == 0 and not t["lit"])
        await pg.wait_for_timeout(600); t = await E(ST, pid); chk(W + ": nor later", t, t["comet"] == 0 and not t["pl"] and t["dots"] == 0 and not t["lit"])
      await pg.close(); await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r444", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
