import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT375")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R383'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
SUPS = [("OpenAI", 14), ("Anthropic", 42), ("Mistral AI", 9), ("Cohere", 3), ("Google", 6), ("Hugging Face", 11)]
ROLES = ["Drafts replies", "Sorts tickets", "Summarises calls", "Reads invoices", "Translates notices", "Checks contracts", "Tags images", "Answers staff"]
def caps94():
  out = []; n = 0
  for s, k in SUPS:
    for j in range(k):
      out.append({"name": "%s model %d" % (s.split()[0], j + 1), "part": ROLES[n % len(ROLES)], "supplied": True, "supplier": {"name": s, "related_party": False, "has_own_licence": False}}); n += 1
  for j in range(8): out.append({"name": "Native tool %d" % (j + 1), "part": ROLES[j % len(ROLES)], "supplied": False})
  for i in (3, 30, 90): out[i]["part"] = ""
  return [{"name": "Moon Box", "part": "The Deliverable of this Deployment", "supplied": False}] + out
def many(n, k): return [{"name": "Capability %d" % i, "part": "Role %d" % i, "supplied": True, "supplier": {"name": "Supplier %d" % (i % k), "related_party": False, "has_own_licence": False}} for i in range(n)]
async def page(b, w, caps, tag, h=1000):
  pg = await b.new_page(viewport={"width": w, "height": h}); pg.errs = []; pg.on("pageerror", lambda e: pg.errs.append(str(e)[:300]))
  await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
  await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
  await pg.evaluate(SETUP.replace("S.delivIsAI=true", "S.delivIsAI=" + ("true" if caps and caps[0]["name"] == "Moon Box" else "false")).replace("'R383'", "'%s'" % tag), caps); await pg.wait_for_timeout(1200)
  return pg
async def reload(pg):
  await pg.evaluate("(async()=>{await saveNow(); await new Promise(r=>setTimeout(r,300)); await openLicence(S.id); goId('map')})()"); await pg.wait_for_timeout(900)

COUNT = "window._n=0; const _f=window.cmArrowsNow; window.cmArrowsNow=function(){ window._n++; return _f.apply(this, arguments); }; 0"
async def run(pg, act):
  E = pg.evaluate
  await E("window._an=0; const _a=Element.prototype.animate; Element.prototype.animate=function(k,o){ if (this.closest && this.closest('#view .cmw')) window._an++; return _a.call(this,k,o); }; 0")
  await pg.wait_for_timeout(300); await E("window._n=0; window._an=0; 0"); await E(act); await pg.wait_for_timeout(900)
  return await E("[window._an, window._n]")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for n, k, big in ((300, 60, True), (20, 4, False)):
      pg = await page(b, 1440, many(n, k), "R378"); E = pg.evaluate; await E(COUNT)
      t = await E("[document.querySelectorAll('#view .cmd .cmcap, #view .cmd .cmsup').length, cmBig()]")
      chk("%d Capabilities - pieces on the map, folded groups counting as one; more than 100" % n, t, t[1] == big and (t[0] > 100) == big)
      a = await run(pg, "capPick(7)"); chk("%d - opening a card: %s" % (n, "no animation, the connectors drawn once" if big else "animated, the connectors drawn every frame"), a, (a[0] == 0 and a[1] == 1) if big else (a[0] > 0 and a[1] > 3))
      a = await run(pg, "capClose()"); chk("%d - closing it: %s" % (n, "the same" if big else "animated"), a, (a[0] == 0 and a[1] == 1) if big else (a[0] > 0 and a[1] > 3))
      a = await run(pg, "supPick('supplier 3')"); chk("%d - a Supplier's box opening" % n, a, (a[0] == 0 and a[1] == 1) if big else a[0] > 0)
      a = await run(pg, "supClose()"); chk("%d - and closing" % n, a, (a[0] == 0 and a[1] == 1) if big else a[0] > 0)
      a = await run(pg, "cmFold('supplier 1', true)"); chk("%d - Show all: %s" % (n, "no glide" if big else "the cards below glide"), a, (a[0] == 0 and a[1] == 1) if big else a[0] > 0)
      a = await run(pg, "cmFold('supplier 1', false)"); chk("%d - Fold" % n, a, (a[0] == 0 and a[1] == 1) if big else a[0] > 0)
      t = await E("(()=>{cmArrowsNow(); return document.querySelectorAll('#view .cmd svg.cmlinks path.ln').length})()"); chk("%d - the connectors are there once settled" % n, t, t >= k)
      if SHOT and big: await E("document.querySelector('#view .cmw').scrollIntoView()"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/378 - built, 300 Capabilities, 1440.png")
      errs += pg.errs; await pg.close()
    if SHOT:
      pg = await page(b, 420, many(300, 60), "R378n"); await pg.evaluate("document.querySelector('#view .cmw').scrollIntoView()"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/378 - built, 300 Capabilities, 420.png"); errs += pg.errs; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r378", "PASS" if ok else "FAIL")
asyncio.run(main())
