import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r421
SHOT = os.environ.get("SHOT441")
# every 50 ms: the comet's laid line against its head, its tail against the line's end, and the final line and arrowhead
REC = """(sel)=>{const a=window._rec=[], t0=performance.now(); const f=()=>{ if (window._rec!==a) return; const t=performance.now()-t0, s=document.querySelector(sel);
  if (s) { const g=s.querySelector('g.comet'), ln=s.querySelector('.ln')||s.querySelector(':scope>path'), hd=s.querySelector('.hd'), r={t, comet: s.querySelectorAll('g.comet').length};
    if (g) { const l=g.querySelector('.laid'), L=l.getTotalLength(), q=parseFloat(l.getAttribute('stroke-dasharray')), h=g.querySelector('.head'), p=l.getPointAtLength(q);
      r.L=L; r.q=q; r.gap=Math.hypot(p.x - +h.getAttribute('cx'), p.y - +h.getAttribute('cy')); r.tail=Math.max(...[...g.querySelectorAll('.tl')].map(e=>-parseFloat(e.getAttribute('stroke-dashoffset')) + parseFloat(e.getAttribute('stroke-dasharray')))); r.stroke=l.getAttribute('stroke'); r.lnop=+getComputedStyle(ln).opacity; }
    if (hd) { const c=getComputedStyle(hd), m=c.transform==='none'?1:new DOMMatrix(c.transform).a; r.hop=+c.opacity; r.hsc=m; }
    a.push(r); }
  if (t<2400) setTimeout(f, 50); }; f(); return 0}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 500 else str(got)[:500] + "…"); ok &= bool(cond)
    ctx = await b.new_context(viewport={"width": 1440, "height": 900}, record_video_dir=SHOT + "/_v441" if SHOT else None, record_video_size={"width": 1440, "height": 900} if SHOT else None)
    pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r421.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    await E("S.at='rev'; draw()"); await pg.wait_for_timeout(1500)
    # the step line
    await E("goId('choose')"); await E(REC, ".app>svg.hereline")
    if SHOT:
      for ms in (300, 650, 950, 1100):
        await pg.wait_for_timeout(ms - (0 if ms == 300 else prev)); prev = ms
        await pg.screenshot(path=SHOT + "/441 - built, the step line at %.2f s, 1440 px.png" % (ms / 1000), clip={"x": 0, "y": 0, "width": 1440, "height": 520})
    await pg.wait_for_timeout(2500); rec = await E("window._rec"); run = [r for r in rec if "q" in r]
    chk("the step line, sampled every 50 ms while it is laid: the laid line ends at the comet's head, never ahead of it", [len(run), round(max(r["gap"] for r in run), 2)], len(run) >= 15 and max(r["gap"] for r in run) < 1)
    chk("nothing red past the line's end: the head no further than the line, the tail no further than the head", [round(max(r["q"] - r["L"] for r in run), 2), round(max(r["tail"] - r["q"] for r in run), 2)], max(r["q"] - r["L"] for r in run) <= .01 and max(r["tail"] - r["q"] for r in run) <= .5)
    chk("the laid line only grows", [round(r["q"]) for r in run][::3], all(b2["q"] >= a2["q"] - .01 for a2, b2 in zip(run, run[1:])))
    chk("while it is laid the drawn line and the arrowhead wait", [(round(r["t"]), r["lnop"], r.get("hop")) for r in run if r["t"] < 950][-1:], all(r["lnop"] == 0 for r in run) and all(r.get("hop", 0) == 0 for r in run if r["t"] < 950))
    arr = [r for r in run if r.get("hop", 0) > 0]
    chk("on arrival the arrowhead grows from its tip, from .35 to its size, never past it", [(round(r["t"]), round(r["hop"], 2), round(r["hsc"], 2)) for r in arr], arr and all(.34 <= r["hsc"] <= 1.0001 for r in arr) and all(r["q"] >= r["L"] - .01 for r in arr))
    end = [r for r in rec if r["t"] >= 1000 + 170 + 60]
    chk("by 1.17 s the arrowhead whole, the drawn line in place, no comet left", [end[0]["t"] and round(end[0]["t"]), end[0].get("hop"), end[0].get("hsc"), end[0]["comet"]] if end else None, end and all(r.get("hop") == 1 and abs(r.get("hsc", 0) - 1) < .001 and r["comet"] == 0 for r in end))
    t = await E("(()=>{const s=document.querySelector('.app>svg.hereline'); return [+getComputedStyle(s.querySelector('.ln')).opacity, s.querySelector('.ln').getAttribute('style'), s.querySelector('.hd').getAttribute('style')]})()")
    chk("at rest the line and arrowhead stand as before, no style left on them", t, t[0] == .88 and not (t[1] or "").strip() and not ("opacity" in (t[2] or "") or "scale" in (t[2] or "")))
    # the foot line
    await pg.wait_for_timeout(500); await E(REC, ".app>svg.footdots"); await pg.click("#view .nav .dk.n")
    if SHOT: await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/441 - built, the foot line under way, 1440 px.png")
    await pg.wait_for_timeout(2300); rec = await E("window._rec"); run = [r for r in rec if "q" in r]
    chk("the foot line, sampled every 50 ms: laid to the head, never ahead of it, nothing past its end", [len(run), round(max(r["gap"] for r in run), 2), round(max(r["q"] - r["L"] for r in run), 2), round(max(r["tail"] - r["q"] for r in run), 2), run[0]["stroke"]], len(run) >= 8 and max(r["gap"] for r in run) < 1 and max(r["q"] - r["L"] for r in run) <= .01 and max(r["tail"] - r["q"] for r in run) <= .5 and run[0]["stroke"] == "#D3190A")
    fin = run[-1]; chk("it settles on the foot's end before the next step comes", [round(fin["t"]), round(fin["q"], 1), round(fin["L"], 1)], abs(fin["q"] - fin["L"]) < .01)
    t = await E("[S.at, document.querySelectorAll('.app>svg.footdots').length]"); chk("then the next step, the foot line gone", t, t[0] != "choose" and t[1] == 0)
    await pg.close(); await ctx.close()
    # reduced motion
    pg = await b.new_page(viewport={"width": 1440, "height": 900}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r, q=None: r.fulfill(path=r421.PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r421.SETUP); await pg.wait_for_timeout(800)
    await E("goId('choose')"); await pg.wait_for_timeout(60)
    t = await E("(()=>{const s=document.querySelector('.app>svg.hereline'); return [s.querySelectorAll('g.comet').length, +getComputedStyle(s.querySelector('.ln')).opacity, +getComputedStyle(s.querySelector('.hd')).opacity]})()")
    chk("reduced motion: the line and arrowhead at once, no comet", t, t == [0, .88, 1])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r441", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
