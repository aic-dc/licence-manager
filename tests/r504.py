# Propagation: the Deliverable a square in the middle, one shared line a side, the marks on the branches, Sync all a strip under the board
import os, sys
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk, r479
SHOT = os.environ.get("SHOT504")
STATES = [
  ("four and three", ""),
  ("one and one", "S.deployment.ai_capabilities.splice(2); S.deployment.downstream_operators.splice(1);"),
  ("five and one", "S.deployment.ai_capabilities.push(Object.assign(JSON.parse(JSON.stringify(S.deployment.ai_capabilities[1])), {name: 'Star Box'})); S.deployment.downstream_operators.splice(1);"),
  ("one side empty", "S.deployment.downstream_operators.splice(0);"),
]
GEO = r"""(() => { const d = document.querySelector('#view .cdd.prd'), D = d.getBoundingClientRect(), J = d.querySelector('.prjk').getBoundingClientRect(), svg = d.querySelector(':scope>svg.cdlinks'), V = document.querySelector('#view').getBoundingClientRect();
  const boxes = [...d.querySelectorAll('.prbox:not(.cdopen)')].map(b => [b.classList.contains('up') ? 'up' : 'down', b.getBoundingClientRect()]);
  const row = [...d.querySelectorAll(':scope>.prcol, :scope>.prmid')].map(e => e.getBoundingClientRect()), top = Math.min(...row.map(r => r.top)), bot = Math.max(...row.map(r => r.bottom));
  const segs = [...svg.querySelectorAll('path.prln')].map(p => { const m = p.getAttribute('d').match(/^M([\d.-]+) ([\d.-]+) ([HV])([\d.-]+)$/); if (!m) return null; const x0 = +m[1] + D.left, y0 = +m[2] + D.top; return m[3] === 'H' ? [x0, y0, +m[4] + D.left, y0, p.dataset.pr || '', p.classList.contains('prshared')] : [x0, y0, x0, +m[4] + D.top, p.dataset.pr || '', p.classList.contains('prshared')]; });
  const marks = [...d.querySelectorAll('.prmarks>.prmk')].map(m => [m.dataset.pr, m.getBoundingClientRect()]);
  const st = d.querySelector('.cmsyncp.prstrip'), sr = st && st.getBoundingClientRect();
  const R = r => [r.left, r.top, r.right, r.bottom];
  return {D: R(D), J: R(J), V: R(V), boxes: boxes.map(([s, r]) => [s, R(r)]), top, bot, segs, marks: marks.map(([i, r]) => [i, R(r)]), strip: sr && R(sr), wide: getComputedStyle(d).gridTemplateColumns.trim().split(/\s+/).length > 1}; })()"""
def inside(a, b, e=1.5):  # rect a strictly overlaps rect b by more than e
  return min(a[2], b[2]) - max(a[0], b[0]) > e and min(a[3], b[3]) - max(a[1], b[1]) > e
async def body(pg, E, chk, w):
  for name, js in STATES:
    await E(r479.FILL); await pg.wait_for_timeout(300); await E("(() => { " + js + " remember(); draw(); })()"); await pg.wait_for_timeout(700); await E("window.scrollTo(0, 0)"); await pg.wait_for_timeout(150)
    g = await E(GEO); J = g["J"]; tag = "%d, %s - " % (w, name)
    jw, jh = J[2] - J[0], J[3] - J[1]
    chk(tag + "the tile is square" + (", 250px" if g["wide"] else ""), [round(jw), round(jh)], abs(jw - jh) <= 1 and (not g["wide"] or abs(jw - 250) <= 1))
    if g["wide"]:
      cx, cy = (J[0] + J[2]) / 2, (J[1] + J[3]) / 2
      chk(tag + "its centre the board's", [round(cx - (g["D"][0] + g["D"][2]) / 2, 1), round(cy - (g["top"] + g["bot"]) / 2, 1)], abs(cx - (g["D"][0] + g["D"][2]) / 2) <= 1.5 and abs(cy - (g["top"] + g["bot"]) / 2) <= 1.5)
    sides = sorted(set(s for s, r in g["boxes"]))
    touch = {s: 0 for s in sides}
    for x0, y0, x1, y1, pr, sh in g["segs"]:
      for (X, Y) in ((x0, y0), (x1, y1)):
        if J[1] - 1 <= Y <= J[3] + 1 and (abs(X - J[0]) <= 2 or abs(X - J[2]) <= 2):
          s = "up" if (abs(X - J[0]) <= 2 and (g["wide"] or Y < (J[1] + J[3]) / 2)) else "down"; touch[s] = touch.get(s, 0) + 1
    chk(tag + "each side one arrow into or out of the tile", touch, all(touch.get(s) == 1 for s in sides) and set(touch) == set(sides))
    bad = []; xs = {}
    for pr, m in g["marks"]:
      br = [s for s in g["segs"] if s and s[4] == pr and s[1] == s[3]]
      if len(br) != 1: bad.append([pr, "branches", len(br)]); continue
      x0, y0, x1, y1 = br[0][:4]; mx, my = (m[0] + m[2]) / 2, (m[1] + m[3]) / 2
      if abs(my - y0) > 1 or abs(mx - (x0 + x1) / 2) > 1: bad.append([pr, round(mx), round(my), round((x0 + x1) / 2), round(y0)])
      xs.setdefault(pr[0], set()).add(round(mx))
    chk(tag + "every mark centred on its own branch, those of a side under one another", [bad, {k: sorted(v) for k, v in xs.items()}], not bad and all(len(v) == 1 for v in xs.values()) and len(g["marks"]) == len(g["boxes"]))
    over = []
    for s, b in g["boxes"]:
      for pr, m in g["marks"]:
        if inside(m, b, 0.5): over.append(["mark", pr, s])
      for x0, y0, x1, y1, pr, sh in g["segs"]:
        r = [min(x0, x1), min(y0, y1) - .75, max(x0, x1), max(y0, y1) + .75]
        if inside(r, b, 1.5): over.append(["line", pr, s])
    for pr, m in g["marks"]:
      for x0, y0, x1, y1, p2, sh in g["segs"]:
        if sh and x0 == x1 and m[0] - .5 < x0 < m[2] + .5 and min(y0, y1) < m[3] and max(y0, y1) > m[1]: over.append(["mark on the shared line", pr])
    chk(tag + "no line or mark over a box, no mark on the shared line", over, not over)
    st = g["strip"]
    chk(tag + "Sync all a strip under the board, as wide as it", st and [round(st[1] - g["bot"]), round(st[2] - st[0]), round(g["D"][2] - g["D"][0])], bool(st) and st[1] >= g["bot"] and (not g["wide"] or abs((st[2] - st[0]) - (g["D"][2] - g["D"][0])) <= 2))
    cut = [x for x in [["box", r] for s, r in g["boxes"]] + [["mark", r] for p, r in g["marks"]] + [["tile", J]] + ([["strip", st]] if st else []) if x[1][0] < g["V"][0] - .5 or x[1][2] > g["V"][2] + .5]
    chk(tag + "nothing cut at the frame", cut, not cut)
    if SHOT: el = await pg.query_selector("#view .prsec"); await el.screenshot(path=SHOT + "/504 - built, %s, %d.png" % (name, w))
  t = await E("[...document.querySelectorAll('#view .prd div.prhd')].map(e => e.textContent)")
  chk("%d - no headings over the columns" % w, t, t == [])
_prwalk.run("r504", body, (1440, 420))
