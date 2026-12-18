import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r442
PAGE = os.environ.get("ALT_PAGE") or r442.PAGE
SHOT = os.environ.get("SHOT479")
# this Deployment: R C; S U C; O C D; G U C; A C; V C
DOTS = "{R:{core:1}, S:{upstream:1, core:1}, O:{core:1, downstream:1}, G:{upstream:1, core:1}, A:{core:1}, V:{core:1}}"
MX = lambda spec: "mxNorm(Object.entries(%s).map(([l, x]) => ({profile: l, upstream: !!x.u, core: !!x.c, downstream: !!x.d})))" % spec
CAPS = """[{name:'Moon Box', part:'The Deliverable of this Deployment', supplied:false},
  {name:'Sun Box', part:'Lights the yard', supplied:true, supplier:{name:'Anthropic', related_party:false, has_own_licence:true, hand_matrix:%s}},
  {name:'Control Plane', part:'Runs the fleet', supplied:true, supplier:{name:'Advisio', related_party:true, has_own_licence:true, hand_matrix:%s}},
  {name:'Astral Plane', part:'Plans the routes', supplied:true, supplier:{name:'Advisio', related_party:true, has_own_licence:true, hand_matrix:%s}},
  {name:'Lingo', part:'Speaks to the public', supplied:true, supplier:{name:'OpenAI', related_party:false, has_own_licence:true}}]""" % (
  MX("{R:{c:1}, S:{c:1}, O:{c:1, d:1}, G:{c:1}}"), MX("{R:{c:1}, O:{c:1}, A:{c:1}, G:{c:1}}"), MX("{S:{c:1}, O:{c:1}, A:{c:1}, V:{c:1, d:1}}"))
FILL = """(() => { S.deployment.ai_capabilities = %s; const D = %s; LETTERS.forEach(l => { const p = ensureP(l), x = D[l] || {}; p.upstream = !!x.upstream; p.core = !!x.core; p.downstream = !!x.downstream; });
  cdAgs().splice(0); cdAgs().push({kind:'Licence agreement', form:'Licence agreement', dealing:'Moon Box to integrators', carriage:'referenced'}, {kind:'Licence agreement', form:'API terms', dealing:'Moon Box to developers', carriage:'referenced'}, {kind:'Terms of service', form:'General terms of sale', dealing:'Moon Box to the public', carriage:'referenced'});
  S.deployment.downstream_operators = [{name:'Tęczowe Krasnale', has_own_licence:true, hand_matrix:%s, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2026-12-01'}]}, {name:'Lunar Logistics', has_own_licence:true, hand_matrix:%s, deals:[{agreement:agId(cdAgs()[1]), signed_on:'2026-12-02'}]}, {unidentified:true, deals:[{agreement:agId(cdAgs()[2])}]}];
  delete S.deployment.propagation; remember(); goId('prop'); })()""" % (CAPS, DOTS, MX("{S:{c:1}, G:{c:1}, A:{u:1}}"), MX("{R:{c:1}, S:{c:1}, O:{c:1}, G:{c:1}, A:{c:1}}"))
LANES = """(() => [...document.querySelectorAll('#view .prd>svg.cdlinks path.prln[data-pr]')].map(p => { const id = p.dataset.pr, b = document.querySelector('#view .prbox[data-pr="' + id + '"]'), m = document.querySelector('#view .prmarks>.prmk[data-pr="' + id + '"]'), s = getComputedStyle(p);
  return [b && b.querySelector('.nm').textContent, m && m.textContent, s.stroke, s.strokeDasharray, m && m.title]; }))()"""
async def page(b, w, setup=True):
  pg = await b.new_page(viewport={"width": w, "height": 1300}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
  await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=PAGE, content_type="text/html"))
  await pg.route("https://**/*", lambda r: r.fulfill(status=404, body="no"))
  await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r442.SETUP, [])
  if setup: await E(FILL); await pg.wait_for_timeout(800)
  return pg, E, errs
async def lanes(E): return {x[0]: x[1:] for x in await E(LANES)}
async def opn(pg, E, nm):
  await E("nm => [...document.querySelectorAll('#view .prbox')].find(b => b.querySelector('.nm').textContent === nm).click()", nm); await pg.wait_for_timeout(600)
ROWS = "(() => [...document.querySelectorAll('#view .prwin .prrow')].map(r => [(r.querySelector('.seg') ? r.querySelector('.seg').getAttribute('aria-label') : (r.querySelector('.prmk').getAttribute('aria-label') || '').replace(/: (Match|Mismatch|Matrix not known)$/, '')), (r.querySelector('.prmk') || {}).textContent || null, !!r.querySelector('.seg')]))()"
async def yes_all(pg, E):
  n = await E("document.querySelectorAll('#view .prwin .prrow .seg').length")
  for k in range(n):
    await pg.locator("#view .prwin .prrow .seg").nth(k).locator("button", has_text="yes").click(); await pg.wait_for_timeout(250)
