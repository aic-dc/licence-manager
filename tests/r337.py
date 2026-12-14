import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R337'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
SHOTS = _os.path.join(_T, "shots")
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    NB = {"name": "Nimbus Cloud", "has_own_licence": True, "its_licence_page": "https://nimbus.example/licence"}
    caps = [{"name": "Fault predictor", "part": "Flags pumps likely to fail", "supplied": False}, {"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": dict(NB)}, {"name": "Translator", "part": "Translates manuals", "supplied": True, "supplier": dict(NB)}, {"name": "Forecaster", "part": "Forecasts parts demand", "supplied": True, "supplier": dict(NB)}, {"name": "Speech-to-text", "part": "Logs engineers' notes", "supplied": True, "supplier": {"name": "Morgenfeld Digital", "related_party": True, "has_own_licence": False}}]
    async def page(w):
      pg = await b.new_page(viewport={"width": w, "height": 1800}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(400)
      await pg.evaluate("readParties([S.deployment.ai_capabilities[1].supplier])"); await pg.wait_for_timeout(900); return pg
    pg = await page(1440); E = pg.evaluate
    body = "#view .cmsec .body"
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-closed-1440.png"))
    # the connectors
    t = await E("""[...document.querySelectorAll('#view svg.cmlinks path.ln')].map(p=>{const c=getComputedStyle(p); return [c.stroke, c.strokeWidth, c.opacity, c.strokeLinejoin, c.strokeLinecap, c.fill, /^[MHV\\d.\\s-]+$/.test(p.getAttribute('d'))]})""")
    chk("every connector - stroke 1.4, #6B7280, .88, round joins and caps, right angles only", t, len(t) == 2 and all(x == ["rgb(107, 114, 128)", "1.4px", "0.88", "round", "round", "none", True] for x in t))
    t = await E("""[...document.querySelectorAll('#view svg.cmlinks path.hd')].map(h=>{const n=h.getAttribute('d').match(/-?[\\d.]+/g).map(Number), xs=[n[0],n[2],n[4]], ys=[n[1],n[3],n[5]], c=document.querySelector('#view .cmcap[data-cap="'+h.dataset.to+'"]').getBoundingClientRect(), d=document.querySelector('#view .cmd').getBoundingClientRect(); return [Math.max(...xs)-Math.min(...xs), Math.max(...ys)-Math.min(...ys), Math.abs(d.left+n[2]-c.left) < 1.5, getComputedStyle(h).fill]})""")
    chk("the step bar's head - 7 long, 9 wide, its tip on the card's left edge (the Related Party's too)", t, len(t) == 4 and all(x == [7, 9, True, "rgb(107, 114, 128)"] for x in t))
    t = await E("""(()=>{const p=[...document.querySelectorAll('#view svg.cmlinks path.ln')].find(p=>p.dataset.sup==='nimbus cloud'), d=p.getAttribute('d'), vs=(d.match(/V/g)||[]).length; return [p.dataset.to, vs, document.querySelectorAll('#view svg.cmlinks path.ln[data-sup="nimbus cloud"]').length]})()""")
    chk("a three-Capability Supplier - one path, one trunk", t, t == ["1 2 3", 1, 1])
    t = await E("[getComputedStyle(document.querySelector('#view .cmdlv .cmarr')).borderTopStyle, getComputedStyle(document.querySelector('#view .cmd .cmarr'),'::after').display]") if await E("!!document.querySelector('#view .cmdlv')") else "no Deliverable here"
    print("(the straight arrows):", t)
    # opening in place
    await pg.locator('#view .cmcap[data-cap="2"]').click(); await pg.wait_for_timeout(400)
    t = await E("""(()=>{const o=document.querySelector('#view .cmopen .cmopencard'), d=document.querySelector('#view .cmd'), s=document.querySelector('#view .cmd>.cmsup'), f=document.querySelector('#view .cmd>.cmframe'), v=document.querySelector('#view .cmveil'), r=o.getBoundingClientRect(); return [!!v, Math.abs(r.left - s.getBoundingClientRect().right - 78) < 1, Math.abs(r.right - f.getBoundingClientRect().right + 22) < 1, getComputedStyle(v).backgroundColor, +getComputedStyle(o.closest('.cmopen')).zIndex > +getComputedStyle(v).zIndex, document.querySelectorAll('#view .cmed').length, !!document.querySelector('#view .cmw ~ .cmed, #view .cmsec .body > .cmed')]})()""")
    chk("348 - a card opens in place over the two Capability columns, the veil under it, no editor below", t, t == [True, True, True, "rgba(229, 231, 235, 0.62)", True, 1, False])
    t = await E("""[document.querySelector('#view .cmohead .k').textContent, document.querySelector('#view .cmohead .nm').value, 'flex-end', [...document.querySelectorAll('#view .cmopen .cmohead .cmhf')].map(x=>x.getAttribute('aria-label')).concat([...document.querySelectorAll('#view .cmopen .cmed .qt')].map(x=>x.textContent.trim())).slice(0,4), !!document.querySelector('#view .cmopen .cmrm')]""")
    chk("its heading at its top right, Name and its role side by side, its questions, Remove at its foot", t, t[0] == "Upstream Supplier's" and t[1] == "Translator" and t[2] == "flex-end" and t[3][:2] == ["Name", "Its role in the Deployment"] and t[4])
    t = await E("""[document.querySelectorAll('#view svg.cmlinks path.hd[data-to="2"]').length, document.querySelector('#view svg.cmlinks path.ln[data-sup="nimbus cloud"]').dataset.to, !!document.querySelector('#view .cmd>.cmsup[data-sup="nimbus cloud"]')]""")
    chk("348 - its own connector drawn straight from its Supplier's box beside it, the other cards keep theirs", t, t == [1, "1 3", True])
    await pg.locator('#view .cmopen .cmohead .cmhf').nth(1).fill("Translates the manuals"); await pg.wait_for_timeout(200)
    t = await E("S.deployment.ai_capabilities[2].part"); chk("346 - its role edited in place in its heading", t, t == "Translates the manuals")
    vp = await E("(()=>{const v=document.querySelector('#view .cmveil').getBoundingClientRect(); for (let y=v.top+6; y<v.bottom; y+=12) for (let x=v.left+6; x<v.right; x+=12) { if (document.elementFromPoint(x,y)?.classList.contains('cmveil')) return [x,y]; } return null})()"); await pg.mouse.click(vp[0], vp[1]); await pg.wait_for_timeout(400)
    t = await E("[!!document.querySelector('#view .cmopen'), !!document.querySelector('#view .cmveil'), capSel, document.querySelectorAll('#view svg.cmlinks path.hd[data-to=\"2\"]').length]"); chk("a click on the veil closes it, its connector back", t, t == [False, False, None, 1])
    await pg.locator('#view .cmcap[data-cap="2"]').click(); await pg.wait_for_timeout(300)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmopen'), capSel, document.activeElement && document.activeElement.dataset.cap]"); chk("Escape closes it, the focus back on its card", t, t == [False, None, "2"])
    await pg.locator('#view .cmcap[data-cap="2"]').click(); await pg.wait_for_timeout(300)
    await pg.locator('#view .cmohead .cmclose').click(); await pg.wait_for_timeout(300)
    t = await E("!!document.querySelector('#view .cmopen')"); chk("346 - its Close closes it", t, t is False)
    await pg.locator('#view .cmcap[data-cap="0"]').click(); await pg.wait_for_timeout(300)
    box = await pg.locator('#view .cmcap[data-cap="4"]').bounding_box()
    await pg.mouse.click(box["x"] + box["width"] / 2, box["y"] + box["height"] - 4); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen').length, capSel]"); chk("a second card's click closes the first; one open at a time", t, t == [0, None])
    await pg.locator('#view .cmcap[data-cap="4"]').click(); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmopen').length, capSel, !!document.querySelector('#view .cmd>.cmsup[data-sup=\"morgenfeld digital\"]')]"); chk("348 - then it opens, its only Capability's Supplier box beside it", t, t == [1, 4, True])
    await E("capClose()"); await pg.wait_for_timeout(300)
    await E("capPick(1)"); await pg.wait_for_timeout(500)
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-supplied-open-1440.png"))
    await E("capClose()"); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(400)
    t = await E("[!!document.querySelector('#view .cmopen'), capSel, document.activeElement === document.querySelector('#view .cmopen .cmohead .cmhf'), document.activeElement.getAttribute('aria-label')]")
    chk("+ Add an AI Capability opens the new card, its Name focused", t, t == [True, 5, True, "Name"])
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-new-open-1440.png"))
    await E("capClose(); S.delivIsAI=true; draw()"); await pg.wait_for_timeout(500)
    t = await E("""(()=>{const l=document.querySelector('#view svg.cmlinks path.ln[data-to="out"]'), hd=document.querySelector('#view svg.cmlinks path.hd[data-to="out"]'); return [!!document.querySelector('#view .cmdlv'), !!l, !!hd]})()""")
    chk("no arrow out of the Deliverable", t, t == [False, False, False])
    t = None and await E("""(()=>{const a=document.querySelector('#view .cmdlv .cmarr'), l=document.querySelector('#view svg.cmlinks path.ln[data-to="out"]'), hd=document.querySelector('#view svg.cmlinks path.hd[data-to="out"]'), r=a.getBoundingClientRect(), d=document.querySelector('#view .cmd').getBoundingClientRect(); return [getComputedStyle(a).borderTopWidth, getComputedStyle(a,'::after').display, !!l && /^M[\\d.]+ [\\d.]+ H[\\d.]+$/.test(l.getAttribute('d')), !!hd && Math.abs(d.left + +hd.getAttribute('d').match(/L([\\d.]+)/)[1] - r.right) < 1.5, l && getComputedStyle(l).strokeWidth]})()""")
    await pg.close()
    pg = await page(420); E = pg.evaluate
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-closed-420.png"))
    t = await E("""[...document.querySelectorAll('#view svg.cmlinks path.ln')].map(p=>[p.getAttribute('d').includes('H') && !document.querySelector('#view .cmtrunk .cmcap[data-sup="'+CSS.escape(p.dataset.sup)+'"]'), getComputedStyle(p).strokeWidth])"""); chk("narrow - the connectors downward (a Supplier's trunk branching sideways to its cards), the same line", t, len(t) == 2 and all(x == [False, "1.4px"] for x in t))
    await E("capPick(1)"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const o=document.querySelector('#view .cmopencard').getBoundingClientRect(), d=document.querySelector('#view .cmd').getBoundingClientRect(); return [!!document.querySelector('#view .cmveil'), o.width > d.width - 40]})()"); chk("narrow - it opens to the drawing's width, the veil over the rest", t, t == [True, True])
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-supplied-open-420.png"))
    await E("capClose()"); await pg.wait_for_timeout(300)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(400)
    await pg.locator(body).screenshot(path=_os.path.join(SHOTS, "r337-new-open-420.png"))
    print("errors:", errs); print("r337", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
