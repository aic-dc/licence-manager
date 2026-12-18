# a Mismatch counts once for each missing Commitment: who should hold it, and which Profile
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479, r523
M = r523.M
FOOT = "(() => ({t: document.querySelector('#view .nav.dock .dst').textContent.trim(), lines: prParties().filter(P => prSt(P) !== 'unk').reduce((a, P) => a + prReqs(P).filter(r => r.fit === false).length, 0), go: stepOK('declare'), next: !!document.querySelector('#view .nav .dk.n')}))()"
TWO = "(() => { const o = dnList().find(o => o.name === 'Lunar Logistics'), g = cdAgs(); o.deals = [1, 0].map(i => ({agreement: agId(g[i]), signed_on: '2026-12-01'})); o.hand_matrix.O.core = false; remember(); draw(); })()"
CAP = "(() => { capsOf().filter(c => c.supplier && c.supplier.name === 'Advisio').forEach(c => { c.supplier.hand_matrix.G.core = false; }); remember(); draw(); })()"
US = "(() => { dnList().filter(o => o && dnIdent(o) !== 'u').slice(0, 2).forEach(o => { o.hand_matrix.V.upstream = true; }); capsOf().forEach(c => { if (c.supplier && c.supplier.hand_matrix) c.supplier.hand_matrix.V.downstream = false; }); ensureP('V').core = false; remember(); draw(); })()"
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout
  async def foot(say, n, lines):
    await wait(250); t = await E(FOOT); chk("%d %s: counts %d" % (w, say, n), t, t["t"] == (M(n) if n else r523.OK) and t["lines"] == lines and t["go"] == (n == 0) and (n == 0 or not t["next"]))
  async def fresh(): await E(r479.FILL); await wait(200); await E(r523.FULL); await wait(200)
  await fresh(); await foot("nothing missing", 0, 0)
  await E(TWO); await foot("an Operator lacking Openness under two agreements, on two lines", 1, 2); k = await E("(() => { const P = prParties().find(P => P.who === 'Lunar Logistics'); prPick(P.id); return [...document.querySelectorAll('#view .prcard .prrow[data-l=O] .prmk')].map(e => e.textContent); })()"); chk("%d ... each line still shows its Mismatch" % w, k, k == ["Mismatch", "Mismatch"]); await E("prClose()")
  await fresh(); n = await E("capsOf().filter(c => c.supplier && c.supplier.name === 'Advisio').length"); chk("%d Advisio supplies two Capabilities" % w, n, n == 2); await E(CAP); await foot("a Supplier of two Capabilities lacking Governance", 1, 2)
  await fresh(); await E(US); await foot("this Deployment lacking Value, required by two Operators", 1, 2)
  await fresh(); await E(TWO); await E(CAP); await E(US); await foot("the three together", 3, 6)
  await fresh(); await E("(() => { const o = dnList().find(o => o.name === 'Lunar Logistics'); ['O', 'S'].forEach(l => { o.hand_matrix[l].core = false; }); ensureP('S').downstream = true; capsOf()[1].supplier.hand_matrix.S.core = false; remember(); draw(); })()"); t = await E("[...new Set(prParties().filter(P => prSt(P) !== 'unk').flatMap(P => prReqs(P).filter(r => r.fit === false).map(r => P.who + r.l)))].length"); await wait(200); f = await E(FOOT); chk("%d one party lacking two Profiles, and two parties lacking the same one, are each counted" % w, [f, t], t >= 3 and f["t"] == M(t))
_prwalk.run("r527", body, (1440, 420))
