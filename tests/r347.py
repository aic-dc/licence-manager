import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R347'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, [{"name": "Translator", "part": "Translates manuals", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "watch_page": True, "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Fault predictor", "part": "Flags pumps", "supplied": False}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await E("readParties([S.deployment.ai_capabilities[0].supplier])"); await pg.wait_for_timeout(900)
    KEEP = ["with its Deployment Matrix, as published at", "graphical form of the Deployment Matrix (UT.1.3)"]
    strip = "t => " + json.dumps(KEEP) + ".reduce((a, k) => a.split(k).join(''), t)"
    found = {}; seen = []
    ids = await E("[...new Set([...document.querySelectorAll('#steps [data-step]')].map(b=>b.dataset.step).concat(['ident','deployer','caps','recip','rev','choose','params','map','agree','declare','scan','decl','publish']))]")
    for sid in ids:
      try: await E("goId(%s)" % json.dumps(sid)); await pg.wait_for_timeout(250)
      except Exception: continue
      at = await E("S.at")
      if at in seen: continue
      seen.append(at)
      await E("document.querySelectorAll('#view details').forEach(d=>d.open=true)")
      if at == "map": await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
      t = await E("(" + strip + ")(document.querySelector('#view').innerText + ' ' + [...document.querySelectorAll('#view [aria-label]')].map(e=>e.getAttribute('aria-label')).join(' '))")
      if "Deployment Matrix" in t or "Deployment matrix" in t: found[at] = t[max(0, t.find("eployment")-80):t.find("eployment")+60]
      if at == "map": await E("capClose()")
    print("steps read:", len(seen), seen)
    chk("no user-facing Deployment Matrix on any open step", found, not found and len(seen) >= 10)
    t = await E("(()=>{ try { return pageHTML(record(), {}, '', {}); } catch (e) { return 'ERR ' + e.message; } })()")
    t2 = await E("(" + strip + ")(" + json.dumps(t) + ")")
    chk("the printed licence page - no Deployment Matrix", [t[:4], "Deployment Matrix" in t2 or "Deployment matrix" in t2], not t.startswith("ERR") and "Deployment Matrix" not in t2 and "Deployment matrix" not in t2)
    t = await E("(()=>{ try { return notationHTML((S.decl && S.decl.universal_terms) || REL.universal_terms); } catch (e) { return 'ERR ' + e.message; } })()")
    t2 = await E("(" + strip + ")(" + json.dumps(t) + ")")
    chk("the notation page - The Licence Matrix, no Deployment Matrix but the UT.1.3 footer", [t[:4], "The Licence Matrix" in t], not t.startswith("ERR") and "The Licence Matrix" in t and "Deployment Matrix" not in t2)
    import subprocess
    d = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "published-forms", "src/forms"], cwd=_os.path.join(_T, "..")).returncode
    chk("the Published Forms byte for byte unchanged", d, d == 0)
    print("errors:", errs); print("r347", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
