# the agreements that set the Access terms stand in a row of their own, one Access pill a row; the three statuses take the shape of Done
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT511")
SET = """(n => { const g = cdAgs(); while (g.length < 5) g.push({form: ['Partner terms', 'Reseller terms'][g.length - 3], kind: 'Licence agreement', dealing: 'Moon Box to partners', carriage: g.length === 3 ? 'referenced' : 'to_notify'});
  g[1].carriage = 'to_notify'; g[2].carriage = 'notified'; g[2].notified_on = '2026-12-01'; const order = [0, 2, 3, 4, 1]; g.forEach(a => { delete a._access; }); order.slice(0, n).forEach(i => { g[i]._access = {free: true}; }); cdSel = null; remember(); goId('agree'); })"""
GEO = """(() => { const d = document.querySelector('#view .cdd.cdag'), D = d.getBoundingClientRect(), svg = d.querySelector(':scope>svg.cdlinks'), R = e => { const r = e.getBoundingClientRect(); return [r.left - D.left, r.top - D.top, r.right - D.left, r.bottom - D.top]; };
  const pages = [...d.querySelectorAll('.cdcol>.cdbox:not(.cdopen)')].map(b => ({acc: b.matches('[data-acc]') || accMarked(cdAgs()[+b.dataset.i] || {}), none: b.matches('[data-acc]'), r: R(b)}));
  const pills = [...svg.querySelectorAll('g.atile rect')].map(r => { const x = +r.getAttribute('x'), y = +r.getAttribute('y'), w = +r.getAttribute('width'), h = +r.getAttribute('height'); return [x, y, x + w, y + h]; });
  const heads = [...svg.querySelectorAll('path.hd')].map(p => { const n = p.getAttribute('d').match(/-?[\\d.]+/g).map(Number), xs = n.filter((v, i) => i % 2 === 0), ys = n.filter((v, i) => i % 2 === 1); return [Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys)]; });
  const branches = [...svg.querySelectorAll('path.ln')].map(p => p.getAttribute('d')).filter(s => /^M[\\d.-]+ [\\d.-]+ H[\\d.-]+ V[\\d.-]+$/.test(s)).map(s => s.match(/-?[\\d.]+/g).map(Number));
  return {pages, pills, heads, branches}; })()"""
CHIPS = """(() => [...document.querySelectorAll('#view .cdd.cdag .cdcol>.cdbox:not(.cdopen) .cdpfoot')].map(f => { const c = f.querySelector('.cdchip'), s = f.querySelector('.cdst'); if (!c || !s) return null; const C = getComputedStyle(c), T = getComputedStyle(s), a = c.getBoundingClientRect(), b = s.getBoundingClientRect();
  return {t: c.textContent, ic: !!c.querySelector('.ic'), h: [Math.round(a.height * 2) / 2, Math.round(b.height * 2) / 2], rad: [C.borderTopLeftRadius, T.borderTopLeftRadius], fs: [C.fontSize, T.fontSize], mid: Math.abs((a.top + a.bottom) / 2 - (b.top + b.bottom) / 2), lines: Math.round(a.height / parseFloat(C.lineHeight)), bg: C.backgroundColor, left: a.left < b.left}; }).filter(Boolean))()"""
