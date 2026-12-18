# Propagation's card: by who requires, in two parts, and on every line both answers: the Commitment, and the agreement
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT513")

# Advisio's Control Plane: required of it S, O, G and A, G not held; it requires A and V of this Deployment, V not held here
SETUP = """(() => { LETTERS.forEach(l => { const p = ensureP(l); p.upstream = ['S', 'O', 'G', 'A'].includes(l); p.core = l !== 'V'; });
  const s = capsOf().find(c => c.name === 'Control Plane').supplier; s.hand_matrix = mxNorm(LETTERS.map(l => ({profile: l, upstream: false, core: ['S', 'O', 'A'].includes(l), downstream: ['A', 'V'].includes(l)})));
  delete S.deployment.propagation; remember(); goId('prop'); })()"""
PICK = "(nm => { prClose(); prPick(prParties().find(P => P.nm === nm || P.who === nm).id); })"
ST = "(nm => prSt(prParties().find(P => P.nm === nm || P.who === nm)))"
CARD = """(() => { const c = document.querySelector('#view .prdock .prcard'); if (!c) return null;
  return [...c.querySelectorAll(':scope>.prpart')].map(p => ({cls: p.classList.contains('theirs') ? 'theirs' : 'mine',
    heads: [...p.querySelectorAll('.prhead')].map(hd => [...hd.children].map(x => x.textContent)),
    rows: [...p.querySelectorAll('.prrow')].map(r => ({l: r.dataset.l, nm: r.querySelector('.prw').firstChild.textContent, mark: (r.querySelector('.prrm .prmk') || {}).textContent || null,
      seg: !!r.querySelector('.seg'), ans: (r.querySelector('.seg button[aria-pressed=true]') || {}).textContent || null, dot: !!r.querySelector('.prdot'), say: (r.querySelector('.seg') || {}).ariaLabel || null,
      cols: getComputedStyle(r).gridTemplateColumns}))})); })()"""