MATCH, AMBER, GREY = "rgb(107, 114, 128)", "rgb(183, 121, 31)", "rgb(154, 167, 180)"
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; allerr = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg, E, errs = await page(b, w); allerr += errs
      t = await E("[steps().map(s => s.id).slice(steps().findIndex(s => s.id === 'map'), steps().findIndex(s => s.id === 'prop') + 1), groupOf('prop'), S.at]")
      chk("%d: Propagation after Downstream Operators, in the Value Chain band" % w, t, t == [["map", "dnop", "prop"], "Value Chain", "prop"])
      t = await E("[document.querySelectorAll('#view .prjk').length, document.querySelectorAll('#view .prjk .nmx').length, document.querySelector('#view .prjk .nm').textContent]")
      chk("the jacket once in the middle, this Deployment's Matrix in it", t, t == [1, 1, "Moon Box"])
      t = await E("[...document.querySelectorAll('#view .prbox')].map(b => [b.classList.contains('up') ? 'up' : 'dn', b.querySelector('.k').textContent, b.querySelector('.nm').textContent, !!b.querySelector('.dnspine .nmx'), b.firstElementChild.classList.contains('dnspine')])")
      chk("Suppliers left, Matrix on the right; Operators right, Matrix on the left; unidentified with none", t, t == [["up", "Upstream Supplier's", "Sun Box", True, False], ["up", "Upstream Supplier's", "Control Plane", True, False], ["up", "Upstream Supplier's", "Astral Plane", True, False], ["up", "Upstream Supplier's", "Lingo", True, False],
        ["dn", "Downstream Operator", "Tęczowe Krasnale", True, True], ["dn", "Downstream Operator", "Lunar Logistics", True, True], ["dn", "Unidentified Operators", "General terms of sale", False, False]])
      t = await E("[document.querySelectorAll('#view .prd .prbox .st, #view .prd .prbox .prmk, #view .prd .prbox td.tg, #view .prd .prbox td.ta').length]")
      chk("no marks and no rings on the board's boxes", t, t == [0])
      L = await lanes(E)
      chk("each party its own lane, marked", L, len(L) == 7 and L["Sun Box"][0] == "To do" and L["Control Plane"][0] == "Mismatch" and L["Astral Plane"][0] == "Mismatch" and L["Lingo"][:3] == ["?", GREY, "4px, 4px"] and L["Lingo"][3] == "Matrix not known" and L["Tęczowe Krasnale"][0] == "Mismatch" and L["Lunar Logistics"][0] == "To do" and L["General terms of sale"][0] == "To do")
      t = await E("[...document.querySelectorAll('#view .prd>svg.cdlinks path.prln[data-pr]')].map(p => p.getAttribute('d').match(/[MHV]/g).join(''))")
      chk("square lanes", t, all(set(x) <= set("MHV") for x in t) and len(t) == 7)
      if SHOT: await pg.screenshot(path=SHOT + "/479 - built, closed, %d.png" % w, full_page=True)
      await opn(pg, E, "Sun Box")
      t = await E("(() => { const k = document.querySelector('#view .prd>.prdock'); return k && [k.getAttribute('aria-label'), k.querySelector('.prhalf .sbtx>.k').textContent, k.querySelector('.prhalf .sbtx>.nm').textContent, k.querySelectorAll('.prdom .nmx').length, k.querySelector('.prdom').firstElementChild.classList.contains('prhalf'), getComputedStyle(k).zIndex, !!document.querySelector('#view .cdw>.cdveil')]; })()")
      chk("Sun Box's domino (509): announced with its mark, its own box's kind and name, both Matrices, the party on its side, over the veil", t, t and t[0] == "Sun Box and Moon Box, To do" and t[1] == "Upstream Supplier's" and t[2] == "Sun Box" and t[3] == 2 and t[4] and t[6])
      t = await E(ROWS)
      chk("a yes/no for each Requirement this Deployment sets", t, [x for x in t if x[2]] == [["Sustainability, required of Anthropic: in your agreement with Anthropic", "Match", True], ["Governance, required of Anthropic: in your agreement with Anthropic", "Match", True]])
      if SHOT: await pg.screenshot(path=SHOT + "/479 - built, Sun Box open, %d.png" % w, full_page=True)
      await yes_all(pg, E)
      L = await lanes(E)
      chk("every one yes: Sun Box's lane Match", L["Sun Box"][:2], L["Sun Box"][:2] == ["Match", MATCH])
      await E("document.querySelector('#view .prcard .prclose').click()"); await pg.wait_for_timeout(400)
      await opn(pg, E, "Tęczowe Krasnale"); t = await E(ROWS)
      chk("an Operator lacking a required Profile: its row marked Mismatch, with the yes/no all the same (513)", t, ["Openness, required of Tęczowe Krasnale: they do not hold it", "Mismatch", True] in t)
      await E("prClose()"); await pg.wait_for_timeout(400)
      t = await E("[stepOK('declare'), document.querySelector('#view .prstop') && document.querySelector('#view .prstop').textContent, stepDone('prop')]")
      chk("while any lane is amber: the next band not reached, the stop line", t, t == [False, "3 Mismatches are still open here. They have to be resolved before you can go on.", False])
      if w == 1440:
        await E("(() => { capsOf()[2].supplier.hand_matrix.S.core = true; capsOf()[3].supplier.hand_matrix.G.core = true; dnList()[0].hand_matrix.O.core = true; const P = S.deployment.propagation = S.deployment.propagation || {}; P['s:advisio'] = {'S:up': true, 'G:up': true}; P['o:tęczowe krasnale'] = {'O:down': true}; P['o:lunar logistics'] = {'O:down': true}; P['u:' + agId(cdAgs()[2])] = {'O:down': true}; remember(); draw(); })()"); await pg.wait_for_timeout(500)
        L = await lanes(E); t = await E("[stepOK('declare'), stepDone('prop'), !!document.querySelector('#view .prstop')]")
        chk("all fitting and yes, Lingo still ?: nothing stops", [L["Lingo"][0], [v[0] for v in L.values()].count("Match"), t], L["Lingo"][0] == "?" and [v[0] for v in L.values()].count("Match") == 6 and t == [True, True, False])
      await pg.close()
    print("errors:", allerr); ok &= not allerr
    print("r479", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
