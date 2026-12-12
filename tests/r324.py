import asyncio, base64, sys
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
STRIP = next((a for a in sys.argv[1:] if not a.startswith("--")), None)
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R324'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; remember(); gateMoved(); goId('choose');}"""
MARK = "#view .mxd[aria-label='Openness: a Commitment']"
# the measure: the two pictures are compared pixel by pixel in luminance (0-255);
# a pixel counts as different when it differs by more than 96 (more than antialiasing shifts an edge pixel),
# and the mean absolute difference over the mark's box is reported.
CMP = """async([a,b])=>{const ld=s=>new Promise(r=>{const i=new Image(); i.onload=()=>r(i); i.src='data:image/png;base64,'+s}); const [A,B]=await Promise.all([ld(a),ld(b)]); const w=A.width,h=A.height, c=document.createElement('canvas'); c.width=w; c.height=h; const x=c.getContext('2d'); x.drawImage(A,0,0); const da=x.getImageData(0,0,w,h).data; x.clearRect(0,0,w,h); x.drawImage(B,0,0); const db=x.getImageData(0,0,w,h).data; let big=0,sum=0,ink=0; for(let i=0;i<da.length;i+=4){const la=(da[i]*.3+da[i+1]*.59+da[i+2]*.11), lb=(db[i]*.3+db[i+1]*.59+db[i+2]*.11), d=Math.abs(la-lb); sum+=d; if(d>96) big++; if(la<128) ink++;} return {w, h, big, mean: +(sum/(w*h)).toFixed(2), ink}}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(motion, dsf=2):
      pg = await b.new_page(viewport={"width": 1440, "height": 1000}, device_scale_factor=dsf, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html")); await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300)
      await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP); await pg.wait_for_timeout(500); return pg
    pg = await page("no-preference"); E = pg.evaluate
    st = "(()=>{const m=document.querySelector(\"%s\"); const v=e=>getComputedStyle(e).visibility; return [m.getAttribute('aria-checked'), v(m.querySelector('.face.open')), v(m.querySelector('.face.full')), m.querySelectorAll('svg.moon').length]})()" % MARK
    t = await E(st); chk("at rest - checked, open face, full face, svg", t, t == ["false", "visible", "hidden", 0])
    await pg.locator(MARK).click(); await pg.wait_for_timeout(250)
    t = await E("[document.querySelectorAll(\"%s svg.moon\").length, document.querySelector(\"%s\").classList.contains('moonrun')]" % (MARK, MARK)); chk("a click runs the animation - svg, running", t, t == [1, True])
    await pg.wait_for_timeout(1100); t = await E(st); chk("filled - checked, open face, full face, svg left", t, t == ["true", "hidden", "visible", 0])
    await pg.locator(MARK).click(); await pg.wait_for_timeout(250); t = await E("document.querySelectorAll(\"%s svg.moon\").length" % MARK); chk("unfilling runs", t, t == 1)
    await pg.wait_for_timeout(1100); t = await E(st); chk("emptied - checked, open face, full face, svg left", t, t == ["false", "visible", "hidden", 0])
    coin = pg.locator(MARK + " .coin")
    async def shot(): return base64.b64encode(await coin.screenshot()).decode()
    async def frame(d, t): await E("(()=>{const b=document.querySelector(\"%s\"); b.classList.add('moonrun'); b._moonG=null; moonFrame(b, '%s', %s)})()" % (MARK, d, t)); await pg.wait_for_timeout(60)
    async def rest(on): await E("(()=>{const b=document.querySelector(\"%s\"); b.classList.remove('moonrun'); const s=b.querySelector('svg.moon'); if (s) s.remove(); b.classList.toggle('on', %s)})()" % (MARK, "true" if on else "false")); await pg.wait_for_timeout(60)
    await pg.mouse.move(5, 5); await pg.wait_for_timeout(500)
    await rest(False); g_open = await shot(); await rest(True); g_full = await shot()
    await rest(False); await frame("on", 0); f0 = await shot(); await frame("on", 1); f1 = await shot()
    await frame("off", 0); u0 = await shot(); await frame("off", 1); u1 = await shot(); await rest(False)
    for name, a, c in [("filling, first frame against U+274D", g_open, f0), ("filling, last frame against U+25CF", g_full, f1), ("unfilling, first frame against U+25CF", g_full, u0), ("unfilling, last frame against U+274D", g_open, u1)]:
      r = await E(CMP, [a, c]); chk(name, r, r["big"] <= max(6, r["ink"] // 100) and r["mean"] < 3)
    mids = []
    for d in ("on", "off"):
      for t in (0.3, 0.5, 0.7, 0.85, 0.95):
        await frame(d, t); r = await E(CMP, [g_open if d == "on" else g_full, await shot()]); mids.append(r["big"])
    await rest(False); chk("frames between differ from the faces (pixels)", mids, all(x > 20 for x in mids[:3]))
    async def dark_side(d, t):
      await frame(d, t); pts = await E("""(()=>{const b=document.querySelector("%s"), G=b._moonG, cx=G.O.x+MOON.cx*G.O.s, cy=G.O.y-MOON.cy*G.O.s, r=MOON.r*G.O.s*.6; return [[cx-r,cy],[cx+r,cy]]})()""" % MARK)
      img = await shot()
      return await E("""async([s,pts])=>{const i=await new Promise(r=>{const m=new Image(); m.onload=()=>r(m); m.src='data:image/png;base64,'+s}); const c=document.createElement('canvas'); c.width=i.width; c.height=i.height; const x=c.getContext('2d'); x.drawImage(i,0,0); const k=i.width/document.querySelector("%s .coin").offsetWidth; return pts.map(([a,b])=>{const d=x.getImageData(Math.round(a*k),Math.round(b*k),1,1).data; return d[0]*.3+d[1]*.59+d[2]*.11<128})}""" % MARK, [img, pts])
    t = [await dark_side("on", 0.35), await dark_side("off", 0.7)]
    await rest(False); chk("the shadow - waning: left lit, right dark; waxing: right lit, left dark", t, t == [[False, True], [True, False]])
    if STRIP:
      import os
      frames = []
      for d in ("on", "off"):
        for k in range(8):
          await frame(d, k / 7); frames.append(await shot())
      await rest(False); await pg.close()
      sp = await b.new_page(viewport={"width": 1440, "height": 400})
      html = "<body style='margin:0;font:12px sans-serif;background:#fff'><div id=w style='display:inline-block;padding:16px'>" + "".join("<div style='margin:6px 0 2px;color:#666'>%s</div><div style='display:flex;gap:10px'>%s</div>" % (lab, "".join("<figure style='margin:0;text-align:center'><img src='data:image/png;base64,%s' style='width:96px;height:96px;image-rendering:auto;border:1px solid #eee'><figcaption style='color:#999'>%d%%</figcaption></figure>" % (f, round(100 * k / 7)) for k, f in enumerate(fr))) for lab, fr in [("Filling: the moon wanes, then totality (0.8 s + 0.2 s)", frames[:8]), ("Unfilling: totality ends, then the moon waxes (0.2 s + 0.8 s)", frames[8:])]) + "</div></body>"
      await sp.set_content(html); await sp.wait_for_timeout(200); await sp.locator("#w").screenshot(path=STRIP)
    else: await pg.close()
    p1 = await page("no-preference", 1); E1 = p1.evaluate; c1 = p1.locator(MARK + " .coin"); await p1.mouse.move(5, 5); await p1.wait_for_timeout(500)
    async def s1(): return base64.b64encode(await c1.screenshot()).decode()
    async def r1(on): await E1("(()=>{const b=document.querySelector(\"%s\"); b.classList.remove('moonrun'); const s=b.querySelector('svg.moon'); if (s) s.remove(); b.classList.toggle('on', %s)})()" % (MARK, "true" if on else "false")); await p1.wait_for_timeout(60)
    async def fr1(d, t): await E1("(()=>{const b=document.querySelector(\"%s\"); b.classList.add('moonrun'); b._moonG=null; moonFrame(b, '%s', %s)})()" % (MARK, d, t)); await p1.wait_for_timeout(60)
    await r1(False); o1 = await s1(); await r1(True); F1 = await s1(); await r1(False); await fr1("on", 0); a1 = await s1(); await fr1("on", 1); b1 = await s1(); await r1(False)
    for name, a, c in [("at 1x, first frame against U+274D", o1, a1), ("at 1x, last frame against U+25CF", F1, b1)]:
      r = await E1(CMP, [a, c]); chk(name, r, r["big"] <= max(3, r["ink"] // 100) and r["mean"] < 3)
    await p1.close()
    pr = await page("reduce"); await pr.locator(MARK).click(); await pr.wait_for_timeout(80)
    t = await pr.evaluate("[document.querySelectorAll(\"%s svg.moon\").length, document.querySelector(\"%s\").getAttribute('aria-checked')]" % (MARK, MARK)); chk("reduced motion - svg, checked", t, t == [0, "true"])
    print("errors:", errs); print("r324", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
