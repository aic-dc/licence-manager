# a party under several agreements: one head, each agreement's name over its Profiles, one suggested term for all of them
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r514, r517, r520
SHOT = os.environ.get("SHOT521")
YR = "Your licence's Requirement"; INTO = "Written into the agreement"
ONE = "One answer for every Operator under this agreement."; CNT = "Counts for every Operator under this agreement."
SEEN = """(() => { const c = document.querySelector('#view .prcard'), m = c.querySelector('.prpart.mine'), C = c.getBoundingClientRect(), cs = e => getComputedStyle(e);
  return {order: [...m.children].map(e => e.matches('.prhead') ? 'head' : e.matches('.prbk') ? 'name' : e.matches('.prrow') ? 'row' : e.matches('.cdref') ? 'term' : '?').join(' '), heads: [...m.querySelectorAll('.prhead')].map(x => [...x.children].map(y => y.textContent)), names: [...m.querySelectorAll('.prbk')].map(e => e.textContent),
    look: [...m.querySelectorAll('.prbk')].map(e => { const s = cs(e); return [s.fontSize, s.fontWeight, s.color, s.fontFamily === cs(m.querySelector('.prti')).fontFamily, s.borderTopWidth, s.borderTopColor, Math.round(e.getBoundingClientRect().width) === Math.round(m.getBoundingClientRect().width)]; }),
    rows: [...m.querySelectorAll('.prrow')].map(r => ({nm: r.querySelector('.prw').firstChild.textContent, sh: r.querySelector('.prsh') ? [...r.querySelector('.prsh').childNodes].filter(x => x.nodeType === 3).map(x => x.textContent).join('') : null, lk: [...r.querySelectorAll('.prshl')].map(x => x.textContent), say: r.querySelector('.seg').getAttribute('aria-label'), ans: (r.querySelector('.seg>button[aria-pressed=true]') || {textContent: null}).textContent})),
    terms: [...c.querySelectorAll('.cdref')].map(p => [p.querySelector('.hd .t').textContent, p.querySelector('.help').textContent, p.querySelector('.reftxt').textContent, p.classList.contains('on')]), in: [...c.querySelectorAll('*')].every(e => { const r = e.getBoundingClientRect(); return !r.width || (r.left >= C.left - .5 && r.right <= C.right + .5); })}; })()"""
