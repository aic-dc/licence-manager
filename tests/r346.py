import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R346'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false")
    await pg.evaluate(SETUP, [{"name": "Translator", "part": "Translates manuals", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "watch_page": True, "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Fault predictor", "part": "Flags pumps", "supplied": False}, {"name": "Router", "part": "Routes", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": False}}]); await pg.wait_for_timeout(400)
    E = pg.evaluate
    await E("readParties([S.deployment.ai_capabilities[0].supplier])"); await pg.wait_for_timeout(900)
    PROPS = "['fontFamily','fontSize','fontWeight','paddingTop','paddingLeft','borderTopWidth','borderTopStyle','borderTopColor','backgroundColor','color','lineHeight','minHeight']"
    sty = "(e => e ? [e.tagName === 'SELECT' ? '' : e.className, ...%s.map(k => getComputedStyle(e)[k])] : null)" % PROPS
    async def ctl(q): return await E("(" + sty + ")(document.querySelector(" + json.dumps(q) + "))")
    await E("capSel===0||capPick(0)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen .cmpanes > *').length, !!document.querySelector('#view .cmopen .cmpanes.two .cmlic'), getComputedStyle(document.querySelector('#view .cmopen .cmlic')).backgroundColor, getComputedStyle(document.querySelector('#view .cmopen .cmlic')).borderTopColor, getComputedStyle(document.querySelector('#view .cmopen .cmlic')).borderTopLeftRadius]")
    chk("on yes - two panes, the licence panel pale, its border, radius 10 px", t, t == [2, True, "rgb(246, 248, 251)", "rgb(220, 227, 234)", "10px"])
    t = await E("(()=>{const q=document.querySelector('#view .cmopen .cmqs').getBoundingClientRect(), l=document.querySelector('#view .cmopen .cmlic').getBoundingClientRect(), w=document.querySelector('#view .cmopen .cmpanes').getBoundingClientRect().width, rem=parseFloat(getComputedStyle(document.documentElement).fontSize); return [w >= 40*rem + 24, l.left >= q.right && Math.abs(l.top - q.top) < 20, l.top >= q.bottom]})()")
    chk("side by side where each pane has 20 rem, else the licence panel under the questions (348.7)", t, (t[0] and t[1]) or (not t[0] and t[2]))
    t = await E("[...document.querySelectorAll('#view .cmopen .cmohead .cmhf')].map(e => [e.getAttribute('aria-label'), e.value, getComputedStyle(e).borderTopWidth, getComputedStyle(e).borderLeftWidth, getComputedStyle(e).backgroundColor])")
    chk("the name and role - text fields without a box", t, t == [["Name", "Translator", "0px", "0px", "rgba(0, 0, 0, 0)"], ["Its role in the Deployment", "Translates manuals", "0px", "0px", "rgba(0, 0, 0, 0)"]])
    t = await E("(()=>{const m=document.querySelector('#view .cmopen .cmlic .matrix'); return m ? [m.querySelectorAll('tr').length, [...m.querySelectorAll('tr')].map(r=>r.cells[0].textContent).join(''), (m.querySelector('.code') || m.parentElement.querySelector('.code')).textContent, m.querySelectorAll('th, .mh, thead').length, !!m.closest('.cmmxbox')] : null})()")
    chk("the Matrix in the panel - the notation .matrix, letters R to V, its Code, no headings", t, t == [6, "RSOGAV", "AIC-DC-RO", 0, True])
    mine = {"yn": await ctl("#view .cmopen .cmlicq .seg button:nth-of-type(2)"), "radio": await ctl("#view .cmopen .cmsrc input[type=radio]"), "select": await ctl("#view .cmopen select.cmwho"), "switch": await ctl("#view .cmopen input.sw"), "clear": await ctl("#view .cmopen .cmlicq .segclr")}
    await E("capClose()"); await pg.wait_for_timeout(200)
    await E("capSel===2||capPick(2)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen .cmpanes > *').length, !!document.querySelector('#view .cmopen .cmlic')]"); chk("under no - the licence panel holds the question alone", t, t == [2, True])
    await E("capClose(); capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen .cmpanes > *').length, [...document.querySelectorAll('#view .cmopen .cmqs > *')].length, !!document.querySelector('#view .cmopen .cmsrc')]"); chk("Native - the head and its one question", t, t == [1, 1, True])
    await E("capClose()"); await pg.wait_for_timeout(200)
    other = {}
    for step in ["ident", "deployer", "caps", "recip", "rev", "choose", "params", "agree", "declare"]:
      if step == "declare": await E("LETTERS.forEach(l => { const p = ensureP(l); p.upstream = false; p.downstream = false; }); remember()")
      try: await E("goId(%s)" % json.dumps(step)); await pg.wait_for_timeout(250)
      except Exception: continue
      await E("document.querySelectorAll('details.sec').forEach(d=>d.open=true)")
      if step == "agree": await E("cdAgs().length || cdAgs().push({kind:'Licence agreement', form:'Licence agreement', dealing:'Moon Box to integrators'}); cdPick(0)"); await pg.wait_for_timeout(300)
      for k, q in [("yn", "#view .f.yn .seg button:nth-of-type(2)"), ("radio", "#view .opts input[type=radio]"), ("select", "#view .f select"), ("switch", "#view input.sw"), ("clear", "#view .f.yn .seg .segclr")]:
        if k not in other:
          v = await ctl(q)
          if v: other[k] = (step, v)
    for k, v in mine.items():
      if k in other:
        chk("the %s carries the classes and computed styles of the same control on %s" % (k, other[k][0]), [v, other[k][1]], v == other[k][1])
      else: print("no %s on another step to compare" % k)
    chk("compared at least the yes/no, the drop-down and Clear (the radios with Clear are found only on this step)", sorted(other), all(k in other for k in ["yn", "select", "clear"]))
    print("errors:", errs); print("r346", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
