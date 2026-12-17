# a click outside closes the open box, everywhere outside: the grey, the gap, under the page, the white of the panel, the page beside it; controls keep their own work
import os, sys
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
STEPS = {"map": ("capPick(1)", "#view .cmopencard", "capSel"), "agree": ("cdPick(0)", "#view .cdcol>.cdopen", "cdSel"), "dnop": ("dnPick(0)", "#view .dnoprow .dnopen", "dnSel"), "prop": ("prPick(prParties().find(P => P.side === 'down').id)", "#view .prd>.prdock", "prSel")}
FIND = r"""(([sel, where]) => { const b = document.querySelector(sel).getBoundingClientRect(), pg = document.querySelector('#view .dnoprow .agpage'), P = pg && pg.getBoundingClientRect(), w = document.querySelector('#view .cmveil:not(.cmghost)').parentElement.getBoundingClientRect(), sec = document.querySelector('#view .sec.lone>.body');
  const ok = (x, y) => { if (x < 0 || y < 0 || x >= innerWidth || y >= innerHeight) return false; const e = document.elementFromPoint(x, y); return e && !e.closest('a, button, input, select, textarea, label, [role=button], .cdpt') && !e.closest(sel); };
  const scan = (x0, x1, y0, y1, veil) => { for (let y = Math.max(8, y0); y < Math.min(innerHeight - 8, y1); y += 6) for (let x = Math.max(4, x0); x < Math.min(innerWidth - 4, x1); x += 6) if (ok(x, y) && (!veil || document.elementFromPoint(x, y).matches('.cmveil'))) return [x, y]; return null; };
  if (where === 'left') return scan(w.left, b.left - 4, b.top, b.bottom, true) || scan(w.left, b.left - 4, w.top, w.bottom, true);
  if (where === 'gap') return scan(b.right + 4, b.right + 60, b.top, b.bottom, true);
  if (where === 'under page') return P ? scan(P.left + 10, P.right - 10, P.bottom + 6, w.bottom, true) : null;
  if (where === 'white above') { const s = sec.getBoundingClientRect(); return scan(s.left + 6, s.right - 6, s.top + 2, w.top - 2, false); }
  if (where === 'page beside') return scan(2, document.querySelector('#view').getBoundingClientRect().left - 6, 60, innerHeight - 60, false); })"""
async def body(pg, E, chk, w):
  for st, (opn, sel, var) in STEPS.items():
    places = ["left", "gap", "white above", "page beside"] + (["under page"] if st == "dnop" else [])
    for where in places:
      await E("capSel = null; supSel = null; cdSel = null; dnSel = null; dnAgSel = null; prSel = null; goId('%s')" % st); await pg.wait_for_timeout(500); await E(opn); await pg.wait_for_timeout(800)
      await E("(([s, top]) => { const b = top ? document.querySelector('#view .sec.lone') : document.querySelector(s); window.scrollTo(0, Math.max(0, b.getBoundingClientRect().top + scrollY - (top ? 20 : 140))); })", [sel, where in ("white above", "page beside")]); await pg.wait_for_timeout(250)
      p = await E(FIND, [sel, where])
      if p is None:
        if where == "gap" and st == "agree": continue
        chk("%d %s - a place %s to click" % (w, st, where), None, False); continue
      await pg.mouse.click(p[0], p[1]); await pg.wait_for_timeout(600)
      t = await E("[%s, !!document.querySelector('%s')]" % (var, sel))
      chk("%d %s - a click %s the open box closes it" % (w, st, where), [p, t], t == [None, False])
  # controls do their own work at the first click
  await E("goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(700)
  await pg.locator("#steps button[data-step='agree']").click(); await pg.wait_for_timeout(700)
  t = await E("S.at"); chk("%d - a step in the bar goes there at the first click" % w, t, t == "agree")
  await E("goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(700)
  await pg.locator("#view>.nav.dock").get_by_text("Propagation").click(); await pg.wait_for_timeout(700)
  t = await E("S.at"); chk("%d - a foot arrow goes there at the first click" % w, t, t == "prop")
  # selecting text from inside to outside leaves it open
  await E("goId('agree')"); await pg.wait_for_timeout(500); await E("cdPick(0)"); await pg.wait_for_timeout(800)
  a = await E("(() => { const e = document.querySelector('#view .cdcol>.cdopen .obhead .nm'); e.scrollIntoView({block: 'center'}); const r = e.getBoundingClientRect(); return [r.left + 2, r.top + r.height / 2]; })()")
  await pg.mouse.move(a[0], a[1]); await pg.mouse.down(); await pg.mouse.move(a[0] - 200, a[1] + 40, steps=8); await pg.mouse.up(); await pg.wait_for_timeout(500)
  t = await E("cdSel"); chk("%d - text selected from inside to outside leaves it open" % w, t, t == 0)
_prwalk.run("r500", body, (1440,))
