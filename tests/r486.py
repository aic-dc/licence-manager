# no column heads above any Matrix; rows R to V; the position still named; the Profiles step's three headings stay
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479, _mxprobe
SHOT = os.environ.get("SHOT486")
async def body(pg, E, chk, w):
  for st, op in (("map", "capPick(1)"), ("dnop", "dnPick(0)"), ("prop", None)):
    await E("goId('%s')" % st); await pg.wait_for_timeout(700)
    if op: await E(op); await pg.wait_for_timeout(700)
    else: await r479.opn(pg, E, "Control Plane")
    ms = await E(_mxprobe.MATRICES)
    chk("%s: %d Matrices, none with a column head, rows R to V, positions named" % (st, len(ms)), [m for m in ms if m["heads"] or m["rows"] != "RSOGAV" or not m["lab"]], ms and not [m for m in ms if m["heads"] or m["rows"] != "RSOGAV" or not m["lab"]])
    t = await E("/\\b(Upstream|Core|Downstream)\\b/.test([...document.querySelectorAll('#view .nmx')].map(x => x.innerText).join(' '))"); chk(st + ": no Upstream, Core or Downstream written over a Matrix", t, t is False)
    if SHOT: await pg.screenshot(path=SHOT + "/486 - built, %s, 1440.png" % st, full_page=True)
  await E("goId('choose')"); await pg.wait_for_timeout(700)
  t = await E("[...document.querySelectorAll('#view .mxt .mh td')].map(x => x.textContent).filter(Boolean)")
  chk("Profiles: its three headings stay", t, t == ["Require from Upstream Suppliers", "Commit this Deployment", "Require from Downstream Operators"])
_prwalk.run("r486", body)
