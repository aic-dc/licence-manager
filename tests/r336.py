import asyncio, json
import jsonschema
from playwright.async_api import async_playwright
import os as _os
_T = _os.path.dirname(_os.path.abspath(__file__))
PAGE = _os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
REC = json.load(open(_os.path.join(_T, "..", "published-forms", "aic-dc-licence-record.schema.json")))
CAPS_SCHEMA = REC["properties"]["deployment"]["properties"]["ai_capabilities"]
IDX = {"format": "aic-dc-index", "deployments": [{"page": "https://nimbus.example/licence", "record": {"matrix": [{"profile": "R", "upstream": False, "core": True, "downstream": False}, {"profile": "O", "upstream": False, "core": True, "downstream": True}]}}]}
SETUP = """async(caps)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R336'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-12'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Pump maintenance service'; _e.deployer.legal_name='City'; _e.deployer.legal_form_and_registration='Municipality'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').upstream=true; ensureP('O').core=true; if (caps) S.deployment.ai_capabilities=caps; remember(); gateMoved(); goId('map');}"""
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
    heads = "[...document.querySelectorAll('#view .cmcap')].map(c=>c.querySelector('.k').textContent)"
    async def answer(q, a): await pg.locator("#view .cmed .cmq").filter(has_text=q).get_by_role("button", name=a, exact=True).click(); await pg.wait_for_timeout(300)
    t = await E("[S.delivCap, S.deployment.ai_capabilities.length, S.deployment.ai_capabilities[0].name, 'supplied' in S.deployment.ai_capabilities[0]]")
    chk("the Deliverable's Capability starts unanswered", t, t == [True, 1, "Pump maintenance service", False])
    t = await E(heads); chk("its heading - The Deliverable, on its tile (512)", t, t == ["The Deliverable"])
    await pg.locator("#view .cmcap.deliv").click(); await pg.wait_for_timeout(300)
    t = [await pg.get_by_label("Name", exact=True).is_disabled(), await pg.locator("#view .cmed .cmrm").count(), await pg.locator("#view .cmed input[name=cmsrc]").count()]
    chk("its name disabled, no Remove, the source asked", t, t == [True, 0, 2])
    await pg.get_by_label("Upstream Supplier's: supplied by a party external to the Deployer").check(); await pg.wait_for_timeout(300)
    await answer("issued an AIC-DC licence for", "yes")
    await pg.locator("#view .cmed select.cmwho").select_option("__new"); await pg.wait_for_timeout(300)
    await pg.get_by_label("The Upstream Supplier's name", exact=True).fill("Nimbus Cloud"); await pg.get_by_label("The Upstream Supplier's name", exact=True).press("Tab"); await pg.wait_for_timeout(400)
    if await pg.locator("#view .cmed .cmq").filter(has_text="Is the Supplier a Related Party?").count(): await answer("Is the Supplier a Related Party?", "no")
    await pg.get_by_label("URL of the Licence Page published by").fill("https://nimbus.example/licence"); await pg.get_by_label("URL of the Licence Page published by").press("Tab"); await pg.wait_for_timeout(300); await pg.get_by_role("switch", name="Check and update the Licence Page each time the Licence Manager opens").check(); await pg.wait_for_timeout(200); await pg.wait_for_timeout(1200)
    await E("capClose()"); await pg.wait_for_timeout(400)
    t = await E(heads); chk("its heading follows - Upstream Supplier's", t, t == ["Upstream Supplier's"])
    t = await E("""(()=>{const c=document.querySelector('#view .cmcap.deliv'), b=document.querySelector('#view .cmsup'), p=document.querySelector('#view svg path[data-to="0"]'), cr=c.getBoundingClientRect(), br=b && b.getBoundingClientRect(); return [!!b && b.textContent.includes('Nimbus Cloud'), !!b && br.right <= cr.left && br.top < cr.bottom && br.bottom > cr.top, !!p, !!c.querySelector('.nmx'), !document.querySelector('#view .cmdlv'), c.closest('.cmmid').classList.contains('isdeliv')]})()""")
    chk("the Supplier's box beside the card, its arrow, the Matrix on the card, no arrow out of the Deliverable", t, all(t))
    await pg.locator("#view .cmd").screenshot(path=_os.path.join(_T, "shots", "r336-deliverable-supplied.png"))
    await E("capPick(0)"); await pg.wait_for_timeout(300)
    t = [await pg.get_by_label("Name", exact=True).is_disabled(), await pg.locator("#view .cmed .cmrm").count()]
    chk("still its name disabled and no Remove", t, t == [True, 0])
    await rec("the Deliverable supplied")
    t = await E("(()=>{const c=record().deployment.ai_capabilities[0]; return [c.name, (c.supplier||{}).name]})()"); chk("the record names its Supplier", t, t == ["Pump maintenance service", "Nimbus Cloud"])
    await E("S.capsAsked=true; S.deployment.ai_capabilities=[]; delete S.delivCap; S.mode=undefined; draw()"); await pg.wait_for_timeout(300)
    t = await E("[S.deployment.ai_capabilities.length, 'supplied' in S.deployment.ai_capabilities[0]]"); chk("made again - unanswered again", t, t == [1, False])
    pg2 = await page(1440, [{"name": "Pump maintenance service", "part": "Supplied as the Deliverable", "supplied": False}])
    await pg2.evaluate("S.delivCap=true; draw()"); await pg2.wait_for_timeout(300)
    t = await pg2.evaluate(heads); chk("a stored supplied:false - the Deliverable's tile (512)", t, t == ["The Deliverable"])
    print("errors:", errs); print("r336", "PASS" if ok and not errs else "FAIL")
    if not (ok and not errs): raise SystemExit(1)
asyncio.run(main())
