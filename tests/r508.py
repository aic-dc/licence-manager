import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT508")

# Lunar Logistics, Orbit A, Orbit B and Unidentified Operators, all under API terms; Orbit A and B hold what Lunar holds.
SETUP = """(() => { const g = cdAgs(), L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'), api = agId(g[1]);
  ['Orbit A', 'Orbit B'].forEach(n => L.push({name: n, has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: api, signed_on: '2026-12-01'}]}));
  L.find(o => !o.name).deals = [{agreement: api}]; delete S.deployment.propagation; remember(); goId('prop'); })()"""
ST = "Object.fromEntries(prParties().filter(P => P.side === 'down').map(P => [P.who, prSt(P)]))"
ROW = """(() => { const r = document.querySelector('#view .prwin .prrow.ask'); if (!r) return null; const y = r.querySelector('.seg button[aria-pressed=true]');
  return {q: r.querySelector('.seg').getAttribute('aria-label'), sub: (r.querySelector('.prsh') || {}).textContent || '', ans: y ? y.textContent : null, mark: document.querySelector('#view .prdock .prseam .st').textContent}; })()"""
PICK = "(who => prPick(prParties().find(P => P.who === who).id))"

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in ((1440, 420) if SHOT else (1440,)):
      pg, E, er = await r479.page(b, w); await E(SETUP); await pg.wait_for_timeout(500)
      U = "Operators under API terms"
      t = await E(ST); chk("%d - three Operators and Unidentified Operators under API terms, none answered: To do" % w, t, all(t[x] == "todo" for x in ("Lunar Logistics", "Orbit A", "Orbit B", U)))
      await E(PICK + "('Lunar Logistics')"); await pg.wait_for_timeout(500)
      t = await E(ROW); chk("%d - 1. asked once: the agreement's name, One answer for every Operator" % w, t, t["q"] == "Openness, required of Lunar Logistics: in API terms" and t["sub"] == "One answer for every Operator under this agreement." and t["ans"] is None)
      if SHOT: await E("document.querySelector('#view .prwin').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/508 - built, asked once, %d.png" % w)
      await pg.locator("#view .prwin .prrow.ask .seg button", has_text="yes").click(); await pg.wait_for_timeout(500)
      t = await E(ST); chk("%d - yes in one window: every one under API terms that holds the Profile a Match" % w, t, all(t[x] == "ok" for x in ("Lunar Logistics", "Orbit A", "Orbit B", U)))
      t = await E(ROW); chk("%d - 2. answered for all: Counts for every Operator, and the link to answer alone" % w, t, t["sub"] == "Counts for every Operator under this agreement.Answer for Lunar Logistics alone" and t["ans"] == "yes")
      t = await E("prParties().filter(P => ['Orbit A', 'Operators under API terms'].includes(P.who)).map(P => [...document.querySelectorAll('#view [data-pr=\"' + P.id + '\"]')].map(e => (e.getAttribute('class') || '').match(/pr-(ok|todo|mis|unk)/)).filter(Boolean).map(m => m[1]))")
      chk("%d - the lanes follow at once: Orbit A's and Unidentified Operators' marked Match" % w, t, len(t) == 2 and all(x and all(y == "ok" for y in x) for x in t))
      if SHOT: await E("document.querySelector('#view .prwin').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/508 - built, answered for all, %d.png" % w)
      await pg.locator("#view .prwin .prshl", has_text="Answer for Lunar Logistics alone").click(); await pg.wait_for_timeout(500)
      t = [await E(ROW), await E(ST)]
      chk("%d - 3. answering alone: its own contract, not yet answered; only Lunar Logistics To do" % w, t, t[0]["q"] == "Openness, required of Lunar Logistics: in its own contract" and t[0]["sub"] == "For Lunar Logistics alone.Use the answer for API terms" and t[0]["ans"] is None and t[1]["Lunar Logistics"] == "todo" and all(t[1][x] == "ok" for x in ("Orbit A", "Orbit B", U)))
      if SHOT: await E("document.querySelector('#view .prwin').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/508 - built, one contract differs, %d.png" % w)
      await pg.locator("#view .prwin .prrow.ask .seg button", has_text="no").click(); await pg.wait_for_timeout(400)
      t = await E(ST); chk("%d - no alone: Lunar Logistics To do, the others still Match" % w, t, t["Lunar Logistics"] == "todo" and all(t[x] == "ok" for x in ("Orbit A", "Orbit B", U)))
      await pg.locator("#view .prwin .prshl", has_text="Use the answer for API terms").click(); await pg.wait_for_timeout(400)
      t = [await E(ST), await E(ROW)]; chk("%d - back to the shared answer: Match again" % w, t, t[0]["Lunar Logistics"] == "ok" and t[1]["ans"] == "yes")
      await pg.locator("#view .prwin .prshl", has_text="Answer for Lunar Logistics alone").click(); await pg.wait_for_timeout(400)
      t = await E(ROW); chk("%d - alone again: its own no comes back, set aside, not deleted" % w, t, t["ans"] == "no")
      await pg.locator("#view .prwin .prshl", has_text="Use the answer for API terms").click(); await pg.wait_for_timeout(300); await E("prClose()")
      # an Operator under two agreements
      await E("(() => { const o = S.deployment.downstream_operators.find(o => o.name === 'Orbit B'); o.deals.push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-02'}); remember(); draw(); })()"); await pg.wait_for_timeout(400)
      await E(PICK + "('Orbit B')"); await pg.wait_for_timeout(500)
      t = [await E("[...document.querySelectorAll('#view .prwin .prrow.ask .seg')].map(e => e.getAttribute('aria-label'))"), await E(ST)]
      chk("%d - under two agreements: a row for each, To do until both are yes" % w, t, t[0] == ["Openness, required of Orbit B: in API terms", "Openness, required of Orbit B: in Licence agreement"] and t[1]["Orbit B"] == "todo")
      await pg.locator("#view .prwin .prrow.ask").nth(1).locator(".seg button", has_text="yes").click(); await pg.wait_for_timeout(400)
      t = await E(ST); chk("%d - both yes: a Match" % w, t, t["Orbit B"] == "ok")
      await E("prClose()")
      # a new Operator under the agreement is a Match on arrival
      await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); L.push({name: 'Orbit C', has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-03'}]}); remember(); draw(); })()"); await pg.wait_for_timeout(400)
      t = await E(ST); chk("%d - a new Operator under API terms: a Match on arrival" % w, t, t.get("Orbit C") == "ok")
      t = await E("(() => { const o = S.deployment.downstream_operators.find(o => o.name === 'Orbit C'); o.deals = [{agreement: agId(cdAgs()[0]), signed_on: '2026-12-03'}]; remember(); draw(); return prSt(prParties().find(P => P.who === 'Orbit C')); })()")
      chk("%d - moved to Licence agreement: it takes that one's answer" % w, t, t == "ok")
      t = await E("(() => { cdAgs()[1].form = 'API terms 2027'; remember(); draw(); return prSt(prParties().find(P => P.who === 'Lunar Logistics')); })()")
      chk("%d - the agreement renamed keeps its answers" % w, t, t == "ok")
      errs += er; await pg.close()
    # answers stored before 508, from a saved record
    for case, old, want in (("all the same", {"o:lunar logistics": True, "o:orbit a": True, "o:orbit b": True, "u:API": True}, "shared"),
                            ("they differ", {"o:lunar logistics": True, "o:orbit a": False}, "own")):
      pg, E, er = await r479.page(b, 1440); await E(SETUP); await pg.wait_for_timeout(300)
      await E("(old => { const api = agId(cdAgs()[1]), P = {}; Object.entries(old).forEach(([k, v]) => { P[k === 'u:API' ? 'u:' + api : k] = {'O:down': v}; }); S.deployment.propagation = P; })", old)
      await E("(async () => { await saveNow(); await new Promise(r => setTimeout(r, 300)); await openLicence(S.id); goId('prop'); })()"); await pg.wait_for_timeout(900)
      t = [await E("JSON.stringify(S.deployment.propagation)"), await E(ST)]
      if want == "shared": cond = '"O:down":true' in t[0] and '"a:' in t[0] and '"o:' not in t[0] and '"u:' not in t[0] and all(t[1][x] == "ok" for x in ("Lunar Logistics", "Orbit A", "Orbit B", "Operators under API terms"))
      else: cond = '"a:' not in t[0] and '"o:lunar logistics":{"O:down@' in t[0] and t[1]["Lunar Logistics"] == "ok" and t[1]["Orbit A"] == "todo" and t[1]["Orbit B"] == "todo"
      chk("saved before, %s: %s" % (case, "the agreement's answer" if want == "shared" else "each keeps its own, nothing lost"), t, cond)
      errs += er; await pg.close()
    # 200 Operators: the answer shows everywhere in under 200 ms
    pg, E, er = await r479.page(b, 1440); await E(SETUP); await pg.wait_for_timeout(300)
    await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); for (let k = 0; k < 196; k++) L.push({name: 'Operator ' + k, has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}]}); remember(); draw(); })()"); await pg.wait_for_timeout(600)
    await E(PICK + "('Lunar Logistics')"); await pg.wait_for_timeout(600)
    t = await E("(async () => { const b = [...document.querySelectorAll('#view .prwin .prrow.ask .seg button')].find(x => x.textContent === 'yes'), t0 = performance.now(); b.click(); await new Promise(r => requestAnimationFrame(() => setTimeout(r, 0))); const ms = Math.round(performance.now() - t0), s = prParties().filter(P => P.side === 'down' && P.who !== 'Tęczowe Krasnale').map(prSt); return [ms, s.length, s.every(x => x === 'ok'), (document.querySelector('#view .lbox[data-lb=prdown] .lbtodo') || {}).textContent || '']; })()")
    chk("200 Operators: yes once, every one a Match, the list's to do down to Tęczowe Krasnale's Mismatch, in under 200 ms", t, t[0] < 200 and t[1] == 200 and t[2] and t[3] == "1 to do")
    errs += er; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r508", "PASS" if ok else "FAIL")
asyncio.run(main())
