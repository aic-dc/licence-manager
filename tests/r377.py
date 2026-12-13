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

ROWS = "[...document.querySelectorAll('#view .cmlist tbody tr')].filter(r=>!r.hidden).map(r=>[...r.children].map(c=>c.textContent))"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await page(b, w, caps94(), "R377", 900); E = pg.evaluate
      await E("S.deployment.ai_capabilities[1].supplier.has_own_licence=true; S.deployment.ai_capabilities[1].supplier.hand_matrix={R:{core:true}}; remember(); draw()"); await pg.wait_for_timeout(300)
      await pg.locator("#view .cmbar .cmvw button[data-v='list']").click(); await pg.wait_for_timeout(500)
      t = await E("[S.cmView, [...document.querySelectorAll('#view .cmlist thead th')].map(t=>t.querySelector('button').childNodes[0].textContent), document.querySelectorAll('#view .cmlist tbody tr').length, !!document.querySelector('#view .cmd')]")
      chk("%d - List: one row per Capability, the eight columns; the map gone" % w, t, t[0] == "list" and t[1] == ["AI Capability", "Its role", "Comes from", "Supplier", "Related Party", "AIC-DC licence", "Licence Matrix", "Still open"] and t[2] == 94 and not t[3])
      r = await E(ROWS)
      chk("%d - a row reads its Capability" % w, r[1], r[1][:6] == ["OpenAI model 1", "Drafts replies", "Upstream Supplier", "OpenAI", "No", "Yes"] and r[1][6].startswith("AIC-DC-R"))
      chk("%d - the open items in the red column" % w, [r[4][7], r[0][7]], r[4][7] == "its role" and r[0][7] == "")
      t = await E("[getComputedStyle(document.querySelector('#view .cmlist tbody tr:nth-child(2) td.mono')).fontFamily, getComputedStyle(document.querySelector('#view .cmlist td.cmlop')).color]")
      chk("%d - the code in the mono face, the open items in red" % w, t, "Mono" in t[0] and t[1] == "rgb(180, 35, 24)")
      if SHOT: await E("document.querySelector('#view .cmw').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/377 - built, list, %d.png" % w)
      await pg.locator("#view .cmlist th button[data-c='sup']").click(); await pg.wait_for_timeout(400)
      sups = [x[3] for x in await E(ROWS)]; srt = sorted(sups, key=lambda x: x.lower())
      chk("%d - a click on Supplier sorts by it" % w, [sups[0], sups[9], sups[-1]], sups == srt and await E("document.querySelector('#view .cmlist th[aria-sort]').getAttribute('aria-sort')") == "ascending")
      await pg.locator("#view .cmlist th button[data-c='sup']").click(); await pg.wait_for_timeout(400)
      sups = [x[3] for x in await E(ROWS)]; chk("%d - again: descending" % w, [sups[0], sups[-1]], sups == sorted(sups, key=lambda x: x.lower(), reverse=True))
      t = await E("(()=>{const w=document.querySelector('#view .cmlist'); w.scrollTop=1200; return new Promise(r=>setTimeout(()=>{const th=w.querySelector('thead th').getBoundingClientRect(), wr=w.getBoundingClientRect(); r([Math.round(th.top-wr.top), w.scrollTop>0])},100))})()")
      chk("%d - the header kept in view while the list scrolls" % w, t, abs(t[0]) <= 2 and t[1])
      if w == 420:
        t = await E("(()=>{const w=document.querySelector('#view .cmlist'); w.scrollLeft=300; const f=w.querySelector('tbody tr th').getBoundingClientRect(), wr=w.getBoundingClientRect(); return [w.scrollWidth > w.clientWidth, w.scrollLeft > 0, Math.round(f.left - wr.left)]})()")
        chk("420 - the table scrolls sideways in its frame; the first column stays", t, t[0] and t[1] and abs(t[2]) <= 2)
      await pg.locator("#view .cmbar .cmfind").fill("Hugging"); await pg.wait_for_timeout(500)
      t = [await E("document.querySelectorAll('#view .cmlist tbody tr:not([hidden])').length"), await E("document.querySelector('#view .cmbar .cmfound').textContent")]
      chk("%d - Find applies to the list" % w, t, t == [11, "11 found"])
      await pg.locator("#view .cmbar .cmfind").fill(""); await pg.locator("#view .cmbar .cmflt button[data-f='open']").click(); await pg.wait_for_timeout(300)
      t = await E("document.querySelectorAll('#view .cmlist tbody tr:not([hidden])').length"); chk("%d - Still open applies to the list" % w, t, t == 3)
      await pg.locator("#view .cmbar .cmflt button[data-f='all']").click(); await pg.wait_for_timeout(200)
      await reload(pg)
      t = await E("[S.cmView, !!document.querySelector('#view .cmlist')]"); chk("%d - the view last used is remembered" % w, t, t == ["list", True])
      i = await E("(()=>{const r=[...document.querySelectorAll('#view .cmlist tbody tr')].find(r=>r.children[0].textContent==='Anthropic model 20'); return +r.dataset.cap})()")
      await pg.locator("#view .cmlist tbody tr[data-cap='%d'] > th" % i).click(); await pg.wait_for_timeout(900)
      t = await E("[S.cmView || 'map', capSel, !!document.querySelector('#view .cmd .cmopen'), (document.querySelector('#view .cmopen .cmhf.nm')||{}).value]")
      chk("%d - a click on a row switches to the map with that card open" % w, t, t == ["map", i, True, "Anthropic model 20"])
      await E("capClose()"); await pg.wait_for_timeout(600)
      await pg.locator("#view .cmbar .cmvw button[data-v='list']").click(); await pg.wait_for_timeout(400)
      await pg.locator("#view .cmlist tbody tr[data-cap='%d'] .cmls" % i).click(); await pg.wait_for_timeout(900)
      t = await E("[S.cmView || 'map', supSel, !!document.querySelector('#view .cmsupopen')]"); chk("%d - from the Supplier cell, its box opens" % w, t, t == ["map", "anthropic", True])
      errs += pg.errs; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r377", "PASS" if ok else "FAIL")
asyncio.run(main())
