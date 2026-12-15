# every Matrix is mxStd() scaled uniformly: its ratio mxNat()'s within 0.5%, nothing in it mxStd() does not make
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479, _mxprobe
async def body(pg, E, chk, w):
  seen = 0
  for st, op in (("map", None), ("map", "capPick(1)"), ("map", "capPick(4)"), ("agree", None), ("dnop", None), ("dnop", "dnPick(0)"), ("prop", None), ("prop", "Control Plane"), ("prop", "Tęczowe Krasnale")):
    await E("goId('%s')" % st); await pg.wait_for_timeout(700)
    if op and op.endswith(")"): await E(op); await pg.wait_for_timeout(700)
    elif op: await r479.opn(pg, E, op)
    ms = await E(_mxprobe.MATRICES); seen += len(ms); bad = _mxprobe.mx_bad(ms)
    chk("%d %s%s: %d Matrices, each mxStd() scaled" % (w, st, " + " + op if op else "", len(ms)), bad, not bad)
  chk("%d Matrices seen in all" % w, seen, seen >= 20)
_prwalk.run("r487", body, (1440, 420))