hit = lambda a, b: a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]
async def body(pg, E, chk, w):
  await pg.emulate_media(reduced_motion="reduce")
  for n, say in ((1, "one marked"), (2, "two marked"), (4, "four marked"), (0, "none marked")):
    await E(SET, n); await pg.wait_for_timeout(500); g = await E(GEO); P = g["pages"]
    acc = [p for p in P if p["acc"]]; oth = [p for p in P if not p["acc"]]
    chk("%d %s: the marked stand above all others, no other in their row" % (w, say), [len(acc), len(oth)], len(acc) == max(n, 1 if n == 0 else 0) and (not oth or max(p["r"][3] for p in acc) < min(p["r"][1] for p in oth)))
    rows = sorted(set(round(p["r"][1]) for p in acc))
    chk("%d %s: one Access pill a row" % (w, say), [len(g["pills"]), rows], len(g["pills"]) == len(rows))
    ok = []
    for pl in g["pills"]:
      cx, cy = (pl[0] + pl[2]) / 2, (pl[1] + pl[3]) / 2; br = [b for b in g["branches"] if abs(b[1] - cy) <= .6]; first = min(br, key=lambda b: b[2]) if br else None
      ok.append(bool(first) and abs(cx - (first[0] + first[2]) / 2) <= 1 and not any(hit(pl, p["r"]) for p in P) and not any(hit(pl, hd) for hd in g["heads"]))
    chk("%d %s: each pill in the middle between the upright line and the first arrow, touching no page and no arrowhead" % (w, say), ok, ok and all(ok))
    heads = [any(abs((hd[0] + hd[2]) / 2 - (p["r"][0] + p["r"][2]) / 2) <= 1 and hd[3] <= p["r"][1] + .5 and hd[3] >= p["r"][1] - 3 for hd in g["heads"]) for p in P]
    chk("%d %s: every closed page has its arrowhead" % (w, say), heads, all(heads))
    if SHOT and n in (1, 4) and w != 1100:
      await E("document.querySelector('#view .cdd').scrollIntoView({block: 'start'}); window.scrollBy(0, -30)"); await pg.wait_for_timeout(250)
      await pg.screenshot(path=os.path.join(SHOT, "511 - built, %s, %d.png" % (say, w)))
  # Access not held: the pages run on as now
  await E(SET, 2); await E("(() => { window.__sup = S.supplied; S.supplied = false; draw(); return accessOn(); })()"); await pg.wait_for_timeout(400); g = await E(GEO)
  brk = await E("!!document.querySelector('#view .cdcol>.cdbrk')"); tops = sorted(round(p["r"][1]) for p in g["pages"]); full = sum(1 for t in tops if t == tops[0])
  chk("%d Access not held: no pill, no row of its own; the pages run on" % w, [len(g["pills"]), brk, full], len(g["pills"]) == 0 and not brk and full == min(len(tops), 3 if w == 1440 else 2 if w == 1100 else 1))
  await E("S.supplied = window.__sup; draw()"); await pg.wait_for_timeout(300)
  # one shape for the statuses
  await E(SET, 1); await pg.wait_for_timeout(400); c = await E(CHIPS)
  chk("%d the statuses read Referenced, To be notified, Notified, with no icon" % w, sorted(set(x["t"] for x in c)), sorted(set(x["t"] for x in c)) == ["Notified", "Referenced", "To be notified"] and not any(x["ic"] for x in c))
  chk("%d each has the height, radius and type size of Done, on its line, at the left, on one line" % w, c, all(x["h"][0] == x["h"][1] and x["rad"][0] == x["rad"][1] and x["fs"][0] == x["fs"][1] and x["mid"] <= 1 and x["left"] and x["lines"] == 1 for x in c))
  cols = {x["t"]: x["bg"] for x in c}
  chk("%d Referenced and Notified in the settled grey, To be notified in amber" % w, cols, cols.get("Referenced") == cols.get("Notified") and cols.get("To be notified") == "rgb(251, 240, 222)" and cols.get("Referenced") != cols.get("To be notified"))
  # marking moves the page to its row, with the pages' motion; none under reduced motion
  for red in (False, True):
    await pg.emulate_media(reduced_motion="reduce" if red else "no-preference"); await E(SET, 1); await pg.wait_for_timeout(300); await E("cdPick(1)"); await pg.wait_for_timeout(500)
    await pg.locator("#view .cdopen .accq .seg button", has_text="yes").click(); await pg.wait_for_timeout(40)
    t = await E("[document.querySelector('#view .cdcol').getAnimations({subtree: true}).length, (() => { const o = document.querySelector('#view .cdcol>.cdopen').getBoundingClientRect(), u = [...document.querySelectorAll('#view .cdcol>.cdbox:not(.cdopen)')].filter(b => !accMarked(cdAgs()[+b.dataset.i] || {})); return u.every(b => b.getBoundingClientRect().top > o.bottom); })()]")
    await pg.wait_for_timeout(500); t2 = await E("document.querySelector('#view .cdcol>.cdopen').getBoundingClientRect().top < Math.min(...[...document.querySelectorAll('#view .cdcol>.cdbox:not(.cdopen)')].filter(b => !accMarked(cdAgs()[+b.dataset.i] || {})).map(b => b.getBoundingClientRect().top))")
    chk("%d marked while open, %s: the open agreement goes to the Access row%s" % (w, "reduced motion" if red else "with motion", ", at once" if red else ", gliding"), [t, t2], t2 and ((t[0] == 0) if red else (t[0] > 0)))
    await E("cdClose()"); await pg.wait_for_timeout(300)
_prwalk.run("r511", body, (1440, 1100, 420))
