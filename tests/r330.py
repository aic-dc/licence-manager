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
    NAT = "Native Capability: developed by the Deployer"; UP = "Upstream Supplier's: supplied by a party external to the Deployer"; LIC = "Does it come under an AIC-DC licence?"; RP = "Is the Supplier a Related Party?"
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
    t = await E("[%s[1], document.querySelector('#view .cmed').innerText.includes('Who supplies it?'), !!document.querySelector('#view .cmsup')]" % heads); chk("supplied - heading, the licence asked first, no box yet", t, t == ["Upstream Supplier's", False, False])
    await answer(LIC, "yes")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("Nimbus Cloud"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    await pg.get_by_label("Its licence page").fill("https://nimbus.example/licence"); await pg.get_by_label("Its licence page").press("Tab"); await pg.wait_for_timeout(900)
    await rec("one supplied under a licence")
    await add("Speech-to-text"); await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300); await answer(LIC, "no")
    t = await E("[...document.querySelectorAll('#view .cmed select.cmwho option')].map(o=>o.textContent)"); chk("Who supplies it? - the Suppliers drawn and a new one", t, t == ["Choose…", "Nimbus Cloud", "A new Upstream Supplier…"])
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("Morgenfeld Digital"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    t = await E("[!!document.querySelector('#view .cmed input[data-input]'), document.querySelector('#view .cmed').innerText.includes('Its Deployment Matrix')]"); chk("no to the licence - no page field, no Matrix", t, t == [False, False])
    await answer(RP, "yes")
    t = await E(heads); chk("a Related Party's Capability", t[2], t[2] == "Upstream Supplier's · Related Capability")
    await rec("a Related Party's, under no licence")
    await add("Route planner"); await pg.get_by_role("radio", name=UP).check(); await pg.wait_for_timeout(300); await answer(LIC, "yes")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(200)
    await pg.get_by_label("The Upstream Supplier's name").fill("nimbus cloud"); await pg.get_by_label("The Upstream Supplier's name").press("Tab"); await pg.wait_for_timeout(300)
    await E("capClose()"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelectorAll('#view .cmsup[data-sup=\"nimbus cloud\"]').length, [...document.querySelectorAll('#view .cmcap')].map(c=>c.dataset.cap), document.querySelectorAll('#view svg.cmlinks path[data-to]:not(.hd)').length, S.deployment.ai_capabilities[3].supplier.name]")
    chk("names differing in case - one box, its Capabilities side by side, an arrow to each, one spelling", t, t[0] == 1 and t[1] == ["1", "3", "2", "0"] and t[2] == 2 and t[3] == "Nimbus Cloud")
    await E("capPick(3)"); await pg.wait_for_timeout(300)
    t = await E("[document.querySelector('#view .cmed input[data-input]').value, document.querySelector('#view .cmed .cmsame') && document.querySelector('#view .cmed .cmsame').textContent]")
    chk("yes offers the other Capability's page", t, t == ["https://nimbus.example/licence", "The same page as for Vision model, also from Nimbus Cloud; change it if this Capability comes under another of the Supplier's licences."])
    await answer(RP, "yes")
    t = await E("[S.deployment.ai_capabilities[1].supplier.related_party, document.querySelector('#view .cmed').innerText.includes('The answer belongs to Nimbus Cloud and holds for every AI Capability it supplies.')]"); chk("the Related Party answer in one editor holds in the other, and says so", t, t == [True, True])
    await E("capPick(1)"); await pg.wait_for_timeout(300); await answer(RP, "no")
    t = await E("S.deployment.ai_capabilities[3].supplier.related_party"); chk("and back from the other", t, t is False)
    await E("capClose()"); await pg.wait_for_timeout(500)
    t = await E("""(()=>{const d=document.querySelector('#view .cmd').getBoundingClientRect(); return [...document.querySelectorAll('#view svg.cmlinks path.hd')].map(h=>{const c=document.querySelector('#view .cmcap[data-cap="'+h.dataset.to+'"]').getBoundingClientRect(), x=+h.getAttribute('d').match(/L([\\d.]+)/)[1]; return Math.abs(d.left+x-c.left)})})()""")
    chk("each arrow's head at its card's left edge (px off)", t, len(t) == 3 and all(x < 1.5 for x in t))
    t = await E("[[...document.querySelectorAll('#view .cmcap')].map(c=>c.dataset.cap+':'+!!c.querySelector('.cmmini')), document.querySelectorAll('#view .cmsup .cmmini').length]")
    chk("the Matrix on the cards under a licence, none elsewhere, none on a box", t, t == [["1:true", "3:true", "2:false", "0:false"], 0])
    await rec("two from one Supplier")
    await pg.locator("#view .cmsup[data-sup='nimbus cloud']").click(); await pg.wait_for_timeout(300)
    await pg.get_by_label("Its name", exact=True).fill("Nimbus Cloud AG"); await pg.get_by_label("Its name", exact=True).press("Tab"); await pg.wait_for_timeout(300)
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
    chk("an old licence - headings and answers", t, t == [["Native Capability", "Upstream Supplier's", "Upstream Supplier's · Related Capability"], [[False, None], [True, True], [True, False]]])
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
    print("errors:", errs); print("r330", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
