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
    async def page(w, caps=None):
      pg = await b.new_page(viewport={"width": w, "height": 1600}, reduced_motion="reduce"); pg.on("pageerror", lambda e: errs.append(str(e)[:300]))
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.route("https://nimbus.example/**", lambda r: r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX)))
      await pg.route("https://other.example/**", lambda r: r.abort())
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await pg.evaluate("PRE_RELEASE=false"); await pg.evaluate(SETUP, caps); await pg.wait_for_timeout(500); return pg
    pg = await page(1440); E = pg.evaluate
    async def rec(name):
      r = await E("record()"); caps = ((r.get("deployment") or {}).get("ai_capabilities")) or []
      try: jsonschema.validate(caps, CAPS_SCHEMA); good = True; why = ""
      except jsonschema.ValidationError as e: good = False; why = e.message
      chk("the record validates - " + name, [good, why, caps], good)
    heads = "[...document.querySelectorAll('#view .cmcap')].sort((a,b)=>a.dataset.cap-b.dataset.cap).map(c=>c.querySelector('.k').textContent)"
    async def answer(q, a): await pg.locator("#view .cmed .cmq").filter(has_text=q).get_by_role("button", name=a, exact=True).click(); await pg.wait_for_timeout(300)
    NAT = "Native Capability: developed by the Deployer"; UP = "Upstream Supplier's: supplied by a party external to the Deployer"; LIC = "issued an AIC-DC licence for"; RP = "Is the Supplier a Related Party?"
    async def add(name):
      await E("capClose()"); await pg.wait_for_timeout(200)
      await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
      await pg.get_by_label("Name", exact=True).fill(name); await pg.get_by_label("Name", exact=True).press("Tab"); await pg.wait_for_timeout(200)
    t = await E("[!!document.querySelector('#view .cmsock'), document.body.innerText.includes('+ Upstream Supplier')]"); chk("no socket", t, t == [False, False])
    await add("Fault predictor")
    t = await E("(()=>{const c=document.querySelector('#view .cmcap[data-cap=\"0\"]'); return [c.querySelector('.k').textContent, getComputedStyle(c,'::before').content, !!c.querySelector('.cmspine'), S.deployment.ai_capabilities[0].supplied===undefined, stepDone('map')]})()")
    chk("a new Capability - heading, no spine, unanswered, the step not done", t, t[0] == "AI Capability" and t[2] is False and t[3] is True and t[4] is False)
    await pg.get_by_role("radio", name=NAT).check(); await pg.wait_for_timeout(300)
    t = await E("(()=>{const c=document.querySelector('#view .cmcap[data-cap=\"0\"]'); return [c.querySelector('.k').textContent, getComputedStyle(c,'::before').content !== 'none', document.querySelector('#view .cmed').innerText.includes('Made by the Deployer')]})()"); chk("Native - heading, spine, no old line", t, t == ["Native Capability", True, False])
    await rec("one Native")
    # two from one Supplier, names differing in case
    await add("Vision model"); await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300)
    t = await E("[%s[1], document.querySelector('#view .cmed').innerText.includes('Who supplies it?'), !!document.querySelector('#view .cmsup')]" % heads); chk("supplied - heading, who supplies it asked first, no box yet", t, t == ["Upstream Supplier's", True, False])
    await answer(LIC, "yes")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("Nimbus Cloud"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    await pg.get_by_label("URL of the Licence Page published by").fill("https://nimbus.example/licence"); await pg.get_by_label("URL of the Licence Page published by").press("Tab"); await pg.wait_for_timeout(300); await pg.get_by_role("switch", name="Check and update the Licence Page each time the Licence Manager opens").check(); await pg.wait_for_timeout(200); await pg.wait_for_timeout(900)
    await rec("one supplied under a licence")
    await add("Speech-to-text"); await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300); await answer(LIC, "no")
    t = await E("[...document.querySelectorAll('#view .cmed select.cmwho option')].map(o=>o.textContent)"); chk("Who supplies it? - the Suppliers drawn and a new one", t, t == ["Choose…", "Nimbus Cloud", "A new Upstream Supplier…"])
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("Morgenfeld Digital"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmed input[data-input]'), document.querySelector('#view .cmed').innerText.includes('AIC-DC Licence for ')]"); chk("no to the licence - no page field, no Matrix", t, t == [False, False])
    await pg.locator("#view .cmnewbox").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E(heads); chk("a Related Party's Capability - as any supplied one", t[2], t[2] == "Upstream Supplier's")
    await rec("a Related Party's, under no licence")
    await add("Route planner"); await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300); await answer(LIC, "yes")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("nimbus cloud"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmsup[data-sup=\"nimbus cloud\"]').length, [...document.querySelectorAll('#view .cmcap')].map(c=>c.dataset.cap), document.querySelectorAll('#view svg.cmlinks path.ln').length, S.deployment.ai_capabilities[3].supplier.name]")
    chk("names differing in case - one box, its Capabilities side by side, an arrow to each, one spelling", t, t[0] == 1 and t[1] == ["1", "3", "2", "0"] and t[2] == 2 and t[3] == "Nimbus Cloud")
    await E("capPick(3)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view .cmed input[data-input]').value, document.querySelector('#view .cmed .cmsame') && document.querySelector('#view .cmed .cmsame').textContent]")
    chk("343 - no page offered from the other Capability, no line under the field", t, t == ["", None])
    await E("capClose(); supPick('nimbus cloud')"); await pg.wait_for_timeout(400); await pg.locator("#view .cmsupopen .cmsoq").get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("[S.deployment.ai_capabilities[1].supplier.related_party, S.deployment.ai_capabilities[3].supplier.related_party, [...document.querySelectorAll('#view .cmed .qt')].some(q=>/Related Party/.test(q.textContent))]"); chk("the Related Party answer given in the Supplier's box holds for both its Capabilities, and no card asks it", t, t == [True, True, False])
    await pg.locator("#view .cmsupopen .cmsoq").get_by_role("button", name="no", exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities[3].supplier.related_party"); chk("and back from the other", t, t is False)
    await E("capClose()"); await pg.wait_for_timeout(500)
    t = await E("""(()=>{const d=document.querySelector('#view .cmd').getBoundingClientRect(); return [...document.querySelectorAll('#view svg.cmlinks path.hd')].map(h=>{const c=document.querySelector('#view .cmcap[data-cap="'+h.dataset.to+'"]').getBoundingClientRect(), x=+h.getAttribute('d').match(/L([\\d.]+)/)[1]; return Math.abs(d.left+x-c.left)})})()""")
    chk("each arrow's head at its card's left edge (px off), the Related Party's too", t, len(t) == 3 and all(x < 1.5 for x in t))
    t = await E("[[...document.querySelectorAll('#view .cmcap')].map(c=>c.dataset.cap+':'+!!c.querySelector('.nmx')), document.querySelectorAll('#view .cmsup .nmx').length]")
    chk("the Matrix on the card whose own page was read, an empty one on the other licence answered yes, none elsewhere, none on a box", t, t == [["1:true", "3:true", "2:false", "0:false"], 0])
    await rec("two from one Supplier")
    await pg.locator("#view .cmsup[data-sup='nimbus cloud']").click(); await pg.wait_for_timeout(300)
    await pg.get_by_label("The Upstream Supplier's name", exact=True).fill("Nimbus Cloud AG"); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300)
    t = await E("[S.deployment.ai_capabilities[1].supplier.name, S.deployment.ai_capabilities[3].supplier.name, document.querySelectorAll('#view .cmsup').length, document.body.innerText.includes('Remove the Supplier')]"); chk("a Supplier renamed in its box - in both Capabilities", t, t == ["Nimbus Cloud AG", "Nimbus Cloud AG", 2, False])
    t = await E("(()=>{const r=record(), s=JSON.stringify(r.deployment.ai_capabilities); return ['supplied','has_own_licence','capsAsked'].filter(k=>s.includes(k))})()"); chk("no working key in the record", t, t == [])
    await rec("after the rename")
    await E("capPick(1)"); await pg.wait_for_timeout(300); await pg.get_by_role("radio", name=NAT).check(); await pg.wait_for_timeout(300)
    t = await E("[S.deployment.ai_capabilities[1].supplier, document.querySelectorAll('#view .cmsup').length]"); chk("Native takes the Supplier away", t, t[0] is None and t[1] == 2)
    await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities[1].supplier.name"); chk("and it comes back", t, t == "Nimbus Cloud AG")
    await pg.close()
    # an old licence
    pg = await page(1440, OLD); E = pg.evaluate; await E("S.capsAsked=false; draw()"); await pg.wait_for_timeout(400)
    t = await E("[%s, S.deployment.ai_capabilities.map(c=>[c.supplied, c.supplier ? c.supplier.has_own_licence : null])]" % heads)
    chk("an old licence - headings and answers", t, t == [["Native Capability", "Upstream Supplier's", "Upstream Supplier's"], [[False, None], [True, True], [True, False]]])
    await rec("an old licence")
    await pg.close()
    # the Deliverable as a Capability
    for w in (1440, 1024):
      pg = await page(w, OLD); E = pg.evaluate; await E("S.capsAsked=false; S.delivIsAI=true; draw()"); await pg.wait_for_timeout(500)
      t = await E("""(()=>{const f=(document.querySelector('#view .cmframe').offsetParent ? document.querySelector('#view .cmframe') : document.querySelector('#view .cmd')).getBoundingClientRect(), c=document.querySelector('#view .cmcap.deliv').getBoundingClientRect(), a=document.querySelector('#view .cmdlv .cmarr').getBoundingClientRect(); return [document.querySelector('#view .cmcap.deliv .k').textContent, document.querySelector('#view .cmdlv .lb').textContent, c.right>f.right+1, a.right>f.right+1, a.bottom>f.bottom+1, document.querySelectorAll('#view svg.cmlinks path[data-to="0"]').length, document.querySelectorAll('#view .cmdlv .term').length]})()""")
      if w == 1440: chk("the Deliverable at 1440 - heading, label, crosses the right edge, its arrow outside, nothing from it inside", t, t[0] == "Native Capability" and t[1] == "Deliverable" and t[2] and t[3] and t[5] == 0 and t[6] == 0)
      else: chk("the Deliverable at 1024 - stacked, its arrow downward, nothing from it inside", t, t[0] == "Native Capability" and t[1] == "Deliverable" and t[5] == 0 and t[6] == 0)
      if w == 1024:
        t = await E("(()=>{const ms=[...document.querySelectorAll('#view .cmd > .cmmid')], d=document.querySelector('#view .cmmid.isdeliv').getBoundingClientRect(); return ms.every(m=>m.classList.contains('isdeliv') || m.getBoundingClientRect().top >= d.bottom)})()"); chk("its card first of all", t, t is True)
      await pg.close()
    # brief 340: what 330 still owed
    HITS = []
    caps = [{"name": "Fault predictor", "part": "Flags pumps likely to fail", "supplied": False}, {"name": "Vision model", "part": "Reads site photos", "supplied": True, "supplier": {"name": "Nimbus Cloud", "has_own_licence": True, "watch_page": True, "its_licence_page": "https://nimbus.example/licence"}}]
    pg = await page(1440, caps); E = pg.evaluate
    async def counted(r):
      HITS.append(r.request.url); await r.fulfill(status=200, content_type="application/json", headers={"Access-Control-Allow-Origin": "*"}, body=json.dumps(IDX))
    await pg.route("https://nimbus.example/**", counted)
    await pg.get_by_role("button", name="Sync now", exact=True).click(); await pg.wait_for_timeout(900)
    t = await E("""[...document.querySelectorAll('#view .cmcap:not(.cmopencard)')].map(c=>{const x=c.querySelector('.cmtx'), cs=getComputedStyle(x), b=getComputedStyle(c,'::before'); return [cs.alignItems, cs.textAlign, parseFloat(b.right) <= 0 && b.left !== '0px', b.width]})""")
    chk("every card's text on the left, its edge on the right (the domino piece)", t, t and all(x == ["flex-start", "left", True, "3px"] for x in t))
    t = await E("""(()=>{const n=document.querySelector('#view .cmcap .nmx'), m=n.querySelector('.matrix'), r=n.getBoundingClientRect(), nat=mxNat(), tr=getComputedStyle(m).transform; return [!!document.querySelector('.cmmini'), !!m.querySelector('table'), m.querySelectorAll('.m').length, m.querySelectorAll('.m.o').length > 0, Math.abs(r.width/r.height - nat.w/nat.h) < .01, Math.abs(r.width - nat.w*MX_SCALE) < .6, /matrix\\(0\\.42/.test(tr), getComputedStyle(n.closest('.cmspine')).borderRightWidth]})()""")
    chk("340.5 - the spine is the notation page's Matrix, scaled whole, its box the scaled size; no .cmmini", t, t == [False, True, 18, True, True, True, True, "0px"])
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("""(()=>{const o=[...document.querySelectorAll('#view .cmopen .cmlic > *')], at=f=>o.findIndex(f); return [at(e=>e.classList.contains('cmmx')), at(e=>!!e.querySelector('input[data-input]')), at(e=>e.classList.contains('cmsyncp'))]})()""")
    chk("on yes: the sync panel holding the Licence Page, then the Matrix", t, t[1] >= 0 and t[1] == t[2] < t[0])
    t = await E("""(()=>{const w=document.querySelector('#view .cmopen .cmsyncp'), i=w.querySelector('input.sw'); return [w.querySelector('.t').textContent, i.checked, i.getAttribute('role'), w.querySelector('.swrow .swl').textContent, !!i.closest('label.swrow')]})()""")
    chk("the sync panel - a switch, on once switched on, its label beside it", t, t == ["Sync this AIC-DC licence", True, "switch", "Check and update the Licence Page each time the Licence Manager opens", True])
    t = await E("/commits to|which you require upstream|It runs from|Its licence requires/.test(document.querySelector('#view .cmed').innerText) || !!document.querySelector('#view .cmed input[type=date]')"); chk("340.3 - no Requirement lines on this step", t, t is False)
    t = await E("[...document.querySelectorAll('#view .cmopen .cmohead .cmhf')].map(x=>x.getAttribute('aria-label'))"); chk("340.7 - Name and Its role in the Deployment", t, t == ["Name", "Its role in the Deployment"])
    await pg.locator("#view .cmopen .cmsyncp input.sw").uncheck(); await pg.wait_for_timeout(200); await pg.locator("#view .cmopen .cmsyncp input.sw").check(); await pg.wait_for_timeout(600)
    t = await E("[S.deployment.ai_capabilities[1].supplier.watch_page, JSON.stringify(record().deployment.ai_capabilities).includes('watch')]"); chk("switched on - kept in the working state, not in the record", t, t == [True, False])
    n0 = len(HITS); lid = await E("S.id"); await E("goHome()"); await pg.wait_for_timeout(300); await E("openLicence('%s')" % lid); await pg.wait_for_timeout(1000)
    chk("when on, the page read once at each opening", len(HITS) - n0, len(HITS) - n0 == 1)
    await E("goId('map')"); await pg.wait_for_timeout(300)
    IDX["deployments"][0]["record"]["matrix"].append({"profile": "S", "upstream": False, "core": True, "downstream": False})
    kept = await E("JSON.stringify(S.partyMx['https://nimbus.example/licence'].matrix)")
    await pg.get_by_role("button", name="Sync now", exact=True).click(); await pg.wait_for_timeout(900)
    t = await E("""(()=>{const c=document.querySelector('#view .cmcap[data-cap="1"]'), f=c.querySelector('.cmflag'); return [JSON.stringify(S.partyMx['https://nimbus.example/licence'].matrix), f && f.textContent, f && getComputedStyle(f).color, getComputedStyle(c).backgroundColor, getComputedStyle(c.querySelector('.cmspine')).backgroundColor]})()""")
    warn = await E("getComputedStyle(document.body).getPropertyValue('--warn').trim()")
    chk("340.4 - a change found: nothing changes by itself; Matrix changed in the heading, warning colour, no shading", [t, warn], t[0] == kept and t[1] == "Matrix changed" and t[2] != "rgb(75, 85, 99)" and t[3] == "rgb(255, 255, 255)" and t[4] in ("rgba(0, 0, 0, 0)", "rgb(255, 255, 255)"))
    await E("capPick(1)"); await pg.wait_for_timeout(300)
    t = await E("""(()=>{const b=document.querySelector('#view .cmed .cmchg'), cs=getComputedStyle(b), o=[...document.querySelectorAll('#view .cmopen .cmlic > *')]; return [cs.backgroundColor, cs.borderLeftWidth, cs.borderLeftColor === getComputedStyle(document.querySelector('#view .cmflag')).color, b.querySelector('.cmchgh').textContent.replace(/\\d\\d:\\d\\d/,'hh:mm'), [...b.querySelectorAll('.qh')].map(x=>x.textContent.replace(/\\d\\d:\\d\\d/,'hh:mm')), b.querySelectorAll('.nmx').length, [...b.querySelectorAll('button')].map(x=>x.textContent), o.indexOf(b) === o.findIndex(e=>e.classList.contains('cmmx')) + 1, /keep/i.test(b.innerText)]})()""")
    chk("the note under its Matrix - white, a 3 px warning rule, when, both Matrices, accept or sync now, no keeping the old", t, t == ["rgb(255, 255, 255)", "3px", True, "The Licence Page has changed. Checked today at hh:mm.", ["As read today at hh:mm", "As it reads now"], 2, ["Accept the new Matrix", "Sync now"], True, False])
    await pg.locator("#view .cmchg").get_by_role("button", name="Sync now").click(); await pg.wait_for_timeout(900)
    t = await E("!!S.partyMx['https://nimbus.example/licence'].found"); chk("read again - the flag stays until accepted", t, t is True)
    await pg.get_by_role("button", name="Accept the new Matrix").click(); await pg.wait_for_timeout(300)
    t = await E("[(S.partyMx['https://nimbus.example/licence'].matrix.S||{}).core, !!S.partyMx['https://nimbus.example/licence'].found, !!document.querySelector('#view .cmflag'), !!document.querySelector('#view .cmchg')]"); chk("accepted - the new Matrix kept, the flag and the note gone", t, t == [True, False, False, False])
    await E("capClose()"); await pg.wait_for_timeout(200)
    await pg.get_by_role("button", name="+ Add an AI Capability").click(); await pg.wait_for_timeout(300)
    t = await E("document.querySelector('#view .cmohead .nm').placeholder"); chk("340.7 - New AI Capability", t, t == "New AI Capability")
    await pg.get_by_role("button", name="Remove this AI Capability").click(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities.length"); chk("340.6 - an unnamed, unanswered one goes at once", t, t == 2)
    await E("capPick(0)"); await pg.wait_for_timeout(300)
    rm = pg.locator("#view .cmed .cmrm button"); await rm.click(); await pg.wait_for_timeout(200)
    t = [await rm.text_content(), await rm.evaluate("e=>[getComputedStyle(e).color, getComputedStyle(e).backgroundColor]"), await E("S.deployment.ai_capabilities.length")]
    chk("a filled one asks twice, in red", t, t[0] == "Remove this AI Capability?" and t[1][0] == "rgb(161, 42, 42)" and t[1][1] in ("rgb(253, 243, 242)", "rgb(249, 227, 225)") and t[2] == 2)
    await rm.click(); await pg.wait_for_timeout(300)
    t = await E("S.deployment.ai_capabilities.length"); chk("the second click removes it", t, t == 1)
    await pg.close()
    print("errors:", errs); print("r330", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
