# the spine rule: upstream boxes edged left, Matrix right; downstream edged right, Matrix left; the Deliverable a gold band on top
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479, _mxprobe
SHOT = os.environ.get("SHOT485")
async def body(pg, E, chk, w):
  for st in ("map", "agree", "dnop", "prop"):
    await E("goId('%s')" % st); await pg.wait_for_timeout(800)
    es = await E(_mxprobe.EDGES); bad = _mxprobe.edges_ok(es)
    kinds = sorted(set(e["kind"] for e in es))
    chk("%d %s: %d boxes (%s), every edge and Matrix on its side" % (w, st, len(es), ",".join(kinds)), bad, es and not bad)
    if SHOT: await pg.screenshot(path=SHOT + "/485 - built, %s, %d.png" % (st, w), full_page=True)
  await E("goId('map')"); await pg.wait_for_timeout(600); await E("capPick(1)"); await pg.wait_for_timeout(700)
  t = await E("(b => b && [getComputedStyle(b).borderLeftWidth, getComputedStyle(b).borderRightWidth])(document.querySelector('#view .cmd .cmopencard'))")
  chk("%d an open AI Capability keeps its edge on the left" % w, t, t and t[0] == "4px")
  await E("goId('prop')"); await pg.wait_for_timeout(600); await r479.opn(pg, E, "Tęczowe Krasnale")
  t = await E("(b => b && [getComputedStyle(b).borderLeftWidth, getComputedStyle(b).borderRightWidth])(document.querySelector('#view .prdock .prhalf'))")
  chk("%d an Operator's half of the domino keeps its edge on the right (509)" % w, t, t and t[1] == "4px")
_prwalk.run("r485", body, (1440, 420))
