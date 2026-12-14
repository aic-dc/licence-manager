import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT434")
AG = ["{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}", "{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}", "{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}"]
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R434'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
    await E("S.deployment.supply_agreements=[%s]; cdSel=null; remember(); draw()" % AG[0]); await pg.wait_for_timeout(500)
    await E("cdPick(0)"); await pg.wait_for_timeout(700)
    t = await E("[...document.querySelectorAll('#view .cdopen .cdq')].map(q=>q.querySelector('label').textContent.trim())"); print("questions:", t)
    t0 = await E("document.querySelectorAll('#view .cdopen input.cd-date').length")
    q = [i for i, x in enumerate(t) if "notice" in x and "given" in x]; chk("the question Has notice been given? there", t, len(q) == 1)
    await pg.locator("#view .cdopen .cdq").nth(q[0]).get_by_role("button", name="yes", exact=True).click(); await pg.wait_for_timeout(400)
    t = await E("(()=>{const d=document.querySelector('#view .cdopen input.cd-date'); return d ? d.closest('.f').querySelector('label').textContent : null})()")
    chk("answered yes: the date field, labelled exactly Date of the notice", [t0, t], t0 == 0 and t == "Date of the notice")
    t = await E("document.querySelector('#view .cdopen').textContent.includes('On what date?')"); chk("the old label nowhere", t, t is False)
    if SHOT: await E("document.querySelector('#view .cdopen').scrollIntoView({block:'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/434 - built, the date field, 1440.png")
    await pg.locator("#view .cdopen input.cd-date").fill("2026-12-16"); await pg.locator("#view .cdopen input.cd-date").dispatch_event("change"); await pg.wait_for_timeout(300)
    t = await E("S.deployment.supply_agreements[0].notified_on"); chk("the date stored under notified_on", t, t == "2026-12-16")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r434", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
