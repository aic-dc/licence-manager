import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT405")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R405'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Flowers B.V.'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=false; S.moneyRevenue=true; ensureP('O').core=true; ensureP('R').upstream=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, ut74:{R:true}, hand_matrix: mxNorm([{profile:'O', core:true}, {profile:'R', core:true}])}}];
  _e.published_at={page:'https://flowers.example/aic-dc/'}; remember(); gateMoved(); S.at='map'; draw();}"""
ADD = """capsOf().push({name:'Claude', part:'Writes the summaries', supplied:true, supplier:{name:'Anthropic', related_party:false, has_own_licence:true, ut74:{R:true}, hand_matrix: mxNorm([{profile:'O', core:true}])}}); remember(); draw()"""
BAR = """(()=>{const li=document.querySelector('#steps button[data-step=choose]').closest('li'), n=li.querySelector('.n'); let g=li.previousElementSibling; while(g && !g.classList.contains('grp')) g=g.previousElementSibling; const d=getComputedStyle(g,'::before'); return {cls: li.className.split(' ').filter(c=>['done','inq','part'].includes(c)).sort().join(' '), bg: getComputedStyle(n).backgroundColor, band: g.textContent.trim(), dot: d.content !== 'none' && d.content !== '' ? [d.width, d.height, d.backgroundColor] : null}})()"""
AMBER = "rgb(201, 133, 26)"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
      t = await E("['ident','deployer','caps','recip','rev','choose','params','pubpage'].filter(id=>steps().some(s=>s.id===id)).map(id=>[id, stepDone(id)])")
      chk("%d - every step of Deployment and Licence answered" % w, t, all(x[1] for x in t))
      t = await E(BAR); chk("%d - before: Profiles done blue, no dot" % w, t, t["cls"] == "done" and t["bg"] != AMBER and t["dot"] is None)
      await E(ADD); await pg.wait_for_timeout(500)
      t = await E(BAR); chk("%d - a Supplier without R added on the Component Map: seen from the map, Profiles amber and the dot before Licence" % w, [await E("S.at"), t], await E("S.at") == "map" and t["cls"] == "done inq" and t["bg"] == AMBER and t["band"].startswith("Licence") and t["dot"] == ["7px", "7px", AMBER])
      if w == 420:
        await pg.locator(".rail > .fold").click(); await pg.wait_for_timeout(400)
        await pg.wait_for_timeout(600); t = await E("['choose','params'].map(id=>getComputedStyle(document.querySelector('#steps button[data-step='+id+']'),'::after').borderRightColor)")
        chk("420 - the step menu marks Profiles the same way: its check amber, the next step's blue", t, t[0] == AMBER and t[1] != AMBER)
        if SHOT: await pg.screenshot(path=SHOT + "/405 - built, in question, the step menu, 420.png")
        await E("closeFold()")
      elif SHOT: await pg.screenshot(path=SHOT + "/405 - built, in question, from the map, 1440.png")
      await E("goId('choose')"); await pg.wait_for_timeout(500)
      t = await E("[S.at, document.querySelector('#view .nav.dock .dst').textContent.trim()]"); bar = await E(BAR)
      chk("%d - on Profiles: the foot counts the entry, the current segment stays amber" % w, [t, bar], t == ["choose", "1 entry is still needed here. You can go on and come back."] and bar["bg"] == AMBER and bar["cls"] == "done inq")
      if SHOT: await pg.screenshot(path=SHOT + "/405 - built, in question, Profiles, %d.png" % w)
      await pg.locator('#view tr[data-l="R"] button.mxd[data-k="upstream"]').click(force=True); await pg.wait_for_timeout(500)
      t = await E("[!!S.decl.entries.profiles.R && !!S.decl.entries.profiles.R.upstream, document.querySelector('#view .nav.dock .dst').textContent.trim()]"); bar = await E(BAR)
      chk("%d - the cell emptied: blue again, no dot, This step looks complete." % w, [t, bar], t == [False, "This step looks complete."] and bar["cls"] == "done" and bar["bg"] != AMBER and bar["dot"] is None)
      if SHOT: await pg.screenshot(path=SHOT + "/405 - built, settled, Profiles, %d.png" % w)
      await E("ensureP('R').upstream=true; capsOf()[2].supplier.hand_matrix = mxNorm([{profile:'O', core:true}, {profile:'R', core:true}]); remember(); draw()"); await pg.wait_for_timeout(400)
      bar = await E(BAR); chk("%d - or the Supplier given R: blue, no dot" % w, bar, bar["cls"] == "done" and bar["dot"] is None)
      await E("capsOf()[2].supplier.hand_matrix = mxNorm([{profile:'O', core:true}]); delete S.decl.entries.deployer.legal_form_and_registration; remember(); draw()"); await pg.wait_for_timeout(400)
      t = await E("(()=>{const li=document.querySelector('#steps button[data-step=deployer]').closest('li'); return [li.className.split(' ').filter(c=>['done','inq','part'].includes(c)).join(' '), getComputedStyle(li.querySelector('.n')).backgroundColor]})()")
      chk("%d - a step with a question of its own unanswered stays light blue" % w, t, t[0] == "part" and t[1] != AMBER and "inq" not in t[0])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r405", "PASS" if ok else "FAIL")
asyncio.run(main())
