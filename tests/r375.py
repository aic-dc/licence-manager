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

FOLDS = "[...document.querySelectorAll('#view .cmd .cmfold')].map(e=>[e.dataset.sup, e.querySelector('.k').textContent, e.querySelector('.nm').textContent, e.querySelector('.cmshow').textContent, (e.querySelector('.cmfop')||{}).textContent||''])"
CARDS = lambda k: "[...document.querySelectorAll('#view .cmd .cmcap[data-sup=\"%s\"]:not(.cmfold)')].length" % k
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await page(b, w, caps94(), "R375"); E = pg.evaluate
      t = await E("capsOf().length"); chk("%d - the map holds 94 Capabilities" % w, t, t == 94)
      t = await E(FOLDS)
      chk("%d - the groups of 14, 42, 9, 6 and 11 folded, each into one card" % w, [x[0] for x in t], [x[0] for x in t] == ["openai", "anthropic", "mistral ai", "google", "hugging face"])
      chk("%d - a folded card: the count and Supplier, the first three names, Show all, the open items in red" % w, t[:2], t[0] == ["openai", "14 AI Capabilities from OpenAI", "OpenAI model 1, OpenAI model 2, OpenAI model 3 …", "Show all 14", " · 1 still open"] and t[1][4] == " · 1 still open" and t[2][4] == "")
      t = await E("[" + CARDS("cohere") + ", " + CARDS("openai") + ", getComputedStyle(document.querySelector('#view .cmfold .cmfop')).color]")
      chk("%d - the group of 3 shown whole; none of a folded group's cards shown" % w, t, t == [3, 0, "rgb(180, 35, 24)"])
      t = await E("(()=>{cmArrowsNow(); return Object.keys(cmBr).filter(x=>/^f\\d+$/.test(x)).map(x=>cmBr[x].sup + ' > ' + document.querySelector('#view .cmd .cmcap[data-cap=\"' + x + '\"]').dataset.sup)})()")
      chk("%d - each folded Supplier's line ends at its folded card" % w, t, sorted(t) == sorted([k + " > " + k for k in ["openai", "anthropic", "mistral ai", "google", "hugging face"]]))
      if SHOT: await E("document.querySelector('#view .cmw').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/375 - built, folded, %d.png" % w)
      await E("window._anim=[]; const _a=Element.prototype.animate; Element.prototype.animate=function(k,o){ window._anim.push([this.className, JSON.stringify(k[0])]); return _a.call(this,k,o); }; 0")
      await pg.locator("#view .cmfold[data-sup='google'] .cmshow").click(); await pg.wait_for_timeout(100)
      t = await E("[window._anim.filter(a=>/translateY/.test(a[1])).length, window._anim.filter(a=>/cmmid/.test(a[0])&&/translateY/.test(a[1])).length]")
      chk("%d - Show all: the cards below glide" % w, t, t[0] > 0 and t[1] > 0)
      await pg.wait_for_timeout(500)
      t = await E("(()=>{const cs=[...document.querySelectorAll('#view .cmd .cmcap[data-sup=\"google\"]:not(.cmfold)')], l=document.querySelector('#view .cmd .cmfoldlk[data-fold=\"google\"]'); if(!l) return null; const last=cs[cs.length-1].getBoundingClientRect(), lr=l.getBoundingClientRect(); return [cs.length, l.textContent, lr.top >= last.bottom - 1, Math.abs(lr.left - last.left) < 30, S.cmShown]})()")
      chk("%d - Show all unfolds the group in place; Fold under its last card; remembered" % w, t, t and t[0] == 6 and t[1] == "Fold" and t[2] and t[3] and t[4] == ["google"])
      await reload(pg)
      t = await E("[" + CARDS("google") + ", !!document.querySelector('#view .cmfold[data-sup=\"google\"]'), S.cmShown]"); chk("%d - after a reload, still shown" % w, t, t == [6, False, ["google"]])
      await pg.locator("#view .cmfoldlk[data-fold='google']").click(); await pg.wait_for_timeout(600)
      t = await E("[" + CARDS("google") + ", !!document.querySelector('#view .cmfold[data-sup=\"google\"]'), S.cmShown === undefined, document.activeElement && document.activeElement.classList.contains('cmshow')]")
      chk("%d - Fold folds it again, focus on its Show all" % w, t, t == [0, True, True, True])
      await reload(pg)
      t = await E("[" + CARDS("google") + ", !!document.querySelector('#view .cmfold[data-sup=\"google\"]')]"); chk("%d - after a reload, still folded" % w, t, t == [0, True])
      await E("capPick(48)"); await pg.wait_for_timeout(700)
      t = await E("[!!document.querySelector('#view .cmopen'), !document.querySelector('#view .cmfold[data-sup=\"anthropic\"]'), S.cmShown === undefined]")
      chk("%d - opening a folded Capability (from the open items) shows its group while it is open" % w, t, t == [True, True, True])
      await E("capClose()"); await pg.wait_for_timeout(700)
      t = await E("!!document.querySelector('#view .cmfold[data-sup=\"anthropic\"]')"); chk("%d - closed, the group folds back" % w, t, t)
      errs += pg.errs; await pg.close()
    # the Deliverable is never folded into a group
    s = open(os.path.join(_T, "r383.py")).read(); import re
    pg = await b.new_page(viewport={"width": 1440, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    A = {"name": "Anthropic", "related_party": False, "has_own_licence": False}
    caps = [{"name": "Moon Box", "part": "x", "supplied": True, "supplier": dict(A)}] + [{"name": "Star %d" % i, "part": "Lights", "supplied": True, "supplier": dict(A)} for i in range(4)]
    await pg.evaluate(SETUP.replace("'R383'", "'R375d'"), caps); await pg.wait_for_timeout(1200)
    t = await pg.evaluate("[!!document.querySelector('#view .cmmid.isdeliv .cmcap.deliv'), (document.querySelector('#view .cmfold .k')||{}).textContent, document.querySelector('#view .cmfold') && document.querySelector('#view .cmfold').dataset.is]")
    chk("1440 - the Deliverable's card stands outside its Supplier's folded group", t, t == [True, "4 AI Capabilities from Anthropic", "1,2,3,4"])
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r375", "PASS" if ok else "FAIL")
asyncio.run(main())
