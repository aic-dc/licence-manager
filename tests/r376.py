import asyncio, json, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT375")
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R383'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-13'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Orbit Works'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; S.deployment.ai_capabilities=caps; caps.forEach(c=>{ if (c.supplier) c.supplier.ut74={R:true}; }); remember(); gateMoved(); goId('map');}"""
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

HITS = "[...document.querySelectorAll('#view .cmd .cmhit')].map(e=>e.classList.contains('cmsup')?'box:'+e.dataset.sup:'card:'+e.dataset.cap)"
PIECES = "[...document.querySelectorAll('#view .cmd .cmcap[data-cap]:not(.cmopencard), #view .cmd .cmsup[data-sup]')].map(e=>{const c=e.classList.contains('cmsup')?e:e.closest('.cmmid')||e; return [e.classList.contains('cmsup')?'box:'+e.dataset.sup:'card:'+e.dataset.cap, c.classList.contains('cmdim'), +getComputedStyle(c).opacity]})"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await page(b, w, caps94(), "R376", 900); E = pg.evaluate
      t = await E("[!!document.querySelector('#view .cmbar .cmfind'), (document.querySelector('#view .cmbar .cmfind')||{}).placeholder, [...document.querySelectorAll('#view .cmbar .cmflt button')].map(b=>b.textContent)]")
      chk("%d - the bar: Find, All 94, Still open 3" % w, t, t == [True, "Find an AI Capability or Supplier", ["All 94", "Still open 3"]])
      await pg.locator("#view .cmbar .cmfind").click(); await pg.keyboard.type("Hugging"); await pg.wait_for_timeout(700)
      hits = await E(HITS); pcs = await E(PIECES); found = await E("document.querySelector('#view .cmbar .cmfound').textContent")
      cards = [h for h in hits if h.startswith("card:")]
      chk("%d - typing Hugging: its group unfolds, 11 cards and Hugging Face's box outlined, 11 found" % w, [len(cards), [h for h in hits if h.startswith("box:")], found], len(cards) == 11 and [h for h in hits if h.startswith("box:")] == ["box:hugging face"] and found == "11 found")
      chk("%d - the rest dimmed to .28" % w, sum(1 for x in pcs if x[1]), all((x[0] in hits) != x[1] for x in pcs) and all(abs(x[2] - .28) < .01 for x in pcs if x[1]))
      t = await E("(()=>{const e=document.querySelector('#view .cmd .cmcur'), r=e&&e.getBoundingClientRect(); return e ? [e.dataset.cap||e.dataset.sup, r.top >= 0 && r.bottom <= innerHeight, getComputedStyle(e).outlineColor, getComputedStyle(e).outlineOffset] : null})()")
      chk("%d - the map scrolled to the first match, outlined in azure, offset 2 px" % w, t, t and t[1] and t[2] == "rgb(24, 95, 165)" and t[3] == "2px")
      first = t and t[0]
      if SHOT: await pg.screenshot(path=SHOT + "/376 - built, find Hugging, %d.png" % w)
      await pg.keyboard.press("Enter"); await pg.wait_for_timeout(500)
      t = await E("(()=>{const e=document.querySelector('#view .cmd .cmcur'); return e ? e.dataset.cap||e.dataset.sup : null})()"); chk("%d - Enter goes to the next" % w, [first, t], t and t != first)
      t = await E("document.querySelector('#view .cmbar').getBoundingClientRect().top")
      chk("%d - the bar stays at the top of the screen while the map scrolls" % w, round(t), abs(t) <= 1)
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500)
      t = await E("[document.querySelector('#view .cmbar .cmfind').value, document.querySelectorAll('#view .cmd .cmhit, #view .cmd .cmdim').length, !!document.querySelector('#view .cmfold[data-sup=\"hugging face\"]')]")
      chk("%d - Escape clears; the group folds back" % w, t, t == ["", 0, True])
      await pg.locator("#view .cmbar .cmfind").fill("mistral ái"); await pg.wait_for_timeout(600)
      t = await E("document.querySelector('#view .cmbar .cmfound').textContent"); chk("%d - case and accents ignored" % w, t, t == "9 found")
      await pg.locator("#view .cmbar .cmfind").fill(""); await pg.wait_for_timeout(400)
      t = await E("[document.querySelectorAll('#view .cmd .cmhit, #view .cmd .cmdim').length, !!document.querySelector('#view .cmfold[data-sup=\"mistral ai\"]')]"); chk("%d - emptied: nothing outlined or dimmed" % w, t, t == [0, True])
      await pg.locator("#view .cmbar .cmflt button[data-f='open']").click(); await pg.wait_for_timeout(300)
      pcs = await E(PIECES); lit = [x[0] for x in pcs if not x[1]]
      chk("%d - Still open: the pieces with the three open items stay, all others dimmed" % w, lit, sorted(lit) == sorted(["card:f1", "card:f15", "card:91"]))
      if SHOT: await E("document.querySelector('#view .cmw').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/376 - built, still open, %d.png" % w)
      await E("S.deployment.ai_capabilities[20].supplier.related_party=undefined; capsOf().filter(c=>c.supplied&&c.supplier.name==='Anthropic').forEach(c=>delete c.supplier.related_party); remember(); draw()"); await pg.wait_for_timeout(400)
      pcs = await E(PIECES); lit = [x[0] for x in pcs if not x[1]]
      chk("%d - Still open keeps a Supplier whose box has an open answer" % w, lit, "box:anthropic" in lit and "box:openai" not in lit)
      await pg.locator("#view .cmbar .cmflt button[data-f='all']").click(); await pg.wait_for_timeout(300)
      t = await E("document.querySelectorAll('#view .cmd .cmdim').length"); chk("%d - All: nothing dimmed" % w, t, t == 0)
      errs += pg.errs; await pg.close()
    pg = await page(b, 1440, caps94()[:9], "R376s"); t = await pg.evaluate("[!!document.querySelector('#view .cmbar .cmfind'), !!document.querySelector('#view .cmbar .cmvw')]")
    chk("1440 - nine Capabilities: no Find bar, the Map / List switch only", t, t == [False, True]); errs += pg.errs; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r376", "PASS" if ok else "FAIL")
asyncio.run(main())
