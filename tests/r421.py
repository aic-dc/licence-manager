import asyncio, os, sys, tempfile
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import lines_catalogue as LC
PAGE = os.path.join(_T, "..", "build", "aic-dc-licence-manager.html")
SHOT = os.environ.get("SHOT421")
SUP = "(nm, m) => ({name:'Cap '+nm, part:'Works', supplied:true, supplier:{name:nm, related_party:false, has_own_licence:true, hand_matrix: mxNorm(m)}})"
SETUP = """async()=>{const root=await navigator.storage.getDirectory(); const d=await root.getDirectoryHandle('R421'+Math.random(),{create:true}); await store.useDir(d); store.me='T'; store.safety={by:'t',confirmed_on:'2026-12-14'}; await newLicence(); const _e=S.decl.entries; _e.deliverable='Moon Box'; _e.deployer.legal_name='Ceres Ltd'; _e.deployer.legal_form_and_registration='Company'; S.aiAtWork=true; S.delivIsAI=true; S.hasUp=true; S.supplied=true; S.supplyTo='external'; S.buildOn=true; S.moneyRevenue=true; ensureP('O').core=true; const sup=%s;
  S.deployment.ai_capabilities=[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false}, sup('OpenAI',[{profile:'O',core:true}]), sup('Anthropic',[{profile:'O',core:true}])];
  S.deployment.supply_agreements=[{form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}];
  _e.published_at={page:'https://flowers.example/aic-dc/8owers'}; remember(); gateMoved(); S.at='choose'; draw();}""" % SUP
