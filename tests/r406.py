import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SUP = "(nm, m) => ({name:'Cap '+nm, part:'Works', supplied:true, supplier:{name:nm, related_party:false, has_own_licence:true, hand_matrix: mxNorm(m)}})"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R406'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; const sup=%s;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, ...['Anthropic','Advisio','OpenAI','Unknown'].map(n=>sup(n,[{profile:'O', core:true}]))];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='choose'; draw();}""" % SUP
CARD = "(()=>{const c=document.querySelector('.clcard.mxcard'); return c?[c.querySelector('.clt').textContent, [...c.querySelectorAll('.clb p')].map(p=>p.textContent)]:null})()"
CELLA = '#view tr[data-l="A"] button.mxd[data-k="upstream"]'
FOUR = "Closed by your answer under Component Map: Anthropic's Cap Anthropic and Advisio's Cap Advisio and OpenAI's Cap OpenAI and Unknown's Cap Unknown do not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4)."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; seen = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    await pg.locator(CELLA).click(force=True); await pg.wait_for_timeout(300)
    t = await E(CARD); seen.append(t)
    chk("Access required upstream, four Suppliers without A: the barred cell's card", t, t == ["Access · Upstream Suppliers", [FOUR]])
    t = await E("[...document.querySelectorAll('.clcard.mxcard .clb p button.lk')].map(b=>b.textContent)"); chk("the Capabilities linked to their cards", t, t == ["Component Map", "Cap Anthropic", "Cap Advisio", "Cap OpenAI", "Cap Unknown"])
    await E("clClose(); capsOf().slice(1).forEach(c=>{c.supplier.hand_matrix=mxNorm([{profile:'O',core:true},{profile:'A',core:true}]); c.supplier.ut74={A:true};}); ensureP('A').upstream=true; capsOf().slice(1).forEach(c=>{c.supplier.hand_matrix=mxNorm([{profile:'O',core:true}]);}); remember(); draw()"); await pg.wait_for_timeout(400)
    await pg.mouse.move(0,0); await pg.locator(CELLA).hover(force=True); await pg.wait_for_timeout(300)
    t = await E(CARD); seen.append(t)
    chk("set, then in conflict: the card, and the line to empty the position", t, t == ["Access · Upstream Suppliers", [FOUR, "As long as your answer in another step holds, you need to empty this position."]])
    await E("clClose(); if (S.decl.entries.profiles.A) delete S.decl.entries.profiles.A.upstream; tidyP('A'); S.deployment.ai_capabilities.splice(2); remember(); draw()"); await pg.wait_for_timeout(400)
    await pg.locator(CELLA).click(force=True); await pg.wait_for_timeout(300)
    t = await E(CARD); seen.append(t)
    chk("one Supplier: the singular", t, t == ["Access · Upstream Suppliers", ["Closed by your answer under Component Map: Anthropic's Cap Anthropic does not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4)."]])
    await E("clClose(); capsOf()[1].supplier.hand_matrix=mxNorm([{profile:'O',core:true},{profile:'A',core:true}]); capsOf()[1].supplier.ut74={A:false}; remember(); draw()"); await pg.wait_for_timeout(400)
    await pg.locator(CELLA).click(force=True); await pg.wait_for_timeout(300)
    t = await E(CARD); seen.append(t)
    chk("A held, the stored agreement answer no: no conflict, only holding counts until Propagation (418)", [t, await E("ut74Why('A')")], t is None or "not hold" not in str(t))
    chk("no card reads Empty it, or settle it", [x for x in seen if "Empty it, or settle it" in str(x)], not any("Empty it, or settle it" in str(x) for x in seen))
    print("errors:", errs); ok &= not errs
    print("r406", "PASS" if ok else "FAIL")
asyncio.run(main())
