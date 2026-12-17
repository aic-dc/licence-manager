import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT436")
AG = ["{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}", "{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}", "{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}"]
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R436'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
ADD = "(()=>{const a=document.querySelector('#view .cdadd'); return a ? [a.querySelector('.cdat').textContent, a.textContent.trim(), a.getAttribute('aria-label'), !!a.querySelector('.cdplus')] : null})()"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
    for n in (0, 1, 3):
      await E("S.deployment.supply_agreements=[%s]; cdSel=null; remember(); draw()" % ", ".join(AG[:n])); await pg.wait_for_timeout(500)
      t = await E(ADD); chk("%d agreement(s): the add box reads + Add an agreement, the drop line inside it (462); its aria-label stays, the round + went with the box in the diagram (507)" % n, t, t == ["+ Add an agreement", "+ Add an agreementor drop a spreadsheet of agreements here (.xlsx or .csv)", "Add an agreement", False])
      if SHOT and n == 1: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/436 - built, the add box, 1440.png")
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r436", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