FOOT = "(()=>{const d=document.querySelector('#view .nav.dock .dst'); return d ? [d.textContent.trim(), d.querySelectorAll('a, button').length, d.querySelectorAll('p').length] : null})()"
F = LC.AMBER
LC_STATES = [("as set", "0"),
  ("a filled position that no longer fits", "ensureP('O').downstream=true; S.buildOn=false; remember(); draw()"),
  ("closed by answers", "delete S.decl.entries.profiles.O.downstream; tidyP('O'); S.buildOn=true; S.supplied=false; S.moneyRevenue=false; S.hasUp=false; remember(); draw()"),
  ("the Deliverable not an AI Capability", "S.supplied=true; S.moneyRevenue=true; S.hasUp=true; S.delivIsAI=false; remember(); draw()"),
  ("a Commitment required", "S.delivIsAI=true; S.deployment.requirements_received=[{profile:'R', set_by:'Lunar Logistics', position:'downstream operator'}]; remember(); draw()"),
  ("a Pre-existing Agreement, no Operator", "Object.assign(S.deployment.supply_agreements[0], {pre_existing:true, downstream:true}); remember(); draw()"),
  ("Access held, nothing marked", "ensureP('A').core=true; remember(); draw()"),
  ("Access held, one agreement marked", "S.deployment.supply_agreements[0]._access={free:true}; remember(); draw()"),
  ("no AI Capability", "S.aiAtWork=false; remember(); draw()")]
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    pg = await b.new_page(viewport={"width": 1440, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
    await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
    await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(SETUP); await pg.wait_for_timeout(700)
    t = await E(FOOT); chk("no amber dot: the step's usual line", t, t[0] in (LC.OK,) or LC.matches("choose", t[0]))
    await E("ensureP('O').downstream=true; S.buildOn=false; remember(); draw()"); await pg.wait_for_timeout(500)
    t = await E(FOOT); chk("one Deployment-band conflict (Building on the Deliverable): the one-answer line, no link, nothing else", t, t == [F[0], 0, 1])
    if SHOT: await pg.screenshot(path=SHOT + "/421 - built, one answer in another step.png")
    await E("ensureP('R').upstream=true; remember(); draw()"); await pg.wait_for_timeout(500)
    t = await E(FOOT); chk("and one from the Component Map (R upstream, its Suppliers not holding it): other steps", t, t == [F[2], 0, 1])
    await E("delete S.decl.entries.profiles.O.downstream; S.buildOn=true; remember(); draw()"); await pg.wait_for_timeout(500)
    t = await E(FOOT); chk("two from the Component Map (OpenAI and Anthropic without R): answers in another step", t, t == [F[1], 0, 1])
    t = await E("allMissing().filter(x=>x[0]==='choose').length"); chk("still counted on the checklist, so issue stays blocked", t, t >= 1)
    await E("delete S.decl.entries.profiles.R.upstream; tidyP('R'); remember(); draw()"); await pg.wait_for_timeout(400)
    # a position that comes to be required where none is filled
    await E("ensureP('S').core=true; S.deployment.requirements_received=[{profile:'G', set_by:'Lunar Logistics', position:'downstream operator'}]; remember(); draw()"); await pg.wait_for_timeout(500)
    t = await E("(()=>{const b=document.querySelector('#view tr[data-l=\"G\"] button.mxd[data-k=\"core\"]'); return [b.className, getComputedStyle(b.querySelector('.face.open')).color, (S.deployment.requirements_received||[]).map(x=>x.profile+' '+x.set_by)]})()")
    chk("Governance required by a Requirement received, empty: its dot amber, empty", t, "amber" in t[0].split() and "on" not in t[0].split() and t[1] == "rgb(154, 91, 19)" and t[2] == ["G Lunar Logistics"])
    t = await E(FOOT); chk("the same one-answer line counts it", t, t == [F[0], 0, 1])
    await pg.locator('#view tr[data-l="G"] button.mxd[data-k="core"]').hover(); await pg.wait_for_timeout(400)
    t = await E("(()=>{const c=document.querySelector('.clcard.mxcard'); return c ? [...c.querySelectorAll('.clb p')].map(p=>p.textContent) : null})()")
    chk("its card says why", t, t == ["Lunar Logistics requires this Profile of you (UT.7.5). It is held once it is a Commitment here."])
    if SHOT: await pg.screenshot(path=SHOT + "/421 - built, a required Commitment.png")
    await E("clClose(); ensureP('G').core=true; remember(); draw()"); await pg.wait_for_timeout(400)
    t = await E(FOOT); chk("filled: no amber line", t, t[0] not in F)
    # the catalogue
    fd, path = tempfile.mkstemp(suffix=".md"); os.close(fd); n = LC.write(path); txt = open(path).read(); os.remove(path)
    ids = await E("steps().map(x=>x.id)"); names = await E("steps().map(x=>x.t)")
    chk("the catalogue lists Profiles with the three forms", n, "## Profiles" in txt and all(f in txt for f in F))
    cat = [s[0] for s in LC.STEPS]; chk("it lists every step in the bar", [i for i in ids if i not in cat], all(i in cat for i in ids))
    seen = []
    for i in ids:
      await E("S.at=%r; draw()" % i); await pg.wait_for_timeout(250)
      t = await E(FOOT)
      if t and t[0]: seen.append([i, t[0], LC.matches(i, t[0])])
    chk("every visible foot line is in the catalogue", [x for x in seen if not x[2]], all(x[2] for x in seen))
    # and every note, warning, band card, dot card and checklist note the walk can reach, in its states
    met, unknown, texts = set(), [], set()
    for nm, js in LC_STATES:
      await E(js); await pg.wait_for_timeout(300)
      for w, t in await E(LC.GATHER):
        met.add(w.split(" ")[1] if " " in w and not w.startswith(("band", "checklist")) else w)
        texts.add(t)
        if not LC.known(t): unknown.append([nm, w, t])
    chk("the kinds of text met", sorted(met), {"foot", "note", "warning", "dot", "band card", "checklist note"} <= met)
    chk("every text met is in the catalogue", unknown, not unknown)
    want = ["Which agreement regulates the uptake of the Deliverable consistent with the commitments of the Access Profile?", "No Operator named; the agreement stands for them.", "Reciprocity · Commitment: required by a Requirement received (UT.7.5)"]
    chk("among them the Access box, a note on Downstream Operators, a checklist note", [x for x in want if x not in texts], all(x in texts for x in want))
    print("errors:", errs); ok &= not errs
    print("r421", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