async def ans(pg, nth, v, part="mine"):
  await pg.locator("#view .prdock .prcard>.prpart.%s .prrow" % part).nth(nth).locator(".seg button", has_text=v).click(); await pg.wait_for_timeout(300)

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg, E, er = await r479.page(b, w); await pg.emulate_media(reduced_motion="reduce"); await E(SETUP); await pg.wait_for_timeout(500)
      await E(PICK + "('Control Plane')"); await pg.wait_for_timeout(600)
      t = await E(CARD)
      chk("%d a Supplier: two parts, the licence's Requirement first, the party's second (518)" % w, [x["cls"] for x in t] if t else t, t and [x["cls"] for x in t] == ["mine", "theirs"] and t[0]["heads"][0][0] == "Your licence's Requirement" and t[1]["heads"][0][0] == "Advisio's Requirement")
      chk("%d the heads: the party's Commitment and the agreement with it; Your Commitment and nothing (518)" % w, [x["heads"] for x in t], t[0]["heads"] == [["Your licence's Requirement", "Advisio's Commitment", "Written into your agreement with Advisio"]] and t[1]["heads"] == [["Advisio's Requirement", "Your Commitment"]])
      chk("%d the lines in the Matrix's order, by name" % w, [[r["nm"] for r in x["rows"]] for x in t], [r["l"] for r in t[0]["rows"]] == ["S", "O", "G", "A"] and [r["l"] for r in t[1]["rows"]] == ["A", "V"] and t[0]["rows"][0]["nm"] == "Sustainability")
      chk("%d a mark on every line: Match, or Mismatch where it is not held" % w, [[r["mark"] for r in x["rows"]] for x in t], [r["mark"] for r in t[0]["rows"]] == ["Match", "Match", "Mismatch", "Match"] and [r["mark"] for r in t[1]["rows"]] == ["Match", "Mismatch"])
      chk("%d a yes/no on every line of the first part, also at the Mismatch; none in the second" % w, [[r["seg"] for r in x["rows"]] for x in t], all(r["seg"] for r in t[0]["rows"]) and not any(r["seg"] for r in t[1]["rows"]))
      chk("%d the old sentence stays only as the yes/no's name" % w, t[0]["rows"][0]["say"], t[0]["rows"][0]["say"] == "Sustainability, required of Advisio: in your agreement with Advisio" and not await E("document.querySelector('#view .prdock .prcard').innerText.includes('required of')"))
      chk("%d not answered: the amber dot on every line of the first part, none in the second" % w, [[r["dot"] for r in x["rows"]] for x in t], all(r["dot"] for r in t[0]["rows"]) and not any(r["dot"] for r in t[1]["rows"]))
      if w == 1440: chk("%d three columns: the name, 118px, 180px" % w, t[0]["rows"][0]["cols"], t[0]["rows"][0]["cols"].split()[1:] == ["118px", "180px"])
      else:
        g = await E("(() => { const r = document.querySelector('#view .prdock .prcard .prpart.mine .prrow'), n = r.querySelector('.prw').getBoundingClientRect(), m = r.querySelector('.prrm').getBoundingClientRect(), s = r.querySelector('.seg').getBoundingClientRect(), R = r.getBoundingClientRect(); return [Math.abs(m.top - n.top) < 12 && m.left > n.left, s.top >= n.bottom, Math.round(s.width) === Math.round(R.width), [...r.querySelectorAll('.prhw')].map(x => getComputedStyle(x).display !== 'none' ? x.textContent : '')]; })()")
        chk("%d narrow: the mark at the right of the name, the yes/no under them at the full width, the heads' words before each" % w, g, g[0] and g[1] and g[2] and g[3] == ["Advisio's Commitment", "Written into your agreement with Advisio"])
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/513 - built, a Supplier in two parts, %d.png" % w, full_page=False)
      for n in (0, 1, 3): await ans(pg, n, "yes")
      await ans(pg, 2, "no"); t = await E(CARD)
      chk("%d a no: the amber dot stays on that line" % w, [r["dot"] for r in t[0]["rows"]], [r["dot"] for r in t[0]["rows"]] == [False, False, True, False])
      await ans(pg, 2, "yes"); t = [await E(ST + "('Control Plane')"), await E(CARD)]
      chk("%d the Mismatch line answered yes: the pair stays a Mismatch" % w, t[0], t[0] == "mis" and t[1][0]["rows"][2]["ans"] == "yes" and t[1][0]["rows"][2]["mark"] == "Mismatch")
      await E("(() => { capsOf().find(c => c.name === 'Control Plane').supplier.hand_matrix.G.core = true; ensureP('V').core = true; remember(); draw(); })()"); await pg.wait_for_timeout(500)
      t = [await E(ST + "('Control Plane')"), await E(CARD)]
      chk("%d the Profiles held: a Match, with no new answer" % w, [t[0], t[1] and [r["mark"] for x in t[1] for r in x["rows"]]], t[0] == "ok" and all(r["mark"] == "Match" for x in t[1] for r in x["rows"]) and t[1][0]["rows"][2]["ans"] == "yes")
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/513 - built, a Supplier answered, %d.png" % w)
      # a Matrix not known
      await E("(() => { delete capsOf().find(c => c.name === 'Control Plane').supplier.hand_matrix; remember(); })()"); await E(PICK + "('Control Plane')"); await pg.wait_for_timeout(500)
      t = await E(CARD); chk("%d a Matrix not known: ? on every line, one part, the yes/no still asked" % w, t, len(t) == 1 and all(r["mark"] == "?" and r["seg"] for r in t[0]["rows"]))
      # no licence
      await E("(() => { capsOf().find(c => c.name === 'Control Plane').supplier.has_own_licence = false; remember(); })()"); await E(PICK + "('Control Plane')"); await pg.wait_for_timeout(500)
      t = await E(CARD); chk("%d no licence: Mismatch on every line, one part" % w, t, len(t) == 1 and all(r["mark"] == "Mismatch" and r["seg"] for r in t[0]["rows"]) and await E(ST + "('Control Plane')") == "mis")
      # Operators: one part where only one side requires
      await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); L.push({name: 'Orbit A', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}]}); remember(); })()")
      await E(PICK + "('Lunar Logistics')"); await pg.wait_for_timeout(500); t = await E(CARD)
      chk("%d an Operator under a shared agreement: one part, Written into API terms" % w, t, len(t) == 1 and t[0]["heads"] == [["Your licence's Requirement", "Lunar Logistics's Commitment", "Written into API terms"]])
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/513 - built, an Operator, %d.png" % w)
      await ans(pg, 0, "yes")
      await pg.locator("#view .prdock .prshl", has_text="alone").first.click(); await pg.wait_for_timeout(500); t = await E(CARD)
      chk("%d answered alone: Written into its own contract" % w, t and t[0]["heads"], t and t[0]["heads"][0][2] == "Written into its own contract")
      await pg.locator("#view .prdock .prshl", has_text="Use the answer").first.click(); await pg.wait_for_timeout(400)
      await E("(() => { const o = dnList().find(o => o && o.name === 'Lunar Logistics'); o.deals.push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-02'}); remember(); })()"); await E(PICK + "('Lunar Logistics')"); await pg.wait_for_timeout(500); t = await E(CARD)
      chk("%d under two agreements: one head, a block for each (521)" % w, t and t[0]["heads"], t and len(t) == 1 and [x[2] for x in t[0]["heads"]] == ["Written into the agreement"] and await E("[...document.querySelectorAll('#view .prcard .prbk')].map(e => e.textContent)") == ["API terms", "Licence agreement"] and len(t[0]["rows"]) == 2)
      await E(PICK + "('General terms of sale')"); await pg.wait_for_timeout(500); t = await E(CARD)
      chk("%d Unidentified Operators: Written into these general terms, no Commitment column" % w, t, t and len(t) == 1 and t[0]["heads"] == [["Your licence's Requirement", "Written into these general terms"]] and all(r["mark"] is None and r["seg"] for r in t[0]["rows"]))
      if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/513 - built, Unidentified Operators, %d.png" % w)
      errs += er; await pg.close()
    chk("no errors", errs, not errs)
    await b.close(); print("r513", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
