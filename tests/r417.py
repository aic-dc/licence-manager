import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT417")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R417'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=false; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}]; delete S.deployment.supply_agreements;
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
GEO = """(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), V=d.querySelector('.cddv').getBoundingClientRect(), add=d.querySelector('.cdcol>.cdaddrow .cdadd'), A=add.getBoundingClientRect(), P=(add.querySelector('.cdplus')||add).getBoundingClientRect();
  const nums=s=>s.match(/-?[\\d.]+/g).map(Number), segs=[...d.querySelectorAll('svg.cdlinks path.ln')].map(p=>p.getAttribute('d'));
  const first=nums(segs[0]); const vx=V.right-D.left, vy=V.top+V.height/2-D.top, vb=V.bottom-D.top;
  const fromBottom=[...d.querySelectorAll('svg.cdlinks path.ln')].some(p=>{const n=nums(p.getAttribute('d')); return Math.abs(n[1]-vb)<=2 && n[0]>=V.left-D.left-1 && n[0]<=vx+1});
  return {d0: segs[0], start:[Math.round(first[0]-vx), Math.round(first[1]-vy)], straight: /^M[\\d.]+ [\\d.]+ H[\\d.]+$/.test(segs[0]), toPlus: Math.round(first[2]-(P.left+P.width/2-D.left)), boxMid: Math.round((A.top+A.height/2)-(V.top+V.height/2)), n: d.querySelectorAll('.cdcol>[data-i]').length, heads: d.querySelectorAll('svg.cdlinks path.hd').length, fromBottom}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
    g = await E(GEO)
    chk("no agreement: the line starts at the Deliverable's right edge, at its middle, nothing from the bottom edge", g, abs(g["start"][0]) <= 2 and abs(g["start"][1]) <= 2 and not g["fromBottom"])
    t = await E("""(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), A=d.querySelector('.cdadd').getBoundingClientRect(), p=[...d.querySelectorAll('svg.cdlinks path')].find(p=>{const x=getComputedStyle(p).strokeDasharray; return x && x!=='none'}), n=p.getAttribute('d').match(/-?[\\d.]+/g).map(Number), ex=n[n.length-2], ey=n[n.length-1]; return [Math.round(ex-(A.left+A.width/2-D.left)), Math.round(A.top-D.top-ey)]})()""")
    chk("no agreement: the dashed branch comes down onto the middle of the add box's top edge (491)", t, abs(t[0]) <= 2 and 0 <= t[1] <= 14)
    if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/417 - built, no agreement.png")
    await E("S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}]; remember(); draw()"); await pg.wait_for_timeout(900)
    g = await E(GEO); chk("one agreement: one solid branch, nothing from the bottom edge", g, g["n"] == 1 and g["heads"] == 1 and not g["straight"] and abs(g["start"][0]) <= 2 and abs(g["start"][1]) <= 2 and not g["fromBottom"])
    await E("S.deployment.supply_agreements.push({form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify'}); remember(); draw()"); await pg.wait_for_timeout(900)
    g = await E(GEO); chk("two agreements: two branches, nothing from the bottom edge", g, g["n"] == 2 and g["heads"] == 2 and not g["fromBottom"])
    if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/417 - built, two agreements.png")
    print("errors:", errs); ok &= not errs
    print("r417", "PASS" if ok else "FAIL")
asyncio.run(main())
