import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R338'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
SHOTS = _os.path.join(_T, "shots")
NB = {"name": "Nimbus Cloud", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}
LU = {"name": "Lumen Labs", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}
CASES = {
 "1": (False, [{"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": dict(NB)}, {"name": "Translator", "part": "Translates manuals", "supplied": True, "supplier": dict(NB)}, {"name": "Forecaster", "part": "Forecasts parts demand", "supplied": True, "supplier": dict(NB)}, {"name": "Fault predictor", "part": "Flags pumps likely to fail", "supplied": False}, {"name": "Speech-to-text", "part": "Logs engineers' notes", "supplied": True, "supplier": {"name": "Morgenfeld Digital", "related_party": True, "has_own_licence": False}}, {"name": "Scheduler", "part": "Books the visits", "supplied": False}, {"name": "Route planner", "part": "Plans the daily rounds", "supplied": True, "supplier": {"name": "Lexa Routing", "has_own_licence": False}}]),
 "2": (True, [{"name": "Pump maintenance service", "part": "Supplied as the Deliverable", "supplied": False}, {"name": "Open-weights model", "part": "Answers the requests", "supplied": True, "supplier": dict(LU)}, {"name": "Load balancer", "part": "Routes across nodes", "supplied": False}, {"name": "Embedder", "part": "Indexes the documents", "supplied": True, "supplier": dict(LU)}]),
 "3": (True, [{"name": "Pump maintenance service", "part": "Resold as the Deliverable", "supplied": True, "supplier": dict(LU)}, {"name": "Embedder", "part": "Indexes the documents", "supplied": True, "supplier": {"name": "Vecta", "has_own_licence": False}}, {"name": "Load balancer", "part": "Routes across nodes", "supplied": False}]),
}
NAMES = {"1": "the Deliverable not an AI Capability", "2": "the Deliverable a Native Capability", "3": "the Deliverable supplied"}
GEO = """(()=>{const R=e=>e.getBoundingClientRect(), d=document.querySelector('#view .cmd'), f=document.querySelector('#view .cmd>.cmframe'), cols=getComputedStyle(d).gridTemplateColumns.split(' ').map(parseFloat), dl=R(d).left, colL=dl+cols.slice(0,3).reduce((a,b)=>a+b,0), colR=colL+cols[3]+cols[4];
  return {cards:[...document.querySelectorAll('#view .cmcap[data-cap]')].map(c=>{const r=R(c); return {i:+c.dataset.cap, kind:c.className.match(/k-(\\w+)/)[1], left:Math.round(r.left), right:Math.round(r.right), deliv:c.classList.contains('deliv')}}), colL:Math.round(colL), colR:Math.round(colR), colLend:Math.round(colL+cols[3]), frameR:Math.round(R(f).right), head:document.querySelector('#view .cmd>.cmhead').innerText.replace(/\\s+/g,' ').trim(), extra:[...document.querySelectorAll('#view .cmd>*')].filter(e=>!/cmframe|cmhead|cmmid|cmsup|cmlinks|cmsyncp|cmaddrow/.test(e.getAttribute('class')||'')).length,
   arrow:(()=>{const a=document.querySelector('#view .cmdlv .cmarr'); return a ? Math.round(R(a).right) : null})(), box:Math.round(R(document.querySelector('#view .cmsec')).right), widest:Math.round(Math.max(...[...document.querySelectorAll('#view .cmsec *')].map(e=>R(e).right))), page:document.documentElement.scrollWidth <= innerWidth}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(w, case):
      deliv, caps = CASES[case]
      pg = await b.new_page(viewport={"width": w, "height": 1800}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(300)
      if deliv: await pg.evaluate("S.delivCap=true; S.delivIsAI=true; draw()"); await pg.wait_for_timeout(300)
      await pg.evaluate("readParties(capsOf().map(c=>c.supplier).filter(s=>s&&s.its_licence_page))"); await pg.wait_for_timeout(900); return pg
    for case in ("1", "2", "3"):
      pg = await page(1440, case); E = pg.evaluate; g = await E(GEO)
      await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r338-%s-1440.png" % case))
      cs = g["cards"]; sup = [c for c in cs if c["kind"] in ("other", "related") and not c["deliv"]]; nat = [c for c in cs if c["kind"] == "native" and not c["deliv"]]
      chk(NAMES[case] + " - supplied and Related on the left, Native on the right", [g["colL"], g["colR"], [(c["i"], c["left"]) for c in cs]], sup and nat and all(abs(c["left"] - g["colL"]) <= 1 and c["right"] <= g["colLend"] + 1 for c in sup) and all(abs(c["left"] - g["colR"]) <= 1 for c in nat))
      chk(NAMES[case] + " - no column labels", [g["head"], g["extra"]], g["head"].lower() == ("The Deployment %d AI Capabilities" % len(cs)).lower() and g["extra"] == 0)
      dl = [c for c in cs if c["deliv"]]
      if case == "1": chk(NAMES[case] + " - not drawn", dl, dl == [])
      else: chk(NAMES[case] + " - %s and runs out of the frame, no arrow out of it" % ("the Deliverable's tile, 250px (512)" if case == "2" else "it starts at the left column's left edge"), [dl, g["frameR"], g["arrow"]], len(dl) == 1 and (dl[0]["right"] - dl[0]["left"] == 250 if case == "2" else abs(dl[0]["left"] - g["colL"]) <= 1) and dl[0]["right"] > g["frameR"] + 4 and g["arrow"] is None)
      if case != "1":
        t = await E("(()=>{const d=document.querySelector('#view .cmcap.deliv').getBoundingClientRect(); return [...document.querySelectorAll('#view .cmcap:not(.deliv)')].every(c=>c.getBoundingClientRect().top >= d.bottom)})()"); chk(NAMES[case] + " - first, above both columns", t, t is True)
      chk(NAMES[case] + " - nothing past the step's box", [g["widest"], g["box"], g["page"]], g["widest"] <= g["box"] and g["page"])
      t = await E("(()=>{const ys=c=>{const r=c.getBoundingClientRect(); return [r.top,r.bottom]}; const L=[...document.querySelectorAll('#view .cmcap[data-sup]:not(.deliv)')].map(ys), N=[...document.querySelectorAll('#view .cmcap.k-native:not(.deliv)')].map(ys); const top=a=>a.length?a[0][0]:0; return [L.every((y,i)=>!i||y[0]>L[i-1][1]), N.every((y,i)=>!i||y[0]>N[i-1][1]), Math.abs(top(L)-top(N))<1]})()")
      chk(NAMES[case] + " - each column fills from the top", t, t == [True, True, True])
      if case == "1":
        await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
        await pg.get_by_label("Name", exact=True).fill("Dispatcher"); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(200)
        await E("capClose()"); await pg.wait_for_timeout(400); g = await E(GEO)
        await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r338-unanswered-1440.png"))
        u = [c for c in g["cards"] if c["i"] == 7][0]
        t = await E("(()=>{const u=document.querySelector('#view .cmcap[data-cap=\"7\"]').getBoundingClientRect(), a=document.querySelector('#view .stladdrow .cdadd').getBoundingClientRect(); return [...document.querySelectorAll('#view .cmcap:not([data-cap=\"7\"])')].every(c=>c.getBoundingClientRect().bottom<=u.top) && u.bottom<=a.top})()")
        chk("an unanswered Capability - across both columns at the foot, above Add", [u, g["colL"], g["frameR"], t], abs(u["left"] - g["colL"]) <= 1 and u["right"] > g["colR"] + 200 and t)
        t = await E("(()=>{const a=document.querySelector('#view .cmaddrow').getBoundingClientRect(), c=document.querySelector('#view .cmd').getBoundingClientRect(); return Math.round(a.width)})()"); chk("+ Add an AI Capability stands in the diagram, 250px wide (516)", t, t == 250)
        await E("capsOf()[7].supplied=false; draw()"); await pg.wait_for_timeout(400); g = await E(GEO); u = [c for c in g["cards"] if c["i"] == 7][0]
        chk("answered Native - it takes the right column", [u["left"], g["colR"]], abs(u["left"] - g["colR"]) <= 1)
        await E("capsOf()[7].supplied=true; capsOf()[7].supplier={name:'Lexa Routing', has_own_licence:false}; draw()"); await pg.wait_for_timeout(400); g = await E(GEO); u = [c for c in g["cards"] if c["i"] == 7]
        if u: chk("answered supplied - the left column, under its Supplier", [u[0]["left"], g["colL"]], abs(u[0]["left"] - g["colL"]) <= 1)
        else:
          t = await E("(()=>{const b=document.querySelector('#view .lbox[data-lb=map]'); if (!b) return null; const L=b.getBoundingClientRect(); return [Math.round(L.left), [...b.querySelectorAll('.lbbody>*')].map(e=>e.classList.contains('lbh') ? 'H:'+e.querySelector('.lbht').textContent : e.dataset.id)]})()")
          chk("answered supplied, the sixth: the column becomes the list, its line under its Supplier (506)", t, t and abs(t[0] - g["colL"]) <= 1 and "H:Lexa Routing" in t[1] and t[1][t[1].index("H:Lexa Routing") + 1] == "c7")
          await E("capsOf()[7].supplied=false; delete capsOf()[7].supplier; draw()"); await pg.wait_for_timeout(400)
        await E("capPick(1)"); await pg.wait_for_timeout(400)
        t = await E("(()=>{const o=document.querySelector('#view .cmopencard').getBoundingClientRect(), s=document.querySelector('#view .cmd>.cmsup').getBoundingClientRect(), f=document.querySelector('#view .cmd>.cmframe').getBoundingClientRect(); return [Math.abs(o.left-s.right-78)<1, Math.abs(o.right-f.right+22)<1, !!document.querySelector('#view .cmveil')]})()")
        chk("348 - opening in place spans the two Capability columns, with the veil", t, t == [True, True, True])
      await pg.close()
      pg = await page(420, case); E = pg.evaluate
      await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r338-%s-420.png" % case))
      t = await E("""[...document.querySelectorAll('#view .cmd>.cmmid, #view .cmd>.cmsup')].filter(e=>!e.classList.contains('cmaddrow')).sort((a,b)=>a.getBoundingClientRect().top-b.getBoundingClientRect().top).map(e=>e.classList.contains('cmsup') ? 'S:'+e.dataset.sup : (e.querySelector('.cmcap').classList.contains('deliv') ? 'D' : e.querySelector('.cmcap').classList.contains('k-native') ? 'N' : 'C:'+e.querySelector('.cmcap').dataset.sup))""")
      def stacked(seq):
        if not seq: return False
        rest = seq[1:] if seq[0] == "D" else (seq[2:] if len(seq) > 1 and seq[0].startswith("S:") and seq[1] == "D" else seq)
        if "D" in rest: return False
        firstN = next((k for k, x in enumerate(rest) if x == "N"), len(rest))
        if any(x != "N" for x in rest[firstN:]): return False
        cur = None
        for x in rest[:firstN]:
          if x.startswith("S:"): cur = x[2:]
          elif x.startswith("C:") and x[2:] != cur: return False
        return True
      chk(NAMES[case] + " at 420 - stacked: the Deliverable first, Suppliers above what they supply, supplied then Native", t, stacked(t) and ((t[0] == "D" or t[1] == "D") if case != "1" else "D" not in t))
      t = await E("[document.documentElement.scrollWidth <= innerWidth, Math.max(...[...document.querySelectorAll('#view .cmsec *')].map(e=>e.getBoundingClientRect().right)) <= document.querySelector('#view .cmsec').getBoundingClientRect().right + .5]"); chk(NAMES[case] + " at 420 - nothing past the box", t, t == [True, True])
      if case == "1":
        await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300); await E("capClose()"); await pg.wait_for_timeout(300)
        await pg.locator("#view .cmsec .body").screenshot(path=_os.path.join(SHOTS, "r338-unanswered-420.png"))
      await pg.close()
    print("errors:", errs); print("r338", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
