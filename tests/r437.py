import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT437")
SETUP = """async(pg)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R437'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}];
  if (pg) _e.published_at={page:pg}; remember(); gateMoved(); S.at='agree'; draw();}"""
import r427
REF = "This agreement incorporates by reference the AIC-DC licence issued by Ceres Ltd for its Deployment Moon Box, with its Licence Matrix, both as they stand from time to time, published at https://flowers.example/aic-dc/flowers. The [Recipient] takes up Moon Box as a Recipient under that licence and accepts the rights it confers on Recipients."
STY = """(id=>{const p=document.getElementById(id), t=p.querySelector('.reftxt'), c=getComputedStyle(t), ph=t.querySelector('.refph'), tm=t.querySelector('.term'), r=x=>x?getComputedStyle(x).fontSize:null;
  return {size:c.fontSize, lh:c.lineHeight, style:c.fontStyle, face:c.fontFamily.split(',')[0], ph:r(ph), term:r(tm), title:getComputedStyle(p.querySelector('.t')).fontSize, help:getComputedStyle(p.querySelector('.help')).fontSize, copy:getComputedStyle(p.querySelector('.refcopy')).fontSize}})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      ctx = await b.new_context(viewport={"width": w, "height": 1300}); await ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin="http://localhost:9")
      pg = await ctx.new_page(); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, "https://flowers.example/aic-dc/flowers"); await pg.wait_for_timeout(800)
      for pid, want in (("cdrefp", REF), ("cdnotp", r427.NOTICE)):
        await E("cdPanSet('%s')" % pid); await pg.wait_for_timeout(200); t = await E(STY + "('%s')" % pid)
        chk("%d - %s: the text 12px on 17.4px, italic, the serif; [Recipient] and the term with it; title, help and Copy as they were" % (w, pid), t, t["size"] == "12px" and t["lh"] == "17.4px" and t["style"] == "italic" and "Serif" in t["face"] and t["ph"] == "12px" and t["term"] in ("12px", None) and t["title"] == "10.88px" and t["help"] == "13.76px" and t["copy"] == "14.08px")
        await pg.locator("#%s .refcopy" % pid).click(); await pg.wait_for_timeout(300)
        t = await E("navigator.clipboard.readText()"); chk("%d - %s: Copy yields the same text" % (w, pid), t, t == want)
      if SHOT: await E("document.getElementById('cdrefp').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/437 - built, both panels, %d.png" % w)
      await pg.close(); await ctx.close()
    print("errors:", errs); ok &= not errs
    print("r437", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
