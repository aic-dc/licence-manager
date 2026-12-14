import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT411")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R411'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O', core:true}])}}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
GEO = """(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), add=d.querySelector('.cdcol>.cdaddrow .cdadd'), pl=add&&add.querySelector('.cdplus'), bx=[...d.querySelectorAll('.cdcol>[data-i]')].map(b=>b.getBoundingClientRect()), P=pl&&pl.getBoundingClientRect(), A=add&&add.getBoundingClientRect(), paths=[...d.querySelectorAll('svg.cdlinks path')].map(p=>[p.getAttribute('class'), p.getAttribute('d')]);
  const nums=s=>s.match(/-?[\\d.]+/g).map(Number), trunk=paths.filter(p=>p[0]==='ln').map(p=>nums(p[1])).flat(); const ys=paths.filter(p=>p[0]==='ln').map(p=>nums(p[1])).flat().filter((_,i)=>i%2===1);
  return {n: bx.length, heads: paths.filter(p=>p[0]==='hd').length, dash: paths.filter(p=>p[0]==='ln dash').length, plus: P?[Math.round(P.width), Math.round(P.height), getComputedStyle(pl).borderTopColor, getComputedStyle(pl).backgroundColor, getComputedStyle(pl).borderTopWidth]:null, below: P && bx.length ? P.top > bx[bx.length-1].bottom : !!P, trunkTo: (()=>{const s=paths.find(p=>p[0]==='ln')[1], n=nums(s); return Math.round(/H[\\d.]+$/.test(s) ? n[n.length-2] : n[n.length-1])})(), plusY: P?Math.round(P.top+P.height/2-D.top):null, box: A?[getComputedStyle(add).borderTopStyle, getComputedStyle(add).borderTopColor, getComputedStyle(add).backgroundColor, getComputedStyle(add).fontSize, getComputedStyle(add).fontWeight, add.textContent, add.getAttribute('aria-label'), Math.round(A.width)]:null, bw: bx.length?Math.round(bx[0].width):null}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 800 else str(got)[:800] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      g = await E(GEO)
      chk("%d - two agreements: the + on the trunk below the second branch, a dashed branch to the pale box" % w, g, g["n"] == 2 and g["heads"] == 2 and g["dash"] == 1 and g["below"] and abs(g["trunkTo"] - g["plusY"]) <= 1 and g["plus"] == [32, 32, "rgb(24, 95, 165)", "rgb(238, 244, 250)", "2px"])
      chk("%d - the pale box: dashed #9DB8D6, the agreement boxes' width, Add an agreement in azure 15 px semibold, one control" % w, g["box"], g["box"][0] == "dashed" and g["box"][1] == "rgb(157, 184, 214)" and g["box"][2] == "rgba(238, 244, 250, 0.6)" and g["box"][3] == "15px" and g["box"][4] == "600" and g["box"][5] == "Add an agreement" and g["box"][6] == "Add an agreement" and abs(g["box"][7] - g["bw"]) <= 1)
      t = await E("[...document.querySelectorAll('#view button')].filter(b=>b.textContent.trim()==='+ Add an agreement').length"); chk("%d - no button reads + Add an agreement" % w, t, t == 0)
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/411 - built, two agreements, %d.png" % w)
      await pg.locator("#view .cdadd .cdplus").click(force=True); await pg.wait_for_timeout(900)
      g = await E(GEO); t = await E("[cdSel, !!document.querySelector('#view .cdcol>[data-i=\"2\"].cdopen button.cdkind')]")
      chk("%d - pressing the +: three solid branches, the third box open with Kind of agreement, the + under it" % w, [g["n"], g["heads"], g["dash"], g["below"], t], g["n"] == 3 and g["heads"] == 3 and g["dash"] == 1 and g["below"] and t == [2, True])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/411 - built, the third opened, %d.png" % w)
      await E("cdSel=null; delete S.deployment.supply_agreements; remember(); draw()"); await pg.wait_for_timeout(700)
      g = await E(GEO); chk("%d - with none, the trunk runs from the Deliverable to the +" % w, g, g["n"] == 0 and g["heads"] == 0 and g["dash"] == 1 and abs(g["trunkTo"] - g["plusY"]) <= 1)
      await E("S.at='map'; draw()"); await pg.wait_for_timeout(700)
      t = await E("""(()=>{const d=document.querySelector('#view .cmd'), dv=d.querySelector('.cmcap.deliv'), fr=(d.querySelector('.cmframe')||d).getBoundingClientRect(), r=dv.getBoundingClientRect(); const out=[...d.querySelectorAll('svg path')].filter(p=>{const b=p.getBoundingClientRect(); return b.width+b.height>0 && b.left>=r.right-2 && b.right>fr.right-1}); const lab=[...d.querySelectorAll('*')].filter(e=>e.children.length===0 && e.textContent.trim().toUpperCase()==='DELIVERABLE' && e.getClientRects().length); return [out.length, lab.length, !!d.querySelector('.cmdlv')]})()""")
      chk("%d - the Component Map: no path from the Deliverable out of the frame, no DELIVERABLE label" % w, t, t == [0, 0, False])
      await pg.close()
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(600)
    await E("ensureP('R').upstream=true; capsOf()[1].supplier.ut74={R:true}; capsOf()[1].supplier.hand_matrix=mxNorm([{profile:'O',core:true},{profile:'R',core:true}]); remember(); draw()")
    await E("capsOf()[1].supplier.hand_matrix=mxNorm([{profile:'O',core:true}]); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    t = await E("document.querySelector('#view .nav.dock .dst').textContent.trim()")
    chk("Profiles, a UT.7.4 conflict: only the entries line", t, t == "1 entry is still needed here. You can go on and come back.")
    await E("delete S.decl.entries.profiles.R.upstream; tidyP('R'); remember(); draw()"); print("before the conflict: stepDone(choose), stepOK(params):", await E("[stepDone('choose'), stepOK('params')]"))
    await E("ensureP('O').downstream=true; S.buildOn=false; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    t = await E("[document.querySelector('#view .nav.dock .dst').textContent.trim(), [...document.querySelectorAll('#view .nav.dock .dst button.lk')].map(b=>b.textContent), (()=>{const st=steps(), i=st.findIndex(x=>x.id==='choose'); return [st[i+1].id, stepOK(st[i+1].id), canGo(st[i+1].id)]})()]")
    chk("Profiles, a Downstream position after no to building on: the new line, naming and linking the question", t, t[0] == "A filled position no longer fits your answer under Building on the Deliverable; empty it." and t[1] == ["Building on the Deliverable"])
    chk("going on stays open (no gate at the end of the Licence band)", t[2], t[2][0] == "params" and t[2][1] is True)
    await pg.locator("#view .nav.dock .dst button.lk").click(); await pg.wait_for_timeout(600)
    t = await E("[S.at, !!document.querySelector('#view details.sec[data-mk$=\"/buildon\"][open]')]"); chk("the link leads to the question", t, t == ["recip", True])
    print("errors:", errs); ok &= not errs
    print("r411", "PASS" if ok else "FAIL")
asyncio.run(main())
