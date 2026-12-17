# one Deliverable on every step: Propagation's tile, with this Deployment's Matrix, from one function and one set of rules
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT512")
STEPS = (("map", "Component Map"), ("agree", "Carrying the Licence"), ("dnop", "Downstream Operators"), ("prop", "Propagation"))
LOOK = """(() => { const t = document.querySelector('#view .cddv.dvt:not(.prdvh)'); if (!t) return null; const c = getComputedStyle(t), k = getComputedStyle(t.querySelector('.k')), n = t.querySelector('.nm'), N = getComputedStyle(n), r = t.getBoundingClientRect(), m = t.querySelector('.nmx').cloneNode(true);
  m.removeAttribute('style'); m.querySelectorAll('[style]').forEach(e => e.removeAttribute('style'));
  return {size: [Math.round(r.width), Math.round(r.height)], look: [c.backgroundColor, c.borderTopWidth, c.borderTopColor, c.borderLeftWidth, c.borderLeftColor, c.borderRadius, k.fontSize, k.letterSpacing, k.textTransform, N.fontSize, N.fontWeight],
    mx: m.outerHTML, mxStd: t.querySelector('.matrix').outerHTML === mxStd(ourMx()).outerHTML, label: t.getAttribute('aria-label'), lines: Math.round(n.getBoundingClientRect().height / parseFloat(N.lineHeight)), title: n.title, nm: n.textContent,
    rect: [r.left, r.top, r.right, r.bottom], pale: getComputedStyle(t.querySelector('.matrix')).opacity, mark: !!t.querySelector('.cmst')}; })()"""
LINE = """(() => { const t = document.querySelector('#view .cddv.dvt:not(.prdvh)'), r = t.getBoundingClientRect(), d = t.closest('.cdd, .cmd'), svgs = [...d.querySelectorAll('svg')].filter(s => s.closest('.cdd, .cmd') === d && !s.closest('.cddv'));
  const boxes = [...d.querySelectorAll('.cdbox:not(.cddv), .dnbox, .sbox, .prbox, .lbox, .cdaddrow, .cmsup, .cmcap:not(.dvt)')].map(b => b.getBoundingClientRect()).filter(b => b.width > 0);
  const out = []; svgs.forEach(s => { const S0 = s.getBoundingClientRect(); s.querySelectorAll('path.ln, path.lane, path').forEach(p => { const v = (p.getAttribute('d') || '').match(/[MHVL][^MHVLZ]*/g) || []; let x = 0, y = 0; const pts = [];
    v.forEach(c => { const n = c.slice(1).trim().split(/[ ,]+/).map(Number); if (c[0] === 'M' || c[0] === 'L') { x = n[0]; y = n[1]; } else if (c[0] === 'H') x = n[0]; else if (c[0] === 'V') y = n[0]; pts.push([x + S0.left, y + S0.top]); });
    for (let i = 0; i < pts.length; i++) { const [px, py] = pts[i], onR = Math.abs(px - r.right) <= 1.5, onL = Math.abs(px - r.left) <= 1.5; if ((onR || onL) && py > r.top && py < r.bottom) { const q = pts[i + 1] || pts[i - 1]; if (!q || Math.abs(q[1] - py) > .5) continue; const x0 = Math.min(px, q[0]), x1 = Math.max(px, q[0]);
      out.push({mid: Math.abs(py - (r.top + r.bottom) / 2), over: boxes.some(b => py > b.top + .5 && py < b.bottom - .5 && x1 > b.left + .5 && x0 < b.right - .5)}); } } }); });
  return out; })()"""
async def go(pg, E, st):
  await E("prSel = null; capSel = null; cdSel = null; goId('%s')" % st); await pg.wait_for_timeout(600)
