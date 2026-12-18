# an Operator answered alone under one of its agreements: the suggested term names the contract with that Operator in place of the agreement, or beside it where only some of its Profiles are answered so
import os, re, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r520, r521, lines_catalogue as LC
SHOT = os.environ.get("SHOT526")
LU = "prParties().find(P => P.who === 'Lunar Logistics')"
DEALS = "(is => { delete S.deployment.propagation; dnList().find(o => o.name === 'Lunar Logistics').deals = is.map(i => ({agreement: agId(cdAgs()[i]), signed_on: '2026-12-01'})); remember(); prClose(); prPick(" + LU + ".id); })"
ALONE = "([i, ls, on]) => { const P = " + LU + ", id = agId(cdAgs()[i]); prReqs(P).filter(r => r.set && r.ag === id && ls.includes(r.l)).forEach(r => prAloneSet(P, r, on)); }"
FORMS = [f for x in LC.STEPS if x[0] == "prop" for k, fs, c in x[2] if k in ("panel title", "panel line") for f in fs]
NAMED = lambda t: any(re.fullmatch(re.sub(r"\\{\w+\\}", "[^,]+?", re.escape(f)), t) for f in FORMS)
CONTRACT = "the contract with Lunar Logistics"
HEADS = "(() => [...document.querySelectorAll('#view .prcard .prpart.mine .prbk')].map(e => [...(e.children.length ? e.children : [e])].filter(x => !x.children.length && (x === e || x.getClientRects().length)).map(x => x.textContent)))()"
HW = "(() => [...document.querySelectorAll('#view .prcard .prpart.mine .pryn>.prhw')].map(e => [e.getClientRects().length > 0, e.textContent]))()"
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await pg.emulate_media(reduced_motion="reduce"); await E(r521.BASE); await wait(400)
  ag = await E("cdAgs().map((a, i) => cdName(a, i))"); API, GEN, LIC = ag[1], ag[2], ag[0]; chk("%d the agreements" % w, ag, API == "API terms" and GEN == "General terms of sale")
  txt = r520.opr(["Openness", "Governance"]); INTO, OWN = "Written into the agreement", "Written into its own contract"
  async def card(say, names, line, shared, blocks):
    await wait(300); t = await E(r521.SEEN); chk("%d %s: the title and the line" % (w, say), t["terms"], t["terms"] == [["Suggested term for " + names, "Write your licence's Requirements into " + line, txt, t["terms"][0][3]]])
    chk("%d %s: both lines in the catalogue" % (w, say), t["terms"][0][:2], all(NAMED(x) for x in t["terms"][0][:2]))
    h, hw = await E(HEADS), await E(HW)
    if blocks is not None:
      own = [b[1] for b in blocks]; want = [[n] + ([OWN] if o and shared != OWN and w == 1440 else []) for n, o in blocks]
      chk("%d %s: the blocks keep their agreement's name, the third head says where it is written" % (w, say), [t["heads"], h], t["heads"] == [["Your licence's Requirement", "Lunar Logistics's Commitment", shared]] and h == want)
      chk("%d %s: narrow, before each yes/no" % (w, say), hw, hw == [[w == 420, OWN if o else INTO] for o in own for _ in (0, 1)])
    chk("%d %s: nothing past the card" % (w, say), None, t["in"]); return t
  to = ", the agreements that govern the supply of Moon Box to Lunar Logistics."
  await E(DEALS + "([1, 2])"); await card("under both, answered with everyone", API + " and " + GEN, API + " and " + GEN + ", the agreements that govern the supply of Moon Box to the Downstream Operators.", INTO, [(API, False), (GEN, False)])
  await E(ALONE, [2, "OG", True]); await card("alone under General terms of sale", "API terms and " + CONTRACT, "API terms and " + CONTRACT + to, INTO, [(API, False), (GEN, True)])
  if SHOT: await pg.screenshot(path=os.path.join(SHOT, "526 - built, alone under one of two, %d.png" % w), full_page=True)
  await E(ALONE, [2, "OG", False]); await E(ALONE, [1, "OG", True]); await card("alone under API terms", GEN + " and " + CONTRACT, GEN + " and " + CONTRACT + to, INTO, [(API, True), (GEN, False)])
  await E(ALONE, [2, "OG", True]); await card("alone under both", CONTRACT, "the contract that governs the supply of Moon Box to Lunar Logistics.", OWN, [(API, True), (GEN, True)])
  await E(ALONE, [2, "OG", False]); await E(ALONE, [1, "G", False]); await card("alone for one Profile of two under API terms", API + ", " + GEN + ", and " + CONTRACT, API + ", " + GEN + ", and " + CONTRACT + to, INTO, [(API, False), (GEN, False)])
  await E(DEALS + "([1])"); await E(ALONE, [1, "O", True]); t = await card("one agreement, alone for one Profile of two", "API terms and " + CONTRACT, "API terms and " + CONTRACT + to, None, None); chk("%d ... its head keeps the agreement" % w, t["heads"], t["heads"][0][2] == "Written into API terms")
  await E(ALONE, [1, "G", True]); t = await card("one agreement, alone for both", CONTRACT, "the contract that governs the supply of Moon Box to Lunar Logistics.", None, None); chk("%d ... its own contract" % w, t["heads"], t["heads"][0][2] == OWN)
if __name__ == "__main__": _prwalk.run("r526", body, (1440, 420))
