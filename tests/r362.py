import asyncio, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
CHECK = re.search(r'CHECK = r"""(.*?)"""', open(_os.path.join(_T, "r352.py")).read(), re.S).group(1)
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R362'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
WORDS = "Reads every sorted parcel, weighs it against the manifest, flags the ones that do not match, writes a short note for the night shift, and sends the flagged parcels back to the dock with the reason printed on a label that the drivers can read in poor light without stopping the line"
LONG = (WORDS + " " + WORDS)[:300]
LONGNAME = "The Parcel Reader and Manifest Checker of the Northern Sorting Hall, Second Floor"
A = {"name": "Anthropic", "has_own_licence": False}; C = {"name": "Capgemini", "related_party": True, "has_own_licence": False}
CAPS = [{"name": "Moon Box", "part": LONG, "supplied": True, "supplier": dict(A)}, {"name": "Short", "part": "One line", "supplied": True, "supplier": dict(A)}, {"name": "Long", "part": LONG, "supplied": True, "supplier": dict(A)},
        {"name": "Native Short", "part": "One line", "supplied": False}, {"name": "Native Long", "part": LONG, "supplied": False}, {"name": LONGNAME, "part": LONG, "supplied": True, "supplier": dict(C)}]
SHOTCAPS = CAPS
CARD = """(n=>{const c=[...document.querySelectorAll('#view .cmd .cmcap:not(.cmopencard)')].find(x=>x.querySelector('.nm')&&x.querySelector('.nm').textContent===n), pt=c.querySelector('.cmtx>.pt')||c.querySelector('.cmdhalf>.pt'), nm=c.querySelector('.cmtx>.nm'), lh=parseFloat(getComputedStyle(pt).lineHeight); return {h: c.getBoundingClientRect().height, lh, lines: Math.round(pt.getBoundingClientRect().height/lh), text: pt.textContent, title: pt.title, cut: pt.scrollHeight>pt.clientHeight+1, ell: getComputedStyle(pt).webkitLineClamp, nmClamp: getComputedStyle(nm).webkitLineClamp, nmWhole: nm.scrollHeight<=nm.clientHeight+1}})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(width):
      pg = await b.new_page(viewport={"width": width, "height": 1500}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
      await pg.evaluate(SETUP, CAPS); await pg.wait_for_timeout(700); return pg
    for w in (1440, 420):
      pg = await page(w); E = pg.evaluate
      for short, long in (("Short", "Long"), ("Native Short", "Native Long")):
        s, l = await E(CARD + "(%r)" % short), await E(CARD + "(%r)" % long)
        chk("%d - %s, a 300-character role, no taller than %s by more than one line" % (w, long, short), [round(s["h"], 1), round(l["h"], 1), l["lh"], l["lines"]], l["h"] - s["h"] <= l["lh"] + 0.5 and l["lines"] == 2 and s["lines"] == 1)
        chk("%d - %s's role cut at two lines with an ellipsis, its text whole, the full role in its title" % (w, long), [l["cut"], l["ell"], len(l["text"]), l["title"] == LONG], l["cut"] and l["ell"] == "2" and l["text"] == LONG and l["title"] == LONG)
      d = await E(CARD + "('Moon Box')")
      chk("%d - a supplied Deliverable: its role in the yellow half, two lines at most, whole in the text and the title" % w, [d["lines"], d["cut"], d["text"] == LONG, d["title"] == LONG], d["lines"] <= 2 and d["cut"] and d["text"] == LONG and d["title"] == LONG)
      n = await E(CARD + "(%r)" % LONGNAME)
      chk("%d - a long name is not cut" % w, [n["nmClamp"], n["nmWhole"]], n["nmClamp"] in ("none", "", None) and n["nmWhole"])
      t = await E("(()=>{const e=[...document.querySelectorAll('#view .cmd .cmsup:not(.cmsupopen) .cmtx>.nm')][0]; return getComputedStyle(e).webkitLineClamp})()")
      chk("%d - Supplier names keep their three-line clamp" % w, t, t == "3")
      bad = await E(CHECK); chk("%d - the connectors pass" % w, bad, bad == [])
      await E("capPick(2)"); await pg.wait_for_timeout(300)
      t = await E("document.querySelector('#view .cmopen input.cmhf.pt, #view .cmopen textarea.cmhf.pt').value")
      chk("%d - the open card's role field holds it all" % w, len(t), t == LONG)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r362", "PASS" if ok else "FAIL")
asyncio.run(main())
