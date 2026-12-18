# Propagation's foot in the form of the other feet: what is still needed, with its count; and the catalogue's section on the step
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479, lines_catalogue as LC
SHOT = os.environ.get("SHOT523")
A = lambda n: "1 answer is still needed here before you can go on." if n == 1 else "%d answers are still needed here before you can go on." % n
M = lambda n: "1 Mismatch is still open here. It has to be resolved before you can go on." if n == 1 else "%d Mismatches are still open here. They have to be resolved before you can go on." % n
OK = "This step looks complete."
# every Commitment held and every answer yes; Lingo's Matrix not known; Lunar Logistics and Orbit A under one agreement
FULL = """(() => { const c = capsOf(), L = dnList(), lu = L.find(o => o.name === 'Lunar Logistics'); c[1].supplier.hand_matrix.S.core = true; c[2].supplier.hand_matrix.S.core = true; c[3].supplier.hand_matrix.G.core = true; L[0].hand_matrix.O.core = true; LETTERS.forEach(l => { ensureP(l).core = true; });
  if (!L.some(o => o.name === 'Orbit A')) L.push({name: 'Orbit A', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}]});
  prParties().filter(P => prSt(P) !== 'unk').forEach(P => prReqs(P).filter(r => r.set).forEach(r => prSet(P, r, true))); remember(); goId('prop'); })()"""
