import asyncio, json, re
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SRC = _os.path.join(_T, "..", "src")
SAY = "Not yet included in this version of the Licence Manager."
GONE = ["NOT_IN_VERSION", "allMissing0", "drawScopePrivate", "drawPrep", "drawNotes", "drawLaw", "scopeLayers", "scopeMissing", "prepMissing", "SCOPE_ROWS", '"layer-"', '"prep-"', 'id: "scope"', 'id: "notes"', 'id: "law"']
OLD = lambda i: i in ("scope", "notes", "law") or i.startswith("layer-") or i.startswith("prep-")
SETUP = """async(name)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle(name+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Transit'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; for (const l of ['R','S','G']) ensureP(l).core=true; remember(); gateMoved(); goId('agree');}"""
KEPT = {"scopeDocs": {"material": [{"title": "Meter readings, depot 2", "file": "m.pdf"}], "delivery": [{"title": "Service log"}]},
        "gFound": {"done": True, "how": "Articles, art. 7"}, "gCharter": {"0": True, "3": True}, "seen": {"notes": True, "law": True}}
KEPT_P = {"G": {"charter": {"title": "The Charter of the Transit Council", "date": "2026-11-30"}, "body": {"seats": "9"}}, "R": {"reviewer_kind": "An organization that is not a Related Party"}}
KEPT_D = {"shared_layers": [{"layer": "material", "shared_with": "The depot of the bus line", "how_divided": "By meter"}], "law_limits": [{"profile": "G", "limit": "How far the Body's part may be entrenched", "law": "Companies Act s. 33"}], "withheld": [{"profile": "O", "what": "Fare-evasion model thresholds", "command": "Police Act s. 4"}], "scope_documents": [{"title": "Network map", "layer": "delivery"}]}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    src = "".join(open(_os.path.join(SRC, f), encoding="utf-8").read() for f in ("manager.js", "manager.css", "tool.template.html", "build_tool.py"))
    build = open(PAGE, encoding="utf-8").read()
    chk("the source holds none of the shut steps' code", [w for w in GONE if w in src], not [w for w in GONE if w in src])
    chk("nor does the build", [w for w in GONE if w in build], not [w for w in GONE if w in build])
    chk("the notice is still in the build", build.count(SAY), build.count(SAY) == 1)
    async def page(w=1440):
      pg = await b.new_page(viewport={"width": w, "height": 1000}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); return pg
    pg = await page(); E = pg.evaluate
    await E(SETUP, "R327"); await pg.wait_for_timeout(500)
    ids = await E("steps().map(x=>x.id)"); chk("no step of Scope or Records among the steps", [i for i in ids if OLD(i)], not [i for i in ids if OLD(i)] and "agree" in ids and "declare" in ids)
    t = await E("[typeof drawScopePrivate, typeof drawPrep, typeof drawNotes, typeof drawLaw, typeof NOT_IN_VERSION, typeof allMissing0]"); chk("no box of those steps in the page", t, t == ["undefined"] * 6)
    t = await E("[...document.querySelectorAll('#steps li.grp')].map(g=>[g.firstChild.textContent.trim(), !!g.querySelector('.gclock'), !!g.querySelector('.glock:not(.gclock)'), (g.querySelector('.glock .lockcard')||{}).textContent || ''])")
    chk("the bands: the two shut names with the clock and the notice; Issue with its lock", t, [x for x in t if x[1]] == [["Deployment Scope", True, False, SAY], ["Records", True, False, SAY]] and any(x[0] == "Issue" and x[2] and "first edition" in x[3] for x in t))
    t = await E("[...document.querySelectorAll('#steps li')].map(li=>li.classList.contains('grp') ? '|' + li.firstChild.textContent.trim() : (li.querySelector('.t')||{}).textContent).join(' ')")
    chk("the bar in order", t, "Licence Page Carrying the Licence |Value Chain Component Map Downstream Operators |Deployment Scope Deployment Scope |Records Reciprocity record Sustainability record Governance record Licence Notes Limits of law |Issue" in t)
    t = await E("[...document.querySelectorAll('#steps li.later button')].map(b=>[b.dataset.name, b.getAttribute('aria-disabled'), b.disabled, getComputedStyle(b.querySelector('.n')).backgroundImage.includes('repeating-linear-gradient'), getComputedStyle(b.querySelector('.n')).backgroundImage.includes('url(')])")
    chk("their segments striped, without icon, each tip its full name", t, [x[0] for x in t] == ["Deployment Scope", "The reciprocity record", "The sustainability record", "The governance record", "Licence Notes", "Limits set by law and withholdings"] and all(x[1] is None and x[2] is False and x[3] and not x[4] for x in t))
    t = await E("[getComputedStyle(document.querySelector('.gclock')).color === getComputedStyle(document.querySelector('.glock:not(.gclock)')).color]"); chk("the clock in the lock's colour", t, t == [True])
    await pg.locator("#steps .grp .glock.gclock").first.focus(); await pg.wait_for_timeout(200)
    t = await E("(()=>{const c=document.querySelector('#steps .grp .glock.gclock .lockcard'); return [c.textContent, getComputedStyle(c).display!=='none']})()"); chk("the clock opens the notice", t, t == [SAY, True])
    await E("document.activeElement && document.activeElement.blur()")
    TOAST = "(()=>{const t=document.getElementById('toast'); return !!(t && t.classList.contains('on'))})()"
    for k in range(await E("document.querySelectorAll('#steps li.later button').length")):
      await pg.locator("#steps li.later button").nth(k).click(force=True); await pg.wait_for_timeout(120)
      t = await E("[S.at, %s]" % TOAST)
      if t != ["vend", False]: chk("a click on a later segment (%d) - the closing screen (519)" % k, t, False)
      await E("goId('agree')"); await pg.wait_for_timeout(120)
    print("a click on each later segment: the closing screen (519), no notice")
    await pg.locator("#steps li.grp", has_text="Records").click(position={"x": 5, "y": 5}); await pg.wait_for_timeout(200)
    t = await E("[S.at, %s]" % TOAST); chk("a click on the Records band - the closing screen (519)", t, t == ["vend", False]); await E("goId('agree')"); await pg.wait_for_timeout(150)
    for i in ("scope", "layer-material", "prep-G", "notes", "law"):
      await E("goId('%s')" % i); await pg.wait_for_timeout(80)
      t = await E("[S.at, canGo('%s')]" % i)
      if t != ["agree", False]: chk("goId " + i, t, False)
    print("goId of each old step id: stays at agree")
    await E("S.at=steps()[steps().findIndex(x=>x.id==='declare')-1].id; draw()"); await pg.wait_for_timeout(200)
    t = await E("[S.at, (document.querySelector('#view .nav .dk.n .nm') || {}).textContent || null, !!document.querySelector('#view .nav .dk.b'), vEndOK()]"); chk("the last Value Chain step's foot (Downstream Operators here): the closing screen next (519), a step back", t, t == ["dnop", "End of this version" if t[3] else None, True, t[3]])
    await E("S.at='agree'; draw()"); await pg.wait_for_timeout(200)
    t = await E("[allMissing().filter(x=>!steps().some(s=>s.id===x[0]) && !['declare','scan','decl','publish'].includes(x[0])).map(x=>x[0]), todoItems().filter(x=>/^(scope|layer-|prep-|notes|law)/.test(x[0])).length]"); chk("nothing counted for a step that is not there", t, t == [[], 0])
    code = await E("idCode(S.id)")
    for slug in ("governance-record", "deployment-scope", "licence-notes", "limits-of-law", "material"):
      await pg.goto("http://localhost:9/m.html#/x-%s/%s" % (code, slug)); await pg.wait_for_timeout(1200)
      t = await E("[HOME, S && S.at, steps().some(x=>x.id===S.at), %s]" % TOAST); chk("an address into " + slug + " - opens the licence at a step it has, no notice", t, t[0] is False and t[2] is True and not OLD(t[1] or "") and t[3] is False)
    await pg.close()

    pg = await page(); E = pg.evaluate
    await E(SETUP, "R327b"); await pg.wait_for_timeout(500)
    async def put(issued):
      return await E("""async([kept, kp, kd, issued])=>{ Object.assign(S, JSON.parse(JSON.stringify(kept))); for (const l in kp) S.profiles[l] = JSON.parse(JSON.stringify(kp[l])); Object.assign(S.deployment, JSON.parse(JSON.stringify(kd)));
        if (issued) { S.mode='issued'; S.decl.signed.date='2026-12-09'; S.published='2026-12-09'; S.issued={on:'2026-12-09'}; S.at='due'; }
        await saveNow(); const id=S.id; await goHome(); return [id, await (await store.read(id, WORK)).text()]; }""", [KEPT, KEPT_P, KEPT_D, issued])
    def parts(txt):
      o = json.loads(txt); return [json.dumps(o.get(k), separators=(",", ":"), ensure_ascii=False) for k in KEPT] + [json.dumps(o["profiles"].get(l), separators=(",", ":"), ensure_ascii=False) for l in KEPT_P] + [json.dumps(o["deployment"].get(k), separators=(",", ":"), ensure_ascii=False) for k in KEPT_D]
    for issued in (False, True):
      lab = "stored as issued" if issued else "being prepared"
      lid, before = await put(issued)
      chk("the file " + lab + " holds the Scope, Charter and Records entries", [x for x in parts(before) if x == "null"], "null" not in parts(before) and ('"mode":"issued"' in before) == issued)
      await E("openLicence(%s)" % json.dumps(lid)); await pg.wait_for_timeout(1500)
      t = await E("[S.mode, steps().map(x=>x.id).includes('agree'), steps().map(x=>x.id).includes('due'), document.querySelector('.rail').classList.contains('issued'), !!document.querySelector('#steps .gclock')]")
      chk(lab + ": opens as being prepared, the shut bands shown", t, t == ["preparing", True, False, False, True])
      now = await E("async(id)=>await (await store.read(id, WORK)).text()", lid); chk(lab + ": its file unchanged by opening", now == before or [(k, json.loads(before).get(k), json.loads(now).get(k)) for k in set(json.loads(before)) | set(json.loads(now)) if json.loads(before).get(k) != json.loads(now).get(k)], now == before)
      t = await E("[S.scopeDocs.material[0].title, S.profiles.G.charter.title, S.deployment.shared_layers[0].shared_with]"); chk(lab + ": the entries are there in the page", t, t == ["Meter readings, depot 2", "The Charter of the Transit Council", "The depot of the bus line"])
      if issued:
        for st in await E("steps().map(x=>x.id).filter(canGo)"):
          await E("goId('%s')" % st); await pg.wait_for_timeout(150)
        await E("goHome()"); await pg.wait_for_timeout(600)
        now = await E("async(id)=>await (await store.read(id, WORK)).text()", lid); chk(lab + ": through every open step and home again, its file still unchanged", now == before, now == before)
        await E("openLicence(%s)" % json.dumps(lid)); await pg.wait_for_timeout(1200)
      await E("goId('ident')"); await pg.wait_for_timeout(300)
      nm = "Transit South" if issued else "Transit North"; k = await E("[...document.querySelectorAll('#view textarea')].findIndex(t=>t.value===S.decl.entries.deliverable)")
      f = pg.locator("#view textarea").nth(k); await f.fill(nm); await f.press("Tab"); await pg.wait_for_timeout(300); await E("saveNow()"); await pg.wait_for_timeout(400)
      after = await E("async(id)=>{const f=(await store.read(id, WORK)) || null; return f ? await f.text() : (await store.list()).map(x=>x.id).join('|')}", lid)
      if not after.startswith("{"):
        lid2 = await E("S.id"); after = await E("async(id)=>await (await store.read(id, WORK)).text()", lid2)
      o = json.loads(after)
      chk(lab + ": the edit saved", o["decl"]["entries"]["deliverable"], o["decl"]["entries"]["deliverable"] == nm)
      pb, pa = parts(before), parts(after)
      chk(lab + ": every Scope, Charter and Records entry kept byte for byte", [i for i in range(len(pb)) if pb[i] != pa[i] or pa[i] not in after], pb == pa and all(x in after for x in pa))
      if issued:
        ob = json.loads(before)
        chk("stored as issued: after the edit the file is being prepared, the issue's own entries kept", [o.get("mode"), o.get("issued"), o.get("published"), o["decl"]["signed"].get("date")], [o.get("mode"), o.get("issued"), o.get("published"), o["decl"]["signed"].get("date")] == ["preparing", ob["issued"], ob["published"], ob["decl"]["signed"]["date"]])
      await E("goHome()"); await pg.wait_for_timeout(300)
    await pg.close()
    print("errors:", errs); print("r327", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
