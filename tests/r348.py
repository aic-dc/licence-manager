import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R348'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=window.__DELIV||false; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
OLD = [{"name": "Fault predictor", "part": "Flags pumps likely to fail"}, {"name": "Vision model", "part": "Reads site photos", "supplier": {"name": "Nimbus Cloud", "its_licence_page": "https://nimbus.example/licence"}}, {"name": "Speech-to-text", "part": "Logs notes", "supplier": {"name": "Morgenfeld Digital", "related_party": True}}]
CAPS = [{"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": False}},
        {"name": "Translator", "part": "Translates manuals", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": False}},
        {"name": "Fault predictor", "part": "Flags pumps", "supplied": False},
        {"name": "Planner", "part": "Plans visits"}]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    async def page(deliv=False, motion="no-preference", width=1440):
      pg = await b.new_page(viewport={"width": width, "height": 1600}, reduced_motion=motion); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false; window.__DELIV=%s" % ("true" if deliv else "false"))
      caps = ([{"name": "Pump maintenance service", "part": "The service", "supplied": True, "supplier": {"name": "Atlas AI", "has_own_licence": False}}] if deliv else []) + CAPS
      await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(500); return pg
    pg = await page(motion="reduce"); E = pg.evaluate
    geo = "(()=>{const o=document.querySelector('#view .cmopencard').getBoundingClientRect(), b=[...document.querySelectorAll('#view .cmd>.cmsup:not(.cmbeside)')].map(x=>x.getBoundingClientRect().right); return [Math.round(o.left), Math.round(o.right), b.length ? Math.round(Math.max(...b)) : null]})()"
    edges = {}
    for i, kind in [(1, "supplied"), (2, "Native"), (3, "unanswered")]:
      await E("capSel===%d||capPick(%d)" % (i, i)); await pg.wait_for_timeout(300); edges[kind] = await E(geo); await E("capClose()"); await pg.wait_for_timeout(200)
    pd = await page(deliv=True, motion="reduce"); await pd.evaluate("capSel===0||capPick(0)"); await pd.wait_for_timeout(300); edges["the Deliverable's"] = await pd.evaluate(geo); await pd.close()
    sup_right = edges["Native"][2]
    chk("every open card the same left and right edges, the left at the Supplier column's right edge plus the connector's gap (78 px)", edges, len({(v[0], v[1]) for v in edges.values()}) == 1 and abs(edges["Native"][0] - sup_right - 78) <= 1)
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("""(()=>{const bx=document.querySelector('#view .cmd>.cmsup.cmbeside'), o=document.querySelector('#view .cmopencard'), r=bx.getBoundingClientRect(), q=o.getBoundingClientRect(), at=document.elementFromPoint(r.left+r.width/2, r.top+r.height/2), ps=[...document.querySelectorAll('#view svg.cmtop path.ln')]; return [bx.dataset.sup, !!(at && at.closest('.cmbeside')), Math.round(r.top - q.top), ps.length, ps.length ? /^M[\\d. -]+ H[\\d.]+$/.test(ps[0].getAttribute('d')) : false, document.querySelectorAll('#view svg.cmtop path.hd').length, document.querySelectorAll('#view .cmd>.cmsup[data-sup="nimbus cloud"]').length]})()""")
    chk("a Supplier chosen - its box above the veil, its top level with the card's head, one straight connector with its head, the box once", t, t == ["nimbus cloud", True, 0, 1, True, 1, 1])
    t = await E("document.querySelectorAll('#view svg.cmlinks:not(.cmtop) path.hd[data-to=\"0\"]').length"); chk("its connectors to other cards stay under the veil", t, t == 1)
    await E("capsOf().forEach(c=>{if(c.supplier&&supKey(c.supplier)==='nimbus cloud') c.supplier.related_party=true}); remember(); draw()"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view svg.cmtop path.rg').length, document.querySelectorAll('#view svg.cmtop path.hd').length]"); chk("a Related Party - the rings at the Supplier, a head at the card", t, t == [1, 1])
    await E("capsOf().forEach(c=>{if(c.supplier&&supKey(c.supplier)==='nimbus cloud') c.supplier.related_party=false}); remember(); draw()"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(400)
    t = await E("[!!document.querySelector('#view .cmopen'), !!document.querySelector('#view .cmnewbox'), document.activeElement && document.activeElement.classList.contains('cmnewname'), document.querySelector('#view .cmnewbox .k').textContent, document.querySelector('#view .cmnewbox .cmnq .qt').firstChild.textContent, !!document.querySelector('#view .cmopen input[aria-label=\"The Upstream Supplier\\'s name\"]')]")
    chk("A new Upstream Supplier… - the card stays open, the box opens with its name field focused, no name field in the card", t, t == [True, True, True, "Upstream Supplier", "Is the Supplier a Related Party?", False])
    await pg.keyboard.type("Lumen Labs"); await pg.wait_for_timeout(200)
    t = await E("(()=>{const s=document.querySelector('#view .cmopen select.cmwho'); return [s.options[s.selectedIndex].text, document.querySelector('#view .cmopen .cmlicq .qt').textContent, document.querySelector('#view .cmnewbox .cmnq .qt').firstChild.textContent]})()")
    chk("typing Lumen Labs - the drop-down, the licence question and the box's question take it", t, t == ["Lumen Labs", "Has Lumen Labs issued an AIC-DC licence for Translator?", "Is Lumen Labs a Related Party?"])
    await pg.locator("#view .cmnewbox").get_by_role("button", name="yes").click(); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view svg.cmtop path.rg').length, !!document.querySelector('#view .cmnewbox')]"); chk("yes to the Related Party question - the rings at once, the box still open", t, t == [1, True])
    await pg.locator("#view .cmnewbox").get_by_role("button", name="no").focus(); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(100)
    await pg.locator("#view .cmnewbox .segclr").focus(); await pg.keyboard.press("Tab"); await pg.wait_for_timeout(100)
    t = await E("!!(document.activeElement && document.activeElement.closest('.cmlicq'))"); chk("Tab goes from the box's controls on into the card's next question", t, t is True)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmopen'), !!document.querySelector('#view .cmnewbox'), document.querySelectorAll('#view .cmd>.cmsup[data-sup=\"lumen labs\"]').length, S.deployment.ai_capabilities[1].supplier.name]")
    chk("Escape with a name - both close, the box stays on the map", t, t == [False, False, 1, "Lumen Labs"])
    await E("capPick(2)"); await pg.wait_for_timeout(200); await E("capClose(); capPick(1)"); await pg.wait_for_timeout(300)
    await pg.locator("#view .cmopen select.cmwho").select_option("__new"); await pg.wait_for_timeout(400)
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view .cmopen select.cmwho').value, !!document.querySelector('#view .cmnewbox'), document.querySelectorAll('#view .cmd>.cmsup[data-sup=\"lumen labs\"]').length, S.deployment.ai_capabilities[1].supplier.name === undefined]")
    chk("Escape with the name empty - no new box kept, Who supplies it? unanswered", t, t == ["", False, 0, True])
    await E("capClose()"); await pg.wait_for_timeout(200)
    fonts = """(()=>{const out=[]; const walk=(root, open)=>{ root.querySelectorAll('*').forEach(e=>{ if (e.closest('.nmx')) return; const has=[...e.childNodes].some(n=>n.nodeType===3 && n.nodeValue.trim()) || ['INPUT','TEXTAREA','SELECT','BUTTON'].includes(e.tagName); if (!has) return; const f=getComputedStyle(e).fontFamily; out.push([e.closest('.cmlich') ? 'serif' : 'sans', f.startsWith('"AICDC Sans"') ? 'sans' : f.startsWith('"AICDC Serif"') || /serif/i.test(f.split(',')[0]) && !/sans/i.test(f.split(',')[0]) ? 'serif' : /mono/i.test(f) ? 'mono' : f, e.tagName+'.'+e.className]); }); }; document.querySelectorAll('#view .cmd .cmcap, #view .cmd .cmsup').forEach(c=>walk(c)); return out.filter(x=>x[0]!==x[1]);})()"""
    t = await E(fonts); chk("closed - every text on the cards and boxes in the sans", t, t == [])
    await E("S.deployment.ai_capabilities[1].supplier={name:'Nimbus Cloud', has_own_licence:true, its_licence_page:'https://nimbus.example/licence'}; capPick(1)"); await pg.wait_for_timeout(400)
    t = await E(fonts); n = await E("document.querySelectorAll('#view .cmopencard .cmlich').length")
    chk("open - every text in the sans but the licence panel's heading, in the serif; none in the mono outside the Matrix", [t, n], t == [] and n == 1)
    await E("capClose()"); await pg.wait_for_timeout(200)
    await pg.close()
    pm = await page(); E = pm.evaluate
    nmq = "(q=>{const c=document.querySelector(q), n=c.querySelector('.nm'); const s=getComputedStyle(n); return [s.fontFamily, s.fontSize, s.fontWeight, Math.round((n.getBoundingClientRect().left - c.getBoundingClientRect().left)*2)/2]})"
    closed = await E(nmq + "('#view .cmcap[data-cap=\"1\"]')")
    await E("capPick(1)")
    t = await E("(()=>{const a=document.getAnimations().filter(x=>x.effect && x.effect.target && x.effect.target.classList && x.effect.target.classList.contains('cmopencard')); return a.map(x=>[x.effect.getTiming().duration, x.effect.getTiming().easing])})()")
    chk("the card's motion lasts 0.36 s, ease-out", t, t == [[360, "cubic-bezier(0.215, 0.61, 0.355, 1)"]])
    await E("document.getAnimations().forEach(a=>{a.pause(); a.currentTime=180})")
    mid = await E(nmq + "('#view .cmopencard')")
    t = await E("(()=>{const o=document.querySelector('#view .cmopencard').getBoundingClientRect(); return Math.round(o.width)})()")
    await E("document.getAnimations().forEach(a=>a.finish())"); await pm.wait_for_timeout(300)
    opened = await E(nmq + "('#view .cmopencard')")
    chk("the name's typeface and size - closed, at the motion's midpoint, open; its left offset the same throughout", [closed, mid, opened, t], closed[:3] == mid[:3] == opened[:3] and abs(mid[3] - closed[3]) <= 1 and abs(opened[3] - closed[3]) <= 1 and closed[1] == "16px" and closed[2] == "600")
    await E("capClose()"); t = await E("document.getAnimations().filter(a=>a.playState==='running').length"); chk("closing moves too", t, t > 0)
    await pm.close()
    pr = await page(motion="reduce"); await pr.evaluate("capPick(1)")
    t = await pr.evaluate("document.getAnimations().filter(a=>a.playState==='running').length"); chk("with reduced motion, none", t, t == 0)
    await pr.evaluate("capClose()"); t = await pr.evaluate("document.getAnimations().filter(a=>a.playState==='running').length"); chk("and none on closing", t, t == 0)
    await pr.close()
    pn = await page(motion="reduce", width=420); E = pn.evaluate
    await E("capPick(1)"); await pn.wait_for_timeout(300)
    t = await E("(()=>{const bx=document.querySelector('#view .cmd>.cmsup.cmbeside').getBoundingClientRect(), o=document.querySelector('#view .cmopencard').getBoundingClientRect(), ps=[...document.querySelectorAll('#view svg.cmtop path.ln')]; return [Math.round(bx.left)===Math.round(o.left) && Math.round(bx.right)===Math.round(o.right), bx.bottom <= o.top, o.top - bx.bottom < 40, ps.length, ps.length ? /^M[\\d. -]+ V[\\d.]+$/.test(ps[0].getAttribute('d')) : false]})()")
    chk("narrow - the box directly above the card at its width, a short vertical connector", t, t == [True, True, True, 1, True])
    await pn.close()
    print("errors:", errs); print("r348", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
