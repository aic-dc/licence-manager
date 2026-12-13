import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R330'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    caps = [{"name": "Fault predictor", "part": "a", "supplied": False}, {"name": "Vision model", "part": "b", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "c", "supplied": True, "supplier": {"name": "Morgenfeld Digital", "related_party": True, "has_own_licence": False}}, {"name": "Route planner", "part": "d", "supplied": True, "supplier": {"name": "Acme", "has_own_licence": False}}]
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(500)
    E = pg.evaluate
    await E("S.capsAsked=true; readParties([S.deployment.ai_capabilities[1].supplier])"); await pg.wait_for_timeout(800)
    await E("capsOf().push({name:'',part:''}); S.delivIsAI=true; draw()"); await pg.wait_for_timeout(500)
    edges = """[...document.querySelectorAll('#view .cmcap')].map(c=>{const a=getComputedStyle(c,'::before'); return [c.className.match(/k-\\w+/)[0] + (c.classList.contains('deliv') ? ' deliv' : ''), a.content !== 'none' && a.display !== 'none', a.backgroundColor, a.width, a.right !== 'auto' && parseFloat(a.right) <= 0, a.left]})"""
    t = await E(edges); kinds = sorted(set(x[0].split()[0] for x in t))
    chk("every card, every kind - the same right edge; the Deliverable's a 6 px yellow spine", t, kinds == ["k-native", "k-other", "k-related", "k-un"] and all(x[1] and x[4] and ([x[2], x[3]] == ["rgb(212, 167, 44)", "6px"] if x[0].endswith(" deliv") else [x[2], x[3]] == ["rgb(31, 95, 168)", "3px"]) for x in t) and sum(x[0].endswith(" deliv") for x in t) == 1)
    t = await E("[...document.querySelectorAll('#view .cmcap')].map(c=>[getComputedStyle(c).borderLeftWidth, getComputedStyle(c).borderLeftColor])"); chk("no card shows a left edge of its own", set(map(tuple, t)), all(x[0] in ("1px", "2px") and x[1] in ("rgb(203, 211, 220)", "rgb(24, 95, 165)", "rgb(234, 223, 184)") for x in t))
    t = await E("[...document.querySelectorAll('#view .cmcap .cmspine')].map(s=>{const c=getComputedStyle(s); return [c.borderRightWidth, c.borderLeftWidth, c.borderTopWidth, getComputedStyle(s.querySelector('.nmx .matrix')).borderTopWidth]})"); chk("the Matrix end - only its 1 px dividing line on the left, the Matrix its own frame", t, t and all(x[:3] == ["0px", "1px", "0px"] and x[3] in ("1px", "1.5px") for x in t))
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const c=document.querySelector('#view .cmopencard'); return [getComputedStyle(c).borderRightWidth, getComputedStyle(c,'::before').display]})()"); chk("an open card - its own blue border, no edge over it", t, t == ["2px", "none"])
    print("errors:", errs); print("r335", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
