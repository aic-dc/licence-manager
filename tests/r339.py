import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R339'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
SHOTS = _os.path.join(_T, "shots")
DM = """(()=>{const d=document.querySelector('#view .cmd').getBoundingClientRect(), out={};
  document.querySelectorAll('#view .cmd>.cmsup').forEach(s=>{const r=s.getBoundingClientRect(), k=s.dataset.sup, ln=document.querySelector('#view svg.cmlinks path.ln[data-sup="'+k+'"]'), to=ln.dataset.to.split(' '), nx=ln.nextElementSibling, ends=[]; let e=nx; while(e && !e.classList.contains('ln')){ends.push(e); e=e.nextElementSibling;}
    const geo=p=>{const n=p.getAttribute('d').match(/-?[\\d.]+/g).map(Number); return {xs:[n[0],n[2],n[4],n[6]].filter(x=>x!==undefined), ys:[n[1],n[3],n[5],n[7]].filter(x=>x!==undefined)}};
    const dms=ends.filter(e=>e.classList.contains('dm')), hds=ends.filter(e=>e.classList.contains('hd'));
    const centre=p=>{const g=geo(p); return [ (Math.min(...g.xs)+Math.max(...g.xs))/2 + d.left, (Math.min(...g.ys)+Math.max(...g.ys))/2 + d.top, Math.max(...g.xs)-Math.min(...g.xs), Math.max(...g.ys)-Math.min(...g.ys)]};
    const from=dms.find(x=>x.dataset.to==='from'), cards=to.map(i=>document.querySelector('#view .cmcap[data-cap="'+i+'"]').getBoundingClientRect());
    const st=p=>{const c=getComputedStyle(p); return [c.fill, c.stroke, c.strokeWidth]};
    out[k]={rp:s.dataset.rp==='1', heads:hds.length, dms:dms.length,
      start: from ? (()=>{const c=centre(from); return [Math.abs(c[0]-r.right)<.75, Math.abs(c[1]-(r.top+r.height/2))<.75, c[2], c[3]]})() : null,
      ends: to.map((i,j)=>{const m=dms.find(x=>x.dataset.to===i); if(!m) return null; const c=centre(m); return [Math.abs(c[0]-cards[j].left)<.75, Math.abs(c[1]-(cards[j].top+cards[j].height/2))<.75, c[2], c[3]]}),
      style: dms.length ? st(dms[0]) : null, line: getComputedStyle(ln).strokeWidth};
  }); return out;})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    MG = {"name": "Morgenfeld Digital", "related_party": True, "has_own_licence": False}
    caps = [{"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": False}}, {"name": "Fault predictor", "part": "Flags pumps likely to fail", "supplied": False}, {"name": "Speech-to-text", "part": "Logs engineers' notes", "supplied": True, "supplier": dict(MG)}, {"name": "Summariser", "part": "Writes the reports", "supplied": True, "supplier": dict(MG)}, {"name": "Route planner", "part": "Plans the rounds", "supplied": True, "supplier": {"name": "Lexa Routing", "related_party": True, "has_own_licence": False}}]
    async def page(w):
      pg = await b.new_page(viewport={"width": w, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(600); return pg
    pg = await page(1440); E = pg.evaluate
    await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r339-1440.png"))
    t = await E(DM); mg, lx, nb = t["morgenfeld digital"], t["lexa routing"], t["nimbus cloud"]
    chk("a Related Party's connector - no arrowhead", [mg["heads"], lx["heads"]], mg["heads"] == 0 and lx["heads"] == 0)
    chk("an open diamond at its start, centred on the box's right edge, 10 px across", mg["start"], mg["start"] == [True, True, 10, 10])
    chk("and one at each card, centred on its left edge", mg["ends"], len(mg["ends"]) == 2 and all(e == [True, True, 10, 10] for e in mg["ends"]))
    chk("one Supplier, one Capability - a diamond at each end", [lx["start"], lx["ends"]], lx["start"] == [True, True, 10, 10] and lx["ends"] == [[True, True, 10, 10]])
    chk("white inside, outlined in the line's colour and width", [mg["style"], mg["line"]], mg["style"] == ["rgb(255, 255, 255)", "rgb(107, 114, 128)", "1.4px"] and mg["line"] == "1.4px")
    chk("another Supplier's connector keeps its arrowhead", [nb["heads"], nb["dms"]], nb["heads"] == 1 and nb["dms"] == 0)
    t = await E("[...document.querySelectorAll('#view .cmd>.cmsup')].map(s=>s.querySelector('.k').textContent).concat([...document.querySelectorAll('#view .cmcap[data-sup]')].map(c=>c.querySelector('.k').textContent))")
    chk("the words as 330 has them", t, "Upstream Supplier · Related Party" in t and "Upstream Supplier's · Related Capability" in t)
    await E("capPick(2)"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmed .cmq").filter(has_text="Is the Supplier a Related Party?").get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
    await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(DM); mg = t["morgenfeld digital"]
    chk("the answer changed to no - arrowheads at the next draw, no diamonds", [mg["heads"], mg["dms"], mg["rp"]], mg["heads"] == 2 and mg["dms"] == 0 and mg["rp"] is False)
    await E("capPick(3)"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmed .cmq").filter(has_text="Is the Supplier a Related Party?").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(DM); mg = t["morgenfeld digital"]
    chk("and back to yes - the diamonds again", [mg["heads"], mg["dms"]], mg["heads"] == 0 and mg["dms"] == 3)
    await pg.close()
    pg = await page(420); E = pg.evaluate
    t = await E("""[...document.querySelectorAll('#view svg.cmlinks path.dm')].length + ':' + [...document.querySelectorAll('#view svg.cmlinks path.hd')].length""")
    chk("narrow - the Related Parties' connectors with diamonds, the other with its head", t, t == "4:1")
    print("errors:", errs); print("r339", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
