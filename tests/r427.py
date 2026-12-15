import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT427")
SETUP = """async(pg)=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R427'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}];
  S.deployment.supply_agreements=[{form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify', pre_existing:true}];
  if (pg) _e.published_at={page:pg}; remember(); gateMoved(); S.at='agree'; draw();}"""
HELP = "Put the Recipient's name in place of [Recipient]."
NOTICE = "To [Recipient]: Ceres Ltd has issued an AIC-DC licence for Moon Box, published at https://flowers.example/aic-dc/flowers. Under that licence you are a Recipient, given or offered the rights it confers on Recipients, and when your agreement with Ceres Ltd is next renewed or varied, Ceres Ltd is obliged to reference the licence in it."
PANEL = "(()=>{const p=document.getElementById('cdnotp'); return [p.querySelector('.help').textContent, p.querySelector('.reftxt').textContent, [...p.querySelectorAll('.reftxt .refph')].map(x=>[x.textContent, x.title])]})()"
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
      t = await E(PANEL); chk("%d - the help line and the notice, character for character; [Recipient] marked" % w, t, t[0] == HELP and t[1] == NOTICE and t[2] == [["[Recipient]", "Put the Recipient's name here"]])
      t = await E("document.getElementById('cdnotp').textContent"); chk("%d - no [Party], no [the agreement], no Licence Code" % w, t, "[Party]" not in t and "[the agreement]" not in t and "Licence Code" not in t)
      if SHOT: await pg.locator("#cdnotp").screenshot(path=SHOT + "/427 - built, the notice, %d.png" % w)
      await E("cdPanSet('cdnotp')"); await pg.wait_for_timeout(200); await pg.locator("#cdnotp .refcopy").click(); await pg.wait_for_timeout(300)
      t = await E("navigator.clipboard.readText()"); chk("%d - Copy copies the notice, [Recipient] as written" % w, t, t == NOTICE)
      await pg.close(); await ctx.close()
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP, None); await pg.wait_for_timeout(800)
      t = await E(PANEL); chk("%d - without an address: the help line adds Give the address in Licence Page." % w, t[0], t[0] == HELP + " Give the address in Licence Page.")
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r427", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