FOOT = "(() => { const d = document.querySelector('#view .nav.dock .dst'), p = d.querySelector('p'); return {p: d.querySelectorAll('p').length, t: d.textContent.trim(), amber: p.classList.contains('prstop') && /--warn/.test(p.getAttribute('style') || ''), next: (document.querySelector('#view .nav .dk.n .nm') || {}).textContent || null, open: prOpen().length, go: stepOK('declare')}; })()"
PUT = "([who, l, v]) => { const P = prParties().find(P => P.who === who), r = prReqs(P).find(r => r.set && r.l === l); prSet(P, r, v === null ? undefined : v); }"
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await E(r479.FILL); await wait(300)
  async def foot(say, words, n=0):
    await wait(200); t = await E(FOOT); stop = words != OK
    chk("%d %s" % (w, say), t, t["p"] == 1 and t["t"] == words and t["amber"] == stop and (t["open"] > 0) == stop and (t["next"] is None or not stop) and LC.matches("prop", t["t"]) and t["go"] == (not stop))
    if SHOT and n:
      v = pg.viewport_size; await pg.set_viewport_size({"width": w, "height": await E("document.documentElement.scrollHeight") + 60}); await wait(400); await pg.screenshot(path=os.path.join(SHOT, "523 - built, %s, %d.png" % (n, w))); await pg.set_viewport_size(v); await wait(200)
  # the Deployment as it stands: three Commitments missing
  await E("PRE_RELEASE = false"); await foot("as it stands, three Commitments missing and no answer yet", M(3)); await E(FULL); await foot("nothing open, Lingo's Matrix not known: complete", OK, "nothing open"); t = await E("[prSt(prParties().find(P => P.nm === 'Lingo')), vEndOK(), (document.querySelector('#view .nav .dk.n .nm') || {}).textContent || null]"); chk("%d ... Lingo reads ?, and End of this version stands at the right where the step may be left" % w, t, t[0] == "unk" and (t[2] == "End of this version") == t[1])
  await E(PUT, ["Anthropic", "S", None]); await foot("one answer missing", A(1), "one answer missing")
  await E(PUT, ["Anthropic", "S", False]); await foot("answered no, it is still needed", A(1))
  await E(PUT, ["Lunar Logistics", "O", None]); n = await E("prParties().filter(P => prSt(P) !== 'unk').reduce((a, P) => a + prReqs(P).filter(r => r.set && prAns(P, r) !== true).length, 0)"); await foot("three lines missing, two of them one shared answer, which counts once", A(2)); chk("%d ... three lines" % w, n, n == 3)
  await E(PUT, ["Advisio", "G", None]); n = await E("prParties().filter(P => P.who === 'Advisio').length"); await foot("a Supplier's answer for both its Capabilities counts once too", A(3), "three answers missing"); chk("%d ... two Capabilities" % w, n, n == 2)
  await E("prAloneSet(prParties().find(P => P.who === 'Orbit A'), prReqs(prParties().find(P => P.who === 'Orbit A')).find(r => r.set), true)"); await foot("Orbit A answered for alone: its own answer counts beside the shared one", A(4)); await E("prAloneSet(prParties().find(P => P.who === 'Orbit A'), prReqs(prParties().find(P => P.who === 'Orbit A')).find(r => r.set), false)")
  await E("capsOf()[1].supplier.hand_matrix.S.core = false; remember(); draw()"); await foot("one Mismatch with answers missing: it stands alone", M(1), "one Mismatch")
  await E("dnList()[0].hand_matrix.O.core = false; remember(); draw()"); await foot("two Mismatches with answers missing", M(2), "two Mismatches")
  await E(FULL); await E("capsOf()[1].supplier.hand_matrix.S.core = false; remember(); draw()"); await foot("one Mismatch, every answer yes", M(1))
  # what the party requires and is not held here is a Mismatch too
  await E(FULL); await E("ensureP('O').core = false; remember(); draw()"); n = await E("prParties().filter(P => prSt(P) !== 'unk').reduce((a, P) => a + prReqs(P).filter(r => !r.set && r.fit === false).length, 0)"); chk("%d a Profile a party requires and this Deployment does not hold" % w, n, n >= 1); await foot("... counted as one Mismatch, however many require it", M(1))
  # the same while a card is open, and at once on an answer
  await E(FULL); await E("prPick(prParties().find(P => P.who === 'Anthropic').id)"); await wait(900); await pg.locator("#view .prcard .prpart.mine .seg button", has_text="no").first.click(); await foot("answered in an open card, the foot follows at once", A(1)); await E("prClose()"); await wait(500)
  # the catalogue
  sec = [s for s in LC.STEPS if s[0] == "prop"]; order = [s[0] for s in LC.STEPS]; ids = await E("steps().map(x => x.id)"); chk("%d the catalogue has a section Propagation, after Downstream Operators, in the bar's order, every line with when it shows" % w, [s[1] for s in sec], len(sec) == 1 and sec[0][1] == "Propagation" and order.index("dnop") + 1 == order.index("prop") == order.index("vend") - 1 and all(c for k, f, c in sec[0][2]) and ids.index("prop") == ids.index("dnop") + 1)
  SECT = [s for s in LC.STEPS if s[0] in ("prop", "vend")]; met, miss = {}, set()
  for js in ("0", "delete S.deployment.propagation; remember(); draw()", "capsOf()[1].supplier.hand_matrix.S.core = false; remember(); draw()", "ensureP('V').downstream = true; ensureP('S').upstream = false; remember(); draw()",
             "(o => o.deals.push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-02'}))(dnList().find(o => o.name === 'Lunar Logistics')); (o => o.deals.push({agreement: agId(cdAgs()[1])}))(dnList().find(o => dnIdent(o) === 'u')); remember(); draw()",
             "(P => prReqs(P).filter(r => r.set).forEach(r => prAloneSet(P, r, true)))(prParties().find(P => P.who === 'Orbit A'))", "prParties().filter(P => P.side === 'down').forEach(P => prReqs(P).filter(r => r.set).forEach(r => prSet(P, r, true)))",
             "capsOf()[1].supplier.has_own_licence = false; dnList().forEach(o => { o.deals = []; }); remember(); draw()", "LETTERS.forEach(l => { ensureP(l).upstream = false; }); remember(); draw()"):
    await E(js); await wait(200)
    for k, t in await E(LC.GATHER):
      if not k.startswith(("prop", "vend")): continue
      met[t] = k
      if not LC.known(t, SECT): miss.add((k, t))
  chk("%d every line met on Propagation and on the closing screen is in their sections" % w, sorted(miss) or len(met), not miss and len(met) > 60)
  need = [("foot", A(1)), ("grey", "One answer for every Operator under this agreement."), ("grey", "Counts for every Operator under this agreement."), ("closing", "This version of the Licence Manager ends here.")]
  lack = [x[1] for x in need[1:] if x[1] not in met] + [x for x in ("Copy", "Downstream Operator", "Sync now") if x not in met] + [n for n, ok in (("a term for two agreements", any(t.startswith("Suggested term for ") and " and " in t for t in met)), ("a term for a contract alone", any("for the contract with" in t for t in met)), ("no licence", any("has issued no AIC-DC licence" in t for t in met))) if not ok]
  chk("%d among them each kind of line" % w, lack, not lack)
  t = LC.known("Something in the value chain is still open; resolve it before you can go on."); chk("%d the old line is in it no more" % w, t, not t and "Something in the value chain" not in await E("document.documentElement.outerHTML"))
if __name__ == "__main__": _prwalk.run("r523", body, (1440, 420))
