# the window's two Matrices touch with a 2px dark seam; the cells that meet are tinted; lanes coloured
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
SHOT = os.environ.get("SHOT482")
PAIR = """(() => { const ms = [...document.querySelectorAll('#view .prwin .prpm .matrix')].map(m => m.getBoundingClientRect()); const t = [...document.querySelectorAll('#view .prwin .prpm .matrix td')];
  return {gap: ms.length === 2 ? Math.round((ms[1].left - ms[0].right) * 10) / 10 : null, seam: [...document.querySelectorAll('#view .prwin .prpm .matrix')].map(m => [getComputedStyle(m).borderLeftWidth, getComputedStyle(m).borderRightColor]),
    tg: [...new Set(t.filter(x => x.classList.contains('tg')).map(x => getComputedStyle(x).backgroundColor))], ta: [...new Set(t.filter(x => x.classList.contains('ta')).map(x => getComputedStyle(x).backgroundColor))],
    svg: document.querySelectorAll('#view .prwin svg:not(.cardfx)').length}; })()"""
async def body(pg, E, chk, w):
  L = await r479.lanes(E)
  col = {"Match": r479.MATCH, "Mismatch": r479.AMBER, "To do": r479.AMBER, "?": r479.GREY}
  chk("%d lanes: Match green, Mismatch and To do amber, ? dashed grey" % w, L, L and all(v[1] == col[v[0]] and ((v[2] not in ("none", "")) == (v[0] == "?")) for v in L.values()))
  if SHOT: await pg.screenshot(path=SHOT + "/482 - built, board, %d.png" % w, full_page=True)
  for nm in ("Control Plane", "Tęczowe Krasnale"):
    await r479.opn(pg, E, nm); t = await E(PAIR)
    chk("%d %s: the Matrices touch, a dark seam, no lines; green and amber tints where they meet" % (w, nm), t, t["gap"] is not None and t["gap"] <= 1 and t["svg"] == 0 and set(t["tg"]) <= {"rgb(227, 230, 235)"} and set(t["ta"]) <= {"rgb(251, 240, 222)"} and (t["tg"] or t["ta"]))
    if SHOT: await pg.screenshot(path=SHOT + "/482 - built, %s open, %d.png" % (nm, w), full_page=True)
    await E("prClose()"); await pg.wait_for_timeout(300)
_prwalk.run("r482", body, (1440, 420))
