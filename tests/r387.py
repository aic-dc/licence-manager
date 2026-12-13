import asyncio, json
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R387'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}; O = {"name": "OpenAI", "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": "Supplied as the Deliverable", "supplied": True, "supplier": dict(A)}, {"name": "Sun Box", "part": "Lights the yard", "supplied": True, "supplier": dict(A)}, {"name": "Trash Sorter", "part": "Sorts the waste", "supplied": False},
        {"name": "Control Plane", "part": "Runs the fleet", "supplied": True, "supplier": dict(C)}, {"name": "Astral Plane", "part": "Plans the routes", "supplied": True, "supplier": dict(C)}, {"name": "Chat GPT", "part": "Answers the public", "supplied": True, "supplier": dict(O)}]
import os
SHOT = os.environ.get("SHOT387")
Q = "(q=>{const c=document.querySelector(q), r=c.getBoundingClientRect(), o={}; for (const k of ['.k','.nm','.pt','.cmclose']) { const e=c.querySelector(k); if(!e) continue; const s=getComputedStyle(e), b=e.getBoundingClientRect(); o[k]={left: Math.round((b.left-r.left)*2)/2, top: Math.round(b.top-r.top), right: Math.round(r.right-b.right), mid: Math.round(b.left+b.width/2-r.left), align: s.textAlign, font: [s.fontFamily, s.fontSize, s.fontWeight]}; } o.w=Math.round(r.width); return o})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); E = pg.evaluate
      for cap in (1, 2):
        c = await E(Q + "('#view .cmcap[data-cap=\"%d\"]')" % cap)
        await E("capPick(%d)" % cap); await E("document.getAnimations().forEach(a=>{a.pause(); a.currentTime=180})")
        m = await E(Q + "('#view .cmopencard')")
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(500)
        o = await E(Q + "('#view .cmopencard')")
        same = all(abs(x[".nm"]["left"] - c[".nm"]["left"]) <= 1 for x in (m, o)) and c[".nm"]["font"] == m[".nm"]["font"] == o[".nm"]["font"]
        chk("%d, card %d - the name at the same left offset and face closed, mid-motion and open" % (w, cap), [c[".nm"]["left"], m[".nm"]["left"], o[".nm"]["left"], o[".nm"]["font"]], same)
        chk("%d, card %d - kind, name and role left-aligned at that offset" % (w, cap), [[o[k]["left"], o[k]["align"]] for k in (".k", ".nm", ".pt")], all(abs(o[k]["left"] - c[".nm"]["left"]) <= 1 and o[k]["align"] in ("left", "start") for k in (".k", ".nm", ".pt")) and o[".k"]["font"][1] == "10.5px" and o[".pt"]["font"][1] == "13px")
        chk("%d, card %d - Close in the head's right part, top-aligned with the kind" % (w, cap), [o[".cmclose"]["mid"], o["w"], o[".cmclose"]["top"], o[".k"]["top"]], o[".cmclose"]["mid"] > o["w"] * .75 and abs(o[".cmclose"]["top"] - o[".k"]["top"]) <= 2)
        if SHOT and cap == 1: await pg.locator("#view .cmd").screenshot(path=SHOT + "/387 - built, %d.png" % w)
        await E("capClose()"); await pg.wait_for_timeout(100)
        await E("document.getAnimations().forEach(a=>{a.pause(); a.currentTime=180})")
        g = await E(Q + "('#view .cmghost.cmopencard, #view .cmopencard.cmghost')")
        chk("%d, card %d - closing: the name still at that offset mid-motion" % (w, cap), g[".nm"]["left"], abs(g[".nm"]["left"] - c[".nm"]["left"]) <= 1)
        await E("document.getAnimations().forEach(a=>a.finish())"); await pg.wait_for_timeout(500)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r387", "PASS" if ok else "FAIL")
asyncio.run(main())
