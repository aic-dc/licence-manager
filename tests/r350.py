import asyncio, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOTS = _os.path.join(_T, "shots")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R350'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
OPEN_I, BELOW_I = 1, 3
TOP = "Math.round((document.querySelector('#view .cmcap[data-cap=\"%d\"]').getBoundingClientRect().top-document.querySelector('#view .cmd').getBoundingClientRect().top)*2)/2" % BELOW_I
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width, motion):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    async def frames(pg):
      await pg.evaluate("new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(()=>requestAnimationFrame(()=>r(1)))))")
    async def sample(width, opening, shot=None):
      out = []
      for t in (0, 180, 360):
        pg = await page(width, "no-preference"); E = pg.evaluate
        if not opening: await E("capPick(%d)" % OPEN_I); await pg.wait_for_timeout(700)
        await E("window.scrollTo(0,0)"); y0 = await E(TOP)
        await E("(()=>{%s; document.getAnimations().forEach(a=>{a.pause(); a.currentTime=%d;});})()" % ("capPick(%d)" % OPEN_I if opening else "capClose()", t)); await frames(pg)
        y = await E(TOP); bad = [x for x in await E(CHECK) if x != "a ghost remains"]
        if shot: await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "%s-%s.png" % (shot, {0: "0", 180: "0.18", 360: "0.36"}[t])))
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(400); y1 = await E(TOP)
        out.append((t, y0, y, y1, bad)); await pg.close()
      return out
    for width in (1440, 420):
      for opening in (True, False):
        s = await sample(width, opening, shot=("r350-%d-%s" % (width, "opening" if opening else "closing")) if (opening or width == 1440) else None)
        start, mid, end = s[0][2], s[1][2], s[2][2]; first, final = s[0][1], s[0][3]
        word = "opening" if opening else "closing"
        chk("%d, %s - the card below at 0, 0.18 and 0.36 s, from its place to its final place, strictly between at 0.18 s" % (width, word), [first, start, mid, end, final], abs(start - first) <= 1 and abs(end - final) <= 1 and min(first, final) + 1 < mid < max(first, final) - 1)
        chk("%d, %s - every connector ends at its box at each sample" % (width, word), [(x[0], x[4]) for x in s if x[4]], all(not x[4] for x in s))
    pg = await page(1440, "reduce"); E = pg.evaluate
    final = None
    await E("capPick(%d)" % OPEN_I); y = await E(TOP); await pg.wait_for_timeout(500); final = await E(TOP)
    chk("reduced motion - the card below at its final place at once", [y, final], y == final)
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r350", "PASS" if ok else "FAIL")
asyncio.run(main())
