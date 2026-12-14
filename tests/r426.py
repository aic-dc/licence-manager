import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT426")
AG = ["{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}", "{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}", "{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}"]
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R426'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
GEO = """(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), bx=[...d.querySelectorAll('.cdcol>[data-i]')], add=d.querySelector('.cdcol>.cdaddrow .cdadd'), A=add.getBoundingClientRect(), last=bx.length ? bx[bx.length-1].getBoundingClientRect() : null, dv=d.querySelector('.cddv').getBoundingClientRect(), gap=parseFloat(getComputedStyle(d.querySelector('.cdcol')).rowGap), pl=getComputedStyle(add).getPropertyValue('--plusx'), ln=[...d.querySelectorAll('svg.cdlinks path.ln:not(.dash)')].map(p=>p.getAttribute('d')), ys=ln.join(' ').match(/V(-?[\\d.]+)/g)||[], foot=Math.max(...ys.map(v=>+v.slice(1))), dash=d.querySelector('svg.cdlinks path.ln.dash').getAttribute('d').split(' ').map(x=>+x.replace(/[MH]/,'')), panels=[...d.querySelectorAll('.cdref')].map(p=>Math.round(p.getBoundingClientRect().bottom-D.top));
  return {n: bx.length, gap: last ? Math.round(A.top-last.bottom) : null, want: gap, addMid: Math.round(A.top+A.height/2-D.top), dvMid: Math.round(dv.top+dv.height/2-D.top), foot: Math.round(foot), plusY: Math.round(dash[1]), panels, addTop: Math.round(A.top-D.top)}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
      t = await E(GEO); chk("%d - no agreement: the add box level with the Deliverable" % w, t, t["n"] == 0 and (abs(t["addMid"] - t["dvMid"]) <= 2 if w == 1440 else True))
      for n in (1, 2, 3):
        await E("S.deployment.supply_agreements=[%s]; cdSel=null; remember(); draw()" % ", ".join(AG[:n])); await pg.wait_for_timeout(500)
        t = await E(GEO); chk("%d - %d agreement(s), both red panels: the add box one gap under the last, the trunk's foot at the +" % (w, n), t, t["n"] == n and t["gap"] == t["want"] and abs(t["foot"] - t["plusY"]) <= 1 and len(t["panels"]) == 2 and (w != 1440 or n > 1 or t["addTop"] < max(t["panels"])))
        if SHOT and n == 1: await pg.screenshot(path=SHOT + "/426 - built, one agreement, %d.png" % w)
      before = (await E(GEO))["addTop"]
      await E("cdPick(2)"); await pg.wait_for_timeout(900)
      t = await E(GEO); chk("%d - opening the last agreement: the add box follows it down" % w, [before, t], t["addTop"] > before + 100 and t["gap"] == t["want"])
      if SHOT: await pg.screenshot(path=SHOT + "/426 - built, the last agreement open, %d.png" % w)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r426", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
