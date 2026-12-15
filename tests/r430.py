import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT430")
SUP = "(nm, m) => ({name:'Cap '+nm, part:'Works', supplied:true, supplier:{name:nm, related_party:false, has_own_licence:true, hand_matrix: mxNorm(m)}})"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R430'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('R').core=true; const sup=%s;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, sup('OpenAI',[{profile:'R',core:true}])];
  S.deployment.supply_agreements=[{form:'API terms', dealing:'Moon Box to developers', carriage:'referenced', downstream:true}];
  _e.published_at={page:'https://flowers.example/aic-dc/flowers'}; ensureP('O').upstream=true; remember(); gateMoved(); S.at='choose'; draw();}""" % SUP
CARD = "((l,k)=>{const b=document.querySelector('#view tr[data-l=\"'+l+'\"] button.mxd[data-k=\"'+k+'\"]'); mxCard(b, l, k, true, b.classList.contains('amber')); const c=document.querySelector('.clcard.mxcard'); const out=c ? [...c.querySelectorAll('.clb p')].map(p=>p.textContent) : null; return out})"
L3 = "As long as your answer in another step holds, you need to empty this position."
UP = "Closed by your answer under Component Map: %s not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Upstream Suppliers already hold that Profile (UT.7.4)."
DN = "Closed by your answer under Downstream Operators: %s not hold this Profile. The Deployment can set a Profile as a requirement at this position only when all its existing Downstream Operators already hold that Profile (UT.7.4)."
REV = "Closed by your answer under Revenue: the Deployment does not realize Deployment Revenue. The Deployment can commit to this Profile once it realizes Deployment Revenue (V.2.1)."
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(800)
      t = await E("(%s)('O','upstream')" % CARD); chk("%d - Openness at Upstream Suppliers, OpenAI without it: the two paragraphs" % w, t, t == [UP % "OpenAI's Cap OpenAI does", L3])
      t = await E("[...document.querySelectorAll('.clcard.mxcard .clb p:first-child button')].map(x=>x.textContent)"); chk("%d - Component Map and OpenAI linked" % w, t, t == ["Component Map", "Cap OpenAI"])
      if SHOT: await pg.screenshot(path=SHOT + "/430 - built, the Upstream card, %d.png" % w)
      await E("clClose(); S.deployment.ai_capabilities.push((%s)('Anthropic',[])); remember(); draw()" % SUP); await pg.wait_for_timeout(400)
      t = await E("(%s)('O','upstream')" % CARD); chk("%d - with Anthropic: the plural" % w, t, t == [UP % "OpenAI's Cap OpenAI and Anthropic's Cap Anthropic do", L3])
      await E("clClose(); delete S.decl.entries.profiles.O.upstream; tidyP('O'); remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E("(%s)('O','upstream')" % CARD); chk("%d - emptied: the first paragraph alone" % w, t, t == [UP % "OpenAI's Cap OpenAI and Anthropic's Cap Anthropic do"])
      await E("clClose(); S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-03-03'}]}]; ensureP('O').downstream=true; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E("(%s)('O','downstream')" % CARD); chk("%d - a named Operator without the Profile at Downstream Operators" % w, t, t == [DN % "Lunar Logistics does", L3])
      if SHOT: await pg.screenshot(path=SHOT + "/430 - built, the Downstream card, %d.png" % w)
      await E("clClose(); S.deployment.downstream_operators.push({name:'Orbit Labs', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-04-01'}]}); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("(%s)('O','downstream')" % CARD); chk("%d - two: the plural" % w, t, t == [DN % "Lunar Logistics and Orbit Labs do", L3])
      await E("clClose(); delete S.decl.entries.profiles.O.downstream; tidyP('O'); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("(%s)('O','downstream')" % CARD); chk("%d - emptied: the first paragraph alone" % w, t, t == [DN % "Lunar Logistics and Orbit Labs do"])
      await E("clClose(); S.moneyRevenue=false; ensureP('V').core=true; remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("(%s)('V','core')" % CARD); chk("%d - Revenue no, Value filled: the Revenue card unchanged and the new line" % w, t, t == [REV, L3])
      if SHOT: await pg.screenshot(path=SHOT + "/430 - built, the Revenue card, %d.png" % w)
      await E("clClose(); delete S.decl.entries.profiles.V.core; tidyP('V'); remember(); draw()"); await pg.wait_for_timeout(300)
      t = await E("(%s)('V','core')" % CARD); chk("%d - emptied: the first paragraph alone" % w, t, t == [REV])
      t = await E("document.body.innerText.includes('no longer fits your earlier answers; empty it')"); chk("%d - the old line nowhere" % w, t, t is False)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r430", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
