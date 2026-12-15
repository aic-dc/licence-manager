# in Downstream Operators an Operator's Matrix spine is on the left, its divider on its right; Suppliers keep theirs on the right
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
SHOT = os.environ.get("SHOT478")
SP = """(sel => [...document.querySelectorAll(sel)].filter(b => b.querySelector('.cmspine .nmx, .cmspine')).map(b => { const sp = b.querySelector('.cmspine'), m = b.querySelector('.dnmain, .cmmain, .cmcapt, .nm'), S = sp.getBoundingClientRect(), M = m.getBoundingClientRect(), cs = getComputedStyle(sp);
  return {nm: (b.querySelector('.nm') || {}).textContent, left: S.right <= M.left + 1, right: S.left >= M.right - 1, divR: parseFloat(cs.borderRightWidth), divL: parseFloat(cs.borderLeftWidth)}; }))"""
async def body(pg, E, chk, w):
  await E("goId('dnop')"); await pg.wait_for_timeout(800)
  t = await E(SP, "#view .cdd .dncol>.dnbox")
  chk("%d Operators: the Matrix spine left of the name, the divider on its right" % w, t, t and all(x["left"] and x["divR"] >= 1 for x in t))
  t = await E("(b => b ? !!b.querySelector('.cmspine .nmx .matrix') : null)(SYNC_AT.dnop.el('0'))"); chk("%d the comet's frame closes round the Matrix on the spine" % w, t, t)
  if SHOT: await pg.screenshot(path=SHOT + "/478 - built, %d.png" % w, full_page=True)
  await E("goId('map')"); await pg.wait_for_timeout(800)
  t = await E(SP, "#view .cmd .cmcap.hasmx:not(.dyel)")
  chk("%d Suppliers' AI Capabilities keep the Matrix on the right" % w, t, t and all(x["right"] for x in t))
_prwalk.run("r478", body, (1440, 420))
