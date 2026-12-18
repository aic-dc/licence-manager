# agreements look like pages: folded corner, no side edge, in rows, branches to their top
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
SHOT = os.environ.get("SHOT491")
PG = """(() => [...document.querySelectorAll('#view .cdd.cdag .cdcol>.cdbox:not(.cdopen):not([data-acc])')].map(b => { const r = b.getBoundingClientRect(), a = getComputedStyle(b, '::after'), fat = [b, ...b.querySelectorAll('*')].some(e => { const s = getComputedStyle(e); return parseFloat(s.borderLeftWidth) >= 4 || parseFloat(s.borderRightWidth) >= 4; });
  return {w: Math.round(r.width), h: Math.round(r.height), top: Math.round(r.top), left: Math.round(r.left), fold: a.content !== 'none' && a.width === '20px', fat, mark: (b.querySelector('.cdst') || {}).textContent}; }))()"""
HEADS = """(() => { const d = document.querySelector('#view .cdd.cdag'), D = d.getBoundingClientRect(); const hs = [...d.querySelectorAll('svg.cdlinks path.hd')].map(p => { const b = p.getBBox(); return [b.x + b.width / 2 + D.left, b.y + b.height + D.top]; });
  return [...d.querySelectorAll('.cdcol>.cdbox:not(.cdopen):not([data-acc])')].map(b => { const r = b.getBoundingClientRect(); return hs.some(([x, y]) => Math.abs(x - (r.left + r.width / 2)) <= 2 && Math.abs(y - r.top) <= 2); }); })()"""
async def body(pg, E, chk, w):
  await E("goId('agree')"); await pg.wait_for_timeout(900)
  t = await E(PG)
  chk("%d three pages, folded, no 4px side border, ratio 0.8-0.95, a mark" % w, t, len(t) == 3 and all(p["fold"] and not p["fat"] and .8 <= p["w"] / p["h"] <= .95 and p["mark"] in ("To do", "Done") for p in t))
  rows = len(set(p["top"] for p in t))
  chk("%d rows: %s" % (w, "one row of three" if w == 1440 else "one page per row"), rows, rows == (1 if w == 1440 else 3))
  t = await E(HEADS); chk("%d each page's branch ends at its top edge's middle" % w, t, t and all(t))
  t = await E("(() => { const a = document.querySelector('#view .stladdrow'), d = document.querySelector('#view .cdd.cdag'); const p = [...d.querySelectorAll('.cdcol>.cdbox')].pop(); return [!!document.querySelector('#view .cdd.cdag .cdcol>.cdaddrow'), !!a && a.getBoundingClientRect().top >= p.getBoundingClientRect().top - 1]; })()")
  chk("%d the add box ends the last row (516)" % w, t, t == [True, True])
  if SHOT: await pg.screenshot(path=SHOT + "/491 - built, agree, %d.png" % w, full_page=True)
  await E("cdPick(0)"); await pg.wait_for_timeout(700)
  t = await E("(b => b && [getComputedStyle(b, '::after').width, getComputedStyle(b).borderRightWidth, b.classList.contains('obox')])(document.querySelector('#view .cdd.cdag .cdcol>.cdbox.cdopen'))")
  chk("%d an open agreement: the standard open box, the fold kept, no edge" % w, t, t and t[0] == "20px" and t[1] == "1px" and t[2])
  if SHOT: await pg.screenshot(path=SHOT + "/491 - built, agree open, %d.png" % w, full_page=True)
_prwalk.run("r491", body, (1440, 420))
