import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT411")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R411'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O', core:true}])}}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
GEO = """(()=>{const d=document.querySelector('#view .cdd'), D=d.getBoundingClientRect(), add=document.querySelector('#view .stladdrow .cdadd'), pl=add&&add.querySelector('.cdplus'), bx=[...d.querySelectorAll('.cdcol>[data-i]')].map(b=>b.getBoundingClientRect()), P=pl&&pl.getBoundingClientRect(), A=add&&add.getBoundingClientRect(), paths=[...d.querySelectorAll('svg.cdlinks path')].map(p=>[p.getAttribute('class'), p.getAttribute('d')]);
  const nums=s=>s.match(/-?[\\d.]+/g).map(Number), trunk=paths.filter(p=>p[0]==='ln').map(p=>nums(p[1])).flat(); const ys=paths.filter(p=>p[0]==='ln').map(p=>nums(p[1])).flat().filter((_,i)=>i%2===1);
  return {n: bx.length, heads: paths.filter(p=>p[0]==='hd' || p[0]==='hd dash').length, dash: paths.filter(p=>p[0]==='ln dash').length, plus: P?[Math.round(P.width), Math.round(P.height), getComputedStyle(pl).borderTopColor, getComputedStyle(pl).backgroundColor, getComputedStyle(pl).borderTopWidth]:null, below: P && bx.length ? P.top > bx[bx.length-1].bottom : !!P, trunkTo: (()=>{const f=paths.find(p=>p[0]==='ln'); if (!f) return null; const s=f[1], n=nums(s); return Math.round(/H[\\d.]+$/.test(s) ? n[n.length-2] : n[n.length-1])})(), plusY: P?Math.round(P.top+P.height/2-D.top):null, box: A?[getComputedStyle(add).borderTopStyle, getComputedStyle(add).borderTopColor, getComputedStyle(add).backgroundColor, getComputedStyle(add).fontSize, getComputedStyle(add).fontWeight, add.textContent, add.getAttribute('aria-label'), Math.round(A.width)]:null, bw: bx.length?Math.round(bx[0].width):null, under: A ? A.top >= D.bottom - 1 : null, dw: Math.round(D.width)}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 800 else str(got)[:800] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(900)
      g = await E(GEO)
      chk("%d - two agreements: two branches with heads, a dashed one with its head to the add box in the diagram (516); no + on the trunk" % w, g, g["n"] == 2 and g["heads"] == 3 and g["dash"] == 1 and g["plus"] is None and not g["under"])
      chk("%d - the pale box (462): dashed #7F9CBF, fill #F4F7FB, a page's width (516), + Add an agreement first, one control" % w, [g["box"], g["dw"]], g["box"][0] == "dashed" and g["box"][1] == "rgb(127, 156, 191)" and g["box"][2] == "rgb(244, 247, 251)" and g["box"][5].startswith("+ Add an agreementor drop a spreadsheet") and g["box"][6] == "Add an agreement" and g["box"][7] == 200)
      t = await E("[...document.querySelectorAll('#view button')].filter(b=>b.textContent.trim().startsWith('+ Add an agreement')).map(b=>b.className)"); chk("%d - only the add box reads + Add an agreement" % w, t, t == ["cdadd"])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/411 - built, two agreements, %d.png" % w)
      await E("cdPanSet(null)"); await pg.wait_for_timeout(200); await pg.locator("#view .cdadd").click(); await pg.wait_for_timeout(900)
      g = await E(GEO); t = await E("[cdSel, !!document.querySelector('#view .cdcol>[data-i=\"2\"].cdopen button.cdkind')]")
      chk("%d - pressing the add box: three solid branches, the third box open with Kind of agreement" % w, [g["n"], g["heads"], g["dash"], g["below"], t], g["n"] == 3 and g["heads"] == 4 and g["dash"] == 1 and t == [2, True])
      if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView()"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/411 - built, the third opened, %d.png" % w)
      await E("cdSel=null; delete S.deployment.supply_agreements; remember(); draw()"); await pg.wait_for_timeout(700)
      g = await E(GEO); chk("%d - with none, only the dashed branch to the add box (516)" % w, g, g["n"] == 0 and g["heads"] == 1 and g["dash"] >= 1 and not g["under"])
      await E("S.at='map'; draw()"); await pg.wait_for_timeout(700)
      t = await E("""(()=>{const d=document.querySelector('#view .cmd'), dv=d.querySelector('.cmcap.deliv'), fr=(d.querySelector('.cmframe')||d).getBoundingClientRect(), r=dv.getBoundingClientRect(); const out=[...d.querySelectorAll('svg path')].filter(p=>{const b=p.getBoundingClientRect(); return b.width+b.height>0 && b.left>=r.right-2 && b.right>fr.right-1}); const lab=[...d.querySelectorAll('*')].filter(e=>e.children.length===0 && e.textContent.trim().toUpperCase()==='DELIVERABLE' && e.getClientRects().length); return [out.length, lab.length, !!d.querySelector('.cmdlv')]})()""")
      chk("%d - the Component Map: one line with its head from the Deliverable out of the frame (516), no DELIVERABLE label" % w, t, t == ([2, 0, False] if w > 700 else [0, 0, False]))
      await pg.close()
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(600)
    await E("ensureP('R').upstream=true; capsOf()[1].supplier.ut74={R:true}; capsOf()[1].supplier.hand_matrix=mxNorm([{profile:'O',core:true},{profile:'R',core:true}]); remember(); draw()")
    await E("capsOf()[1].supplier.hand_matrix=mxNorm([{profile:'O',core:true}]); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    t = await E("document.querySelector('#view .nav.dock .dst').textContent.trim()")
    chk("Profiles, a UT.7.4 conflict: only the one amber line (421)", t, t == "Something here no longer fits your answer in another step.")
    await E("delete S.decl.entries.profiles.R.upstream; tidyP('R'); remember(); draw()"); print("before the conflict: stepDone(choose), stepOK(params):", await E("[stepDone('choose'), stepOK('params')]"))
    await E("ensureP('O').downstream=true; S.buildOn=false; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(500)
    t = await E("[document.querySelector('#view .nav.dock .dst').textContent.trim(), [...document.querySelectorAll('#view .nav.dock .dst button.lk')].map(b=>b.textContent), (()=>{const st=steps(), i=st.findIndex(x=>x.id==='choose'); return [st[i+1].id, stepOK(st[i+1].id), canGo(st[i+1].id)]})()]")
    chk("Profiles, a Downstream position after no to building on: the line as ruled, no link (420)", t, t[0] == "Something here no longer fits your answer in another step." and t[1] == [])
    chk("going on stays open (no gate at the end of the Licence band)", t[2], t[2][0] == "params" and t[2][1] is True)
    print("errors:", errs); ok &= not errs
    print("r411", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
