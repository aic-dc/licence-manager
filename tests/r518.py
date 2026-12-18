# the card's heads on Propagation name whose Requirement and whose Commitment, and where it is written; the suggested term's line says which agreement it goes into
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r513, r514
SHOT = os.environ.get("SHOT518")
W = "Write your licence's "
SAY = "(() => [...document.querySelectorAll('#view .prcard .prrow')].map(r => [(r.querySelector('.seg') || {}).ariaLabel || null, (r.querySelector('.prrm .prmk') || {}).ariaLabel || null]))()"
LINES = """(() => [...document.querySelectorAll('#view .prcard .prhead>*')].filter(e => e.getClientRects().length && e.textContent).map(e => { const r = e.getBoundingClientRect(), s = getComputedStyle(e); return [e.textContent, Math.round(r.height / parseFloat(s.lineHeight)), e.scrollHeight <= e.clientHeight + 1, s.fontSize, s.color]; }))()"""
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await pg.emulate_media(reduced_motion="reduce"); await E(r514.SETUP); await wait(500)
  async def at(nm): await E(r514.PICK + "('%s')" % nm); await wait(500)
  async def seen(say, heads, helps):
    t = await E(r513.CARD); h = [x["heads"] for x in t]; chk("%d %s: the heads" % (w, say), h, h == heads)
    k = [x["help"] for x in await E(r514.TERMS)]; chk("%d %s: the suggested term's line" % (w, say), k, k == helps)
    v = await E("document.querySelector('#view .prdock .prcard').innerText"); chk("%d %s: no Required of on the screen" % (w, say), None, "required of" not in v.lower() and "One term for everything" not in v)
    if w == 1440: l = await E(LINES); chk("%d %s: each head whole, on two lines at most" % (w, say), l, l and all(x[1] <= 2 and x[2] for x in l))
    else:
      n = await E("[...document.querySelectorAll('#view .prcard .prhw')].filter(e => e.getClientRects().length).map(e => e.textContent)"); one = [z for p in t for hd in p["heads"] for z in hd[1:]]; chk("%d %s: the heads' words before each value" % (w, say), n, n and set(n) == set(one))
      o = await E("(() => { const c = document.querySelector('#view .prcard').getBoundingClientRect(); return [...document.querySelectorAll('#view .prcard .prrow *')].every(e => { const r = e.getBoundingClientRect(); return !r.width || (r.left >= c.left && r.right <= c.right + .5); }); })()"); chk("%d %s: nothing past the card" % (w, say), o, o)
  async def shot(name):
    if not SHOT: return
    await pg.locator("#view .prcard .cdref .hd").first.click(); await wait(300); v = pg.viewport_size; await pg.set_viewport_size({"width": w, "height": await E("document.documentElement.scrollHeight") + 60}); await wait(400)
    await pg.screenshot(path=os.path.join(SHOT, "518 - built, %s, %d.png" % (name, w))); await pg.set_viewport_size(v); await wait(200); await E("prTermFold()"); await wait(150)
  YR = "Your licence's Requirement"; UPH = [YR, "Advisio's Commitment", "Written into your agreement with Advisio"]; TH = ["Advisio's Requirement", "Your Commitment"]
  await at("Control Plane"); await seen("a Supplier with both parts, one Capability", [[UPH], [TH]], [W + "Requirements into the agreement that governs the supply of Control Plane by Advisio to your Deployment."])
  t = await E(SAY); chk("%d the accessible names unchanged" % w, t, t[0] == ["Sustainability, required of Advisio: in your agreement with Advisio"] * 1 + ["Sustainability, required of Advisio: in your agreement with Advisio: Match"] and t[2] == ["Governance, required of Advisio: they do not hold it", "Governance, required of Advisio: they do not hold it: Mismatch"] and t[4] == [None, "Access, required of you by Advisio: Match"])
  g = await E("[...document.querySelectorAll('#view .prcard .prhead>.prti')].map(e => { const s = getComputedStyle(e); return [s.fontWeight, s.fontSize]; })"); chk("%d the first head has the part's title's look" % w, g, g == [["600", "15px"]] * 2)
  await shot("a Supplier")
  await E(r514.UP("S")); await wait(500); await seen("one Profile required of a Supplier", [[UPH], [TH]], [W + "Requirement into the agreement that governs the supply of Control Plane by Advisio to your Deployment."])
  await E(r514.UP("SOGA")); await E("capsOf().find(c => c.name === 'Astral Plane').supplier.name = 'Advisio'; remember()"); await at("Control Plane")
  order = await E("capsOf().filter(c => c.supplier && c.supplier.name === 'Advisio').map(c => c.name)"); k = [x["help"] for x in await E(r514.TERMS)]
  chk("%d two Capabilities of one Supplier, both named" % w, k, order == ["Control Plane", "Astral Plane"] and k == [W + "Requirements into the agreement that governs the supply of Control Plane and Astral Plane by Advisio to your Deployment."])
  await E("window._l = capsOf().find(c => c.name === 'Lingo').supplier; window._ln = _l.name; _l.name = 'Advisio'; remember()"); await at("Control Plane"); k = [x["help"] for x in await E(r514.TERMS)]
  chk("%d three: the Oxford comma" % w, k, k == [W + "Requirements into the agreement that governs the supply of Control Plane, Astral Plane, and Lingo by Advisio to your Deployment."]); await E("_l.name = _ln; remember()")
  # Operators
  OP = "Lunar Logistics's Commitment"; inA = lambda a: " into %s, the agreement that governs the supply of Moon Box to the Downstream Operators." % a
  await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); L.push({name: 'Orbit A', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}]}); remember(); })()")
  await at("Lunar Logistics"); await seen("an Operator under a shared agreement, one Profile", [[[YR, OP, "Written into API terms"]]], [W + "Requirement" + inA("API terms")])
  await shot("an Operator")
  await E("(() => { ensureP('S').downstream = true; remember(); })()"); await at("Lunar Logistics"); k = [x["help"] for x in await E(r514.TERMS)]; chk("%d ... several Profiles" % w, k, k == [W + "Requirements" + inA("API terms")]); await E("(() => { ensureP('S').downstream = false; remember(); })()"); await at("Lunar Logistics")
  await r513.ans(pg, 0, "yes"); await pg.locator("#view .prdock .prshl", has_text="alone").first.click(); await wait(500)
  await seen("an Operator answered alone", [[[YR, OP, "Written into its own contract"]]], [W + "Requirement into the contract that governs the supply of Moon Box to Lunar Logistics."])
  await shot("an Operator answered alone")
  await pg.locator("#view .prdock .prshl", has_text="Use the answer").first.click(); await wait(400)
  await E("dnList().find(o => o && o.name === 'Lunar Logistics').deals.push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-02'}); remember()"); await at("Lunar Logistics")
  await seen("an Operator under two agreements", [[[YR, OP, "Written into the agreement"]]], [W + "Requirement into API terms and Licence agreement, the agreements that govern the supply of Moon Box to the Downstream Operators."])
  await shot("an Operator under two agreements")
  await at("General terms of sale"); await seen("Unidentified Operators", [[[YR, "Written into these general terms"]]], [W + "Requirement" + inA("General terms of sale")])
  await shot("Unidentified Operators")
  # the term open makes the board taller: every box stays on its lane; narrow, the note on the Operators has the card's width
  OFF = """(() => { const at = e => { const r = e.getBoundingClientRect(); return r.top + r.height / 2; }; return prParties().map(P => { const b = document.querySelector('#view .prd>.prcol .prbox[data-pr="' + P.id + '"]'), m = document.querySelector('#view .prd .prmk[data-pr="' + P.id + '"]'); return b && m ? Math.round(Math.abs(at(b) - at(m))) : null; }); })()"""
  await at("Control Plane"); a = await E(OFF); await pg.locator("#view .prcard .cdref .hd").first.click(); await wait(400); c = await E(OFF); await E("prTermFold()")
  if w == 1440: chk("%d the suggested term open: every box on its lane" % w, [a, c], len(c) >= 6 and all(x is not None and x <= 1 for x in a + c))
  else:
    await at("Lunar Logistics"); n = await E("(() => { const r = document.querySelector('#view .prcard .prsh').getBoundingClientRect(), p = document.querySelector('#view .prcard .prrow').getBoundingClientRect(), q = document.querySelector('#view .prcard .prw').getBoundingClientRect(); return [Math.round(r.width), Math.round(p.width), r.top >= q.bottom]; })()"); chk("%d the note under the name at the card's width" % w, n, n[0] >= n[1] - 2 and n[2])
  # a long name keeps the head to two lines and moves no column
  await E("capsOf().filter(c => c.supplier && c.supplier.name === 'Advisio').forEach(c => { c.supplier.name = 'The Very Long Name of a Supplier International Holding'; }); remember()"); await at("Control Plane")
  if w == 1440: l = await E("[...document.querySelectorAll('#view .prcard .prhead>.prch')].slice(0, 2).map(e => [Math.round(e.getBoundingClientRect().height / parseFloat(getComputedStyle(e).lineHeight)), Math.round(e.getBoundingClientRect().width), e.title === e.textContent])"); chk("%d a long name: two lines, the columns where they were, the whole words in the title" % w, l, l == [[2, 118, True], [2, 180, True]])
  # the panel on Carrying the Licence keeps its line
  await E("goId('agree')"); await wait(500); k = await E("(document.querySelector('#cdtrmp .help') || {}).textContent"); chk("%d Carrying the Licence keeps its own line" % w, k, k == "It can stand in any agreement: it binds only Recipients who supply Moon Box onward in a product or service of their own.")
if __name__ == "__main__": _prwalk.run("r518", body, (1440, 420))