async def body(pg, E, chk, w):
  await pg.emulate_media(reduced_motion="reduce")
  seen = {}
  for st, nm in STEPS:
    await go(pg, E, st); seen[st] = await E(LOOK)
    if SHOT:
      await E("document.querySelector('#view .cddv.dvt').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(250)
      await pg.screenshot(path=os.path.join(SHOT, "512 - built, %s, %d.png" % (nm, w)))
  base = seen["prop"]
  for st, nm in STEPS:
    t = seen[st]
    chk("%d %s: the tile's size, ground, frame and type are Propagation's" % (w, nm), [t and t["size"], t and t["look"]], t and t["look"] == base["look"] and (t["size"] == [250, 250] if w > 700 else t["size"][0] == t["size"][1] and t["size"][0] <= 250))
    chk("%d %s: its Matrix is the same drawing, at Propagation's scale" % (w, nm), t and t["mxStd"], t and t["mx"] == base["mx"] and t["mxStd"])
    chk("%d %s: its name says The Deliverable, the name, with this Deployment's Licence Matrix%s" % (w, nm, ", and its mark" if st == "map" else ""), t and t["label"], t and t["label"].startswith("The Deliverable, Moon Box, with this Deployment's Licence Matrix") and ((t["label"].endswith(", Done") or t["label"].endswith(", To do")) and t["mark"] if st == "map" else not t["mark"]))
    if st != "map" and w > 700:
      L = await E(LINE); chk("%d %s: a line meets the tile's edge at half its height and lies over no box" % (w, nm), L, len(L) > 0 and any(x["mid"] <= 1 for x in L) and not any(x["over"] for x in L))
  if w == 1440:
    await go(pg, E, "agree"); t = await E("(() => { const ps = [...document.querySelectorAll('#view .cdcol>.cdbox:not(.cdopen):not([data-acc])')].map(b => Math.round(b.getBoundingClientRect().top)); return [ps.length, new Set(ps).size, getComputedStyle(document.querySelector('#view .cdd.cdag')).gridTemplateColumns]; })()")
    chk("%d Carrying the Licence: three pages stand in a row; the left column 292px, the gap 30px" % w, t, t[0] == 3 and t[1] == 1 and t[2].startswith("292px 30px"))
    await go(pg, E, "map"); t = await E("(() => { const t = document.querySelector('#view .cmd .cddv.dvt').getBoundingClientRect(), f = document.querySelector('#view .cmd .cmframe').getBoundingClientRect(); return [Math.round(t.right - f.right), Math.round(t.width)]; })()")
    chk("%d Component Map: the tile over the frame's side at its right, as the card was" % w, t, t[0] > 0 and t[1] == 250)
  # a click on the Component Map opens it, the same box as before
  await go(pg, E, "map"); await pg.locator("#view .cmd .cddv.dvt").click(); await pg.wait_for_timeout(500)
  t = await E("[capSel, !!document.querySelector('#view .cmopen.isdeliv .cmopencard'), (document.querySelector('#view .cmopen.isdeliv .cmohead .k') || {}).textContent]")
  chk("%d a click on the tile opens the Deliverable's own box" % w, t, t[0] == 0 and t[1] and t[2] == "Native Capability")
  await E("capSel = null; draw()")
  # the Matrix follows the licence on every step
  await E("(() => { const p = S.decl.entries.profiles.R = S.decl.entries.profiles.R || {}; p.downstream = !p.downstream; remember(); })()"); ok = []
  for st, nm in STEPS:
    await go(pg, E, st); t = await E(LOOK); ok.append(bool(t) and t["mxStd"] and t["mx"] != base["mx"])
  chk("%d a Profile changed shows in the tile on all four steps" % w, ok, all(ok))
  await E("(() => { const p = S.decl.entries.profiles.R; p.downstream = !p.downstream; remember(); })()")
  # no Profile yet: the pale Matrix
  await E("window.__pf = JSON.stringify(S.decl.entries.profiles); S.decl.entries.profiles = {}; remember()"); ok = []
  for st in ("map", "agree", "dnop"):
    await go(pg, E, st); t = await E(LOOK); ok.append(t and t["pale"])
  chk("%d no Profile chosen yet: the pale Matrix stands there" % w, ok, ok == ["0.45"] * 3)
  await E("S.decl.entries.profiles = JSON.parse(window.__pf); remember()")
  # a name of 60 letters
  long = "Moon Box Orbital Lighting and Weather Service for the Cloudy"
  await E("(n => { S.decl.entries.deliverable = n; remember(); })", long); ok = []
  for st, nm in STEPS:
    await go(pg, E, st); t = await E(LOOK); ok.append([st, t["lines"], t["title"] == long, t["size"]])
  chk("%d a name of %d letters: up to two lines, whole in its title, the tile's size kept" % (w, len(long)), ok, all(x[1] <= 2 and x[2] and (x[3] == [250, 250] or w <= 700) for x in ok))
  await E("S.decl.entries.deliverable = 'Moon Box'; remember()")
_prwalk.run("r512", body, (1440, 1100, 420))
