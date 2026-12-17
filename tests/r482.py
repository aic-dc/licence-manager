# lanes coloured; in the domino (509) bands join the dots that meet, the cells untinted
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
SHOT = os.environ.get("SHOT482")
PAIR = """(() => { const k = document.querySelector('#view .prd>.prdock'); if (!k) return null; const t = [...k.querySelectorAll('.matrix td.tg, .matrix td.ta')];
  return {tints: t.length, bands: [...k.querySelectorAll('svg.prbands path.prband')].map(p => getComputedStyle(p).stroke), ms: k.querySelectorAll('.prdom .nmx').length}; })()"""
async def body(pg, E, chk, w):
  L = await r479.lanes(E)
  col = {"Match": r479.MATCH, "Mismatch": r479.AMBER, "To do": r479.AMBER, "?": r479.GREY}
  chk("%d lanes: Match green, Mismatch and To do amber, ? dashed grey" % w, L, L and all(v[1] == col[v[0]] and ((v[2] not in ("none", "")) == (v[0] == "?")) for v in L.values()))
  if SHOT: await pg.screenshot(path=SHOT + "/482 - built, board, %d.png" % w, full_page=True)
  for nm in ("Control Plane", "Tęczowe Krasnale"):
    await r479.opn(pg, E, nm); t = await E(PAIR)
    chk("%d %s: no tinted cells (509); a band per Requirement, grey where they fit, amber where not" % (w, nm), t, t and t["tints"] == 0 and t["ms"] == 2 and t["bands"] and set(t["bands"]) <= {"rgb(221, 225, 231)", "rgb(251, 227, 189)"} and "rgb(251, 227, 189)" in t["bands"])
    if SHOT: await pg.screenshot(path=SHOT + "/482 - built, %s open, %d.png" % (nm, w), full_page=True)
    await E("prClose()"); await pg.wait_for_timeout(300)
_prwalk.run("r482", body, (1440, 420))
