import asyncio, os
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT412")
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R412'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, {name:'Chat GPT', part:'Answers the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true, hand_matrix: mxNorm([{profile:'O', core:true}])}}];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}, {form:'Reseller agreement 2024', dealing:'Moon Box to resellers', carriage:'to_notify'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='agree'; draw();}"""
ST = """(()=>{const li=id=>{const b=document.querySelector('#steps button[data-step='+id+']'); return b&&b.closest('li')}; const c=li('choose'); return {map: stepOK('map'), agree: stepOK('agree'), params: stepOK('params'), cls: c ? c.className : null, seg: c ? getComputedStyle(c.querySelector('.n')).backgroundColor : null, foot: (document.querySelector('#view .nav.dock .dst')||{}).textContent, links: [...document.querySelectorAll('#view .nav.dock .dst button.lk')].map(b=>b.textContent), todo: todoItems().map(x=>JSON.stringify(x)).join(' | '), missing: allMissing().filter(x=>x[0]==='choose').map(x=>x[1]), fwd: !!document.querySelector('#view .nav.dock .n:not([disabled]):not(.off)')}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got if len(str(got)) < 900 else str(got)[:900] + "…"); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1300}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(600)
    await E("for (const l of LETTERS) delete S.decl.entries.profiles[l]; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(600)
    s = await E(ST); print("rail classes of Profiles:", s["cls"], s["seg"])
    chk("no dot in the Matrix: the Component Map and Agreements with Recipients open", [s["map"], s["agree"], s["params"]], s["map"] and s["agree"] and s["params"])
    chk("Profiles to do: not done, not in question", s["cls"], s["cls"] is not None and "done" not in s["cls"].split() and "inq" not in s["cls"].split())
    chk("its foot reads the standard line", s["foot"], s["foot"].strip() == "1 entry is still needed here. You can go on and come back.")
    chk("issue lists the missing Commitment", s["todo"], "At least one Commitment or Requirement" in s["todo"])
    t = await E("[...document.querySelectorAll('#view .nav.dock button, #view .nav.dock a')].map(b=>[b.textContent.trim(), b.disabled, b.className])"); print("nav:", t)
    if SHOT: await pg.screenshot(path=SHOT + "/412 - built, no dot, Profiles.png")
    await E("ensureP('O').downstream=true; remember(); draw()"); await pg.wait_for_timeout(400)
    await E("S.buildOn=false; remember(); S.at='choose'; draw()"); await pg.wait_for_timeout(600)
    s = await E(ST); print("rail classes of Profiles:", s["cls"], s["seg"])
    chk("a misfit Downstream Requirement: the later steps stay open", [s["map"], s["agree"], s["params"]], s["map"] and s["agree"] and s["params"])
    chk("Profiles in question (amber)", [s["cls"], s["seg"]], "inq" in s["cls"].split() and s["seg"] == "rgb(201, 133, 26)")
    chk("the new line naming Building on the Deliverable", [s["foot"], s["links"]], s["foot"].strip() == "A filled position no longer fits your answer under Building on the Deliverable; empty it." and s["links"] == ["Building on the Deliverable"])
    chk("issue lists it and is blocked", s["todo"], "no longer fits your answer under Building on the Deliverable" in s["todo"])
    t = await E("(async()=>{const sc=S.scan; S.scan={b64:'x'}; await publishFiles(); await new Promise(r=>setTimeout(r,100)); S.scan=sc; return [allMissing().length > 0, (document.getElementById('toast')||{}).textContent||null]})()")
    chk("issue refuses while it stands", t, t[0] and t[1] and t[1].startswith("Not yet"))
    if SHOT: await pg.screenshot(path=SHOT + "/412 - built, misfit, Profiles.png")
    await E("S.decl.entries.deployer.legal_name=''; remember(); draw()"); await pg.wait_for_timeout(400)
    t = await E("[deployDone(), stepOK('choose'), stepOK('map'), stepOK('agree'), stepOK('params')]")
    chk("the Deployment band unfinished: the later bands stay closed", t, t[0] is False and not any(t[2:]))
    print("errors:", errs); ok &= not errs
    print("r412", "PASS" if ok else "FAIL")
asyncio.run(main())
