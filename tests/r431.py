import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT431")
AG = ["{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}", "{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}", "{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}"]
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R431'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
PH = "One line on what the agreement is for, without its terms or parties"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
    await E("S.deployment.supply_agreements=[%s]; cdSel=null; remember(); draw()" % ", ".join(AG[:2])); await pg.wait_for_timeout(500)
    for i, kind in ((0, "Pre-existing"), (1, "Carrying")):
      await E("cdPick(%d)" % i); await pg.wait_for_timeout(700)
      t = await E("(()=>{const o=document.querySelector('#view .cdopen'), f=o.querySelector('.cd-dealing'), l=f.closest('.f'); return [S.deployment.supply_agreements[+o.dataset.i].carriage==='to_notify', f.getAttribute('placeholder'), l ? l.textContent : null]})()")
      chk("%s Agreement's box: the placeholder, character for character; the label and its cite" % kind, t, t[0] == (kind == "Pre-existing") and t[1] == PH and "The dealing it covers" in (t[2] or "") and "UT.5.2(c)" in (t[2] or ""))
      pass
    await E("(()=>{const f=document.querySelector('#view .cdopen .cd-dealing'); f.value=''; f.dispatchEvent(new Event('input',{bubbles:true}))})()"); await pg.wait_for_timeout(300)
    t = await E("(()=>{const f=document.querySelector('#view .cdopen .cd-dealing'), c=f.cloneNode(); c.value=f.placeholder; c.style.height='0px'; f.after(c); const need=c.scrollHeight; c.remove(); return [f.value, f.clientHeight, need]})()"); chk("emptied, the field tall enough to show the whole placeholder" % (), t, t[0] == "" and t[1] >= t[2])
    if SHOT: await E("document.querySelector('#view .cdopen').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/431 - built, the placeholder, 1440.png")
    await E("S.deployment.supply_agreements[1].dealing='Moon Box to consumers'; remember()")
    t = await E("JSON.stringify(S.deployment.supply_agreements.map(a=>a.dealing))"); chk("the stored key still dealing", t, t == '["Moon Box to resellers","Moon Box to consumers"]')
    await pg.close()
    print("errors:", errs); ok &= not errs
    print("r431", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
