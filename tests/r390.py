import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R390'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os
SHOT = os.environ.get("SHOT390")
R = "(e=>{if(!e) return null; const r=e.getBoundingClientRect(); return [r.left+scrollX, r.top+scrollY, r.right+scrollX, r.bottom+scrollY]})"
BOX = lambda k: "document.querySelector('#view .cmd>.cmsup[data-sup=\"%s\"]')" % k
def near(a, b): return a and b and all(abs(x - y) <= 2 for x, y in zip(a, b))
def inside(a, u): return a and a[0] >= u[0] - 2 and a[1] >= u[1] - 2 and a[2] <= u[2] + 2 and a[3] <= u[3] + 2
def union(a, b): return [min(a[0], b[0]), min(a[1], b[1]), max(a[2], b[2]), max(a[3], b[3])]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w, sc in ((1440, 0), (960, 0), (420, 0), (1440, 300)):
      pg = await b.new_page(viewport={"width": w, "height": 900}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(600); E = pg.evaluate
      last = await E("[...document.querySelectorAll('#view .cmd>.cmsup[data-sup]')].pop().dataset.sup")
      for k in ("anthropic", last):
        W = "%d%s, %s" % (w, " scrolled %d" % sc if sc else "", k)
        await E("window.scrollTo(0,%d)" % sc); await pg.wait_for_timeout(150)
        c0 = await E(R + "(" + BOX(k) + ")")
        await E("supPick('%s')" % k); await E("document.getAnimations().forEach(a=>a.pause())")
        fr = []
        for t in range(0, 361, 36): await E("document.getAnimations().forEach(a=>{a.currentTime=%d})" % t); fr.append(await E(R + "(document.querySelector('#view .cmsupopen'))"))
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(600)
        o1 = await E(R + "(document.querySelector('#view .cmsupopen'))"); u = union(c0, o1)
        chk(W + " - opening: starts on the closed box, ends on the open box, never outside the two", [c0, fr[0], fr[-1], o1], near(fr[0], c0) and near(fr[-1], o1) and all(inside(f, u) for f in fr))
        await E("supClose()"); await E("document.getAnimations().forEach(a=>a.pause())")
        fr = []; hid = []
        for t in range(0, 361, 36):
          await E("document.getAnimations().forEach(a=>{a.currentTime=%d})" % t)
          fr.append(await E(R + "(document.querySelector('#view .cmghost:not(.cmveil)'))")); hid.append(await E("[getComputedStyle(" + BOX(k) + ").visibility, " + R + "(" + BOX(k) + ")]"))
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(500)
        c1 = await E(R + "(" + BOX(k) + ")"); u = union(o1, c1)
        chk(W + " - closing: starts on the open box, ends on the closed box in its slot, never outside the two", [o1, fr[0], fr[-1], c1], near(fr[0], o1) and near(fr[-1], c1) and all(inside(f, u) for f in fr))
        await E("supPick('%s')" % k); await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(600)
        await E("supClose()"); await E("document.getAnimations().forEach(a=>a.pause()); document.getAnimations().forEach(a=>{a.currentTime=300})")
        hv = await E("(()=>{const g=document.querySelector('#view .cmghost:not(.cmveil)'); if(!g) return null; const op=e=>{let o=1; for(let x=e; x&&x!==g.parentElement; x=x.parentElement) o*=+getComputedStyle(x).opacity; return Math.round(o*100)/100}; return [op(g.querySelector('.cmsohead .k')), op(g.querySelector('.nm')), op(g.querySelector('.cmclose')), op(g.querySelector('.cmsoq'))]})()")
        chk(W + " - late in the closing the kind and name still show, Close and the body faded", hv, hv and hv[0] == 1 and hv[1] == 1 and hv[2] < .2 and hv[3] < .2)
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(500)
        chk(W + " - the slot's box hidden only while the moving box covers it", [h[0] for h in hid], all(h[0] == "visible" or inside(h[1], f) for h, f in zip(hid, fr)))
        if SHOT and w in (1440, 420) and not sc and k == "anthropic":
          await E("supPick('%s')" % k); await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(600)
          await E("supClose()"); await E("document.getAnimations().forEach(a=>a.pause())")
          d = await E("(()=>{const r=document.querySelector('#view .cmghost:not(.cmveil)').getBoundingClientRect(); const x=Math.max(0,r.left-30), y=Math.max(0,r.top-30); return {x, y, width:Math.min(innerWidth-x, r.width+300), height:Math.min(innerHeight-y, r.height+60)}})()")
          for n, t in enumerate((0, 72, 144, 216, 288, 360)):
            await E("document.getAnimations().forEach(a=>{a.currentTime=%d})" % min(t, 359)); await pg.screenshot(path=SHOT + "/_390f%d_%d.png" % (w, n), clip=d)
          await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(500)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r390", "PASS" if ok else "FAIL")
asyncio.run(main())