BASE = """(() => { LETTERS.forEach(l => { const p = ensureP(l); p.downstream = l === 'O' || l === 'G'; p.core = true; }); delete S.deployment.propagation; const L = S.deployment.downstream_operators, g = cdAgs(), lu = L.find(o => o.name === 'Lunar Logistics'), u = L.find(o => dnIdent(o) === 'u'), id = i => agId(g[i]);
  lu.deals = [{agreement: id(1), signed_on: '2026-12-01'}, {agreement: id(0), signed_on: '2026-12-02'}]; u.deals = [{agreement: id(2)}, {agreement: id(0)}]; L.push({name: 'Orbit A', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: id(1), signed_on: '2026-12-01'}]}); remember(); goId('prop'); })()"""
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await pg.emulate_media(reduced_motion="reduce"); ag = None
  await E(BASE); await wait(500); ag = await E("cdAgs().map((a, i) => cdName(a, i))"); chk("%d the agreements" % w, ag, len(ag) >= 3)
  pick = lambda js: E("(() => { prClose(); prPick(prParties().find(P => %s).id); })()" % js); UN, LU, OA = "P.un", "P.who === 'Lunar Logistics'", "P.who === 'Orbit A'"
  NO = pg.locator("#view .prcard .prno"); txt = r520.opr(["Openness", "Governance"])
  async def shot(name):
    if not SHOT: return
    await pg.mouse.move(3, 3); v = pg.viewport_size; await pg.set_viewport_size({"width": w, "height": await E("document.documentElement.scrollHeight") + 60}); await wait(400); await pg.screenshot(path=os.path.join(SHOT, "521 - built, %s, %d.png" % (name, w))); await pg.set_viewport_size(v); await wait(250)
  async def card(say, names, head, alone):
    t = await E(SEEN); n = len(names); L = r520.ox(names)
    chk("%d %s: one head row, then each agreement's name over its Profiles, one term at the end" % (w, say), [t["order"], t["heads"], t["names"]], t["order"] == "head " + "name row row " * n + "term" and t["heads"] == [head] and t["names"] == names)
    chk("%d %s: the names 14px, 600, in the sans; a hairline over each but the first" % (w, say), t["look"], all(x[:4] == ["14px", "600", "rgb(24, 24, 22)", True] and x[6] for x in t["look"]) and t["look"][0][4] == "0px" and all(x[4:6] == ["1px", "rgb(203, 211, 220)"] for x in t["look"][1:]))
    chk("%d %s: one suggested term, every name in it" % (w, say), t["terms"], len(t["terms"]) == 1 and t["terms"][0][:3] == ["Suggested term for " + L, "Write your licence's Requirements into " + L + ", the agreements that govern the supply of Moon Box to the Downstream Operators.", txt])
    chk("%d %s: the yes/no named with its agreement, nothing past the card" % (w, say), [x["say"] for x in t["rows"]], [x["say"].rsplit(": in ", 1)[1] for x in t["rows"]] == [a for a in names for _ in (0, 1)] and t["in"])
    return t
  # Unidentified Operators under two, then three
  await pick(UN); await wait(500); t = await card("Unidentified Operators, two agreements", [ag[2], ag[0]], [YR, INTO], False)
  chk("%d the grey line where several deal under the agreement, none where one does" % w, [x["sh"] for x in t["rows"]], [x["sh"] for x in t["rows"]] == [None, None, ONE, ONE])
  await shot("Unidentified Operators under two agreements")
  await pg.locator("#view .prcard .prrow").nth(2).locator(".seg button", has_text="yes").click(); await wait(300); t = await E(SEEN); chk("%d answered: Counts for every Operator, and no link to answer alone" % w, t["rows"][2], t["rows"][2]["sh"] == CNT and t["rows"][2]["ans"] == "yes" and not any(x["lk"] for x in t["rows"]))
  for k in range(4):
    await E("document.activeElement.blur(); prTermFold()"); await pg.mouse.move(3, 3); b = NO.nth(k); await b.evaluate("e => e.scrollIntoView({block: 'center'})"); await wait(150); await b.hover(); await wait(300); t = await E(r517.ST); chk("%d the no of line %d points to the one term" % (w, k + 1), [t["open"], t["pts"]], r517.good(t, 0))
    if k == 0: await shot("no hovered, the first of two agreements")
  await pg.mouse.move(3, 3); await E("prTermFold()"); await NO.nth(0).click(); await wait(300); t = await E(SEEN); chk("%d a click on no stores it for its own agreement only, the term open" % w, [x["ans"] for x in t["rows"]], [x["ans"] for x in t["rows"]] == ["no", None, "yes", None] and t["terms"][0][3]); await E("prTermFold()")
  # an answer once stored alone for them stays stored, is not shown and does not count
  await E("(() => { const P = prParties().find(P => P.un), g = agId(cdAgs()[0]); S.deployment.propagation[P.key] = {['O:down@' + g + '!']: true, ['O:down@' + g]: false}; remember(); draw(); })()"); await wait(300); t = await E(SEEN); s = await E("(() => { const P = prParties().find(P => P.un); return [Object.values(S.deployment.propagation[P.key]), prAns(P, prReqs(P).find(r => r.l === 'O' && r.ag === agId(cdAgs()[0])))]; })()")
  chk("%d stored alone before: kept, not shown, not counted" % w, [t["rows"][2], s], t["rows"][2]["ans"] == "yes" and t["rows"][2]["sh"] == CNT and not t["rows"][2]["lk"] and s == [[True, False], True])
  await E("delete S.deployment.propagation; dnList().find(o => dnIdent(o) === 'u').deals.push({agreement: agId(cdAgs()[1])}); remember()"); await pick(UN); await wait(500); t = await card("Unidentified Operators, three agreements", [ag[2], ag[0], ag[1]], [YR, INTO], False)
  b = NO.nth(4); await b.evaluate("e => e.scrollIntoView({block: 'center'})"); await b.hover(); await wait(300); t = await E(r517.ST); chk("%d three agreements: the no of the last block points to the one term" % w, t["open"], r517.good(t, 0)); await shot("Unidentified Operators under three agreements")
  # an identified Operator under two keeps its link, in the block of its agreement
  await pick(LU); await wait(500); await card("an Operator, two agreements", [ag[1], ag[0]], [YR, "Lunar Logistics's Commitment", INTO], True)
  await pg.locator("#view .prcard .prrow").nth(0).locator(".seg button", has_text="yes").click(); await wait(300); t = await E(SEEN); chk("%d an Operator: its link stands in the block of its agreement" % w, t["rows"], t["rows"][0]["sh"] == CNT and t["rows"][0]["lk"] == ["Answer for Lunar Logistics alone"] and not any(x["lk"] for x in t["rows"][1:])); await shot("an Operator under two agreements")
  await pg.locator("#view .prcard .prshl").first.click(); await wait(300); t = await E(SEEN); chk("%d answered alone there: the line and the way back; the term names the contract too (526)" % w, t["rows"][0], t["rows"][0]["sh"] == "For Lunar Logistics alone." and t["rows"][0]["lk"] == ["Use the answer for " + ag[1]] and t["names"] == [ag[1], ag[0]] and len(t["terms"]) == 1 and t["terms"][0][0] == "Suggested term for " + ag[1] + ", " + ag[0] + ", and the contract with Lunar Logistics"); await pg.locator("#view .prcard .prshl").first.click(); await wait(300)
  # one agreement: as it was
  await pick(OA); await wait(500); t = await E(SEEN); chk("%d one agreement: its name in the head, no name row, its own term" % w, t, t["order"] == "head row row term" and t["heads"] == [[YR, "Orbit A's Commitment", "Written into " + ag[1]]] and t["terms"][0][0] == "Suggested term for " + ag[1] and t["terms"][0][1] == "Write your licence's Requirements into " + ag[1] + ", the agreement that governs the supply of Moon Box to the Downstream Operators." and t["rows"][1]["sh"] == ONE)
  await shot("an Operator under one agreement")
if __name__ == "__main__": _prwalk.run("r521", body, (1440, 420))
