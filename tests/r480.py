# Propagation's marks are pills: Match, Mismatch, To do, ?; Mismatch wins over To do; never "open" or "fits"
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
PILL = """(() => [...document.querySelectorAll('#view .prmarks>.prmk, #view .prwin .prmk')].map(m => { const s = getComputedStyle(m), b = getComputedStyle(m, '::before'); return [m.textContent, s.backgroundColor, s.borderRadius, b.content, m.title]; }))()"""
async def body(pg, E, chk, w):
  L = await r479.lanes(E)
  chk("each lane's mark one of Match, Mismatch, To do, ?", L, L and all(v[0] in ("Match", "Mismatch", "To do", "?") for v in L.values()))
  P = await E(PILL); kinds = {p[0]: p for p in P}
  chk("pills: rounded, Match green with a tick, To do amber with a dot, ? grey titled Matrix not known", kinds,
      all(float(p[2].split("px")[0]) >= 8 for p in P) and ("?" not in kinds or kinds["?"][4] == "Matrix not known") and ("Match" not in kinds or "✓" in kinds["Match"][3]) and ("To do" not in kinds or "●" in kinds["To do"][3]))
  t = await E("""(() => { const P = prParties().map(p => [p.who, prReqs(p).map(r => prRowSt(p, r)), prSt(p)]); return P.filter(x => x[1].includes('mis') && x[1].includes('todo')); })()""")
  chk("a party with both a Mismatch and a To do reads Mismatch", t, t and all(x[2] == "mis" for x in t))
  for nm in ("Tęczowe Krasnale", "Control Plane"):
    await r479.opn(pg, E, nm)
    t = await E("([...document.querySelectorAll('#view .prd, #view .prwin')].map(e => e.innerText).join(' ').match(/\\b(open|fits?)\\b/gi) || [])")
    chk(nm + "'s window open: the words open and fits nowhere", t, not t)
    await E("prClose()"); await pg.wait_for_timeout(300)
  t = await E("([...document.querySelectorAll('#view .prd, #view .prwin')].map(e => e.innerText).join(' ').match(/\\b(open|fits?)\\b/gi) || [])"); chk("the board: no open, no fits", t, not t)
_prwalk.run("r480", body, (1440, 420))
