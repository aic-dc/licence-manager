# the pair as a domino: the party's own box, grown, docks against the Deliverable's tile; bands join the dots that meet; a card under it
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT509")
PID = "(nm => prParties().find(P => P.nm === nm).id)"
BEFORE = """(id => { const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, b = document.querySelector('#view .prbox[data-pr="' + id + '"]'), j = document.querySelector('#view .prmid>.prjk');
  return {box: b && R(b), words: b && [...b.querySelectorAll('.sbtx>*')].map(e => e.textContent), tile: R(j)}; })"""
GEO = """(id => { const R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, k = document.querySelector('#view .prd>.prdock'); if (!k) return null;
  const half = k.querySelector('.prhalf'), dv = k.querySelector('.prdvh'), P = prParties().find(q => q.id === id), O = k.querySelector('.prdom').getBoundingClientRect();
  const mxs = [...k.querySelectorAll('.prdom .nmx')].map(n => [getComputedStyle(n).getPropertyValue('--mxs').trim(), [...n.querySelectorAll('tr')].map(t => Math.round(t.getBoundingClientRect().height * 10) / 10), Math.round(n.querySelector('tr').getBoundingClientRect().top * 10) / 10]);
  const dot = (n, l, c) => { const td = n.querySelector('tr[data-l="' + l + '"]>td:nth-child(' + (MX_ORDER.indexOf(c) + 2) + ')'), m = td.querySelector('.m') || td, r = m.getBoundingClientRect(); return [r.left + r.width / 2 - O.left, r.top + r.height / 2 - O.top]; };
  const hn = half.querySelector('.nmx'), dn = dv.querySelector('.nmx'), rs = P && !P.un && !P.nolic && P.mx ? prReqs(P).filter(r => r.fit != null) : [];
  const bands = [...k.querySelectorAll('svg.prbands path.prband')].map(p => { const n = p.getAttribute('d').match(/-?[\\d.]+/g).map(Number), r = rs.find(q => q.l === p.dataset.l), a = r && dot(hn, r.l, r.pc), b = r && dot(dn, r.l, r.dc);
    return {l: p.dataset.l, col: getComputedStyle(p).stroke, want: r ? (r.fit ? 'rgb(221, 225, 231)' : 'rgb(251, 227, 189)') : null, ends: !!a && Math.hypot(n[0] - a[0], n[1] - a[1]) <= 1 && Math.hypot(n[2] - b[0], n[3] - b[1]) <= 1}; });
  const std = [hn && P.mx ? hn.querySelector('.matrix').outerHTML === mxStd(P.mx).outerHTML : null, dn.querySelector('.matrix').outerHTML === mxStd(ourMx()).outerHTML];
  return {half: R(half), dv: R(dv), words: [...half.querySelectorAll('.sbtx>*')].map(e => e.textContent), mxs, bands, nb: rs.length, std, seam: (k.querySelector('.prseam .st') || {}).textContent, label: k.getAttribute('aria-label'),
    gone: getComputedStyle(document.querySelector('#view .prbox[data-pr="' + id + '"]') || document.body).visibility, card: R(k.querySelector('.prcard')), up: k.classList.contains('up'), focus: document.activeElement && (document.activeElement.closest('.seg') ? 'yesno' : document.activeElement.className),
    pale: hn ? getComputedStyle(hn.querySelector('.matrix')).opacity : null, nolic: !!half.querySelector('.pr-nolic')}; })"""
near = lambda a, b, d=1.01: abs(a - b) <= d
async def body(pg, E, chk, w):
  await pg.emulate_media(reduced_motion="reduce")
  for nm, kind in (("Lunar Logistics", "Operator"), ("Control Plane", "Supplier, one met, one not"), ("General terms of sale", "Unidentified Operators"), ("Lingo", "a licence not known")):
    await E("prSel = null; draw()"); await pg.wait_for_timeout(200); id = await E(PID, nm); b0 = await E(BEFORE, id)
    await E("prPick", id); await pg.wait_for_timeout(250); g = await E(GEO, id)
    chk("%d %s (%s): the domino over the veil, announced with its mark" % (w, nm, kind), g and g["label"], g and g["label"].startswith(nm + " and Moon Box, ") and g["label"].endswith(g["seam"]))
    if w == 1440:
      touch = near(g["half"][0], g["dv"][2]) if g["up"] else near(g["half"][2] if False else g["half"][0], g["dv"][2])
      chk("%d %s: one height, touching along one edge" % (w, nm), [g["half"], g["dv"]], near(g["half"][1], g["dv"][1]) and near(g["half"][3], g["dv"][3]) and (near(g["half"][2], g["dv"][0]) if g["up"] else near(g["half"][0], g["dv"][2])))
      chk("%d %s: the Deliverable's tile has not moved" % (w, nm), [b0["tile"], g["dv"]], all(near(a, c) for a, c in zip(b0["tile"], g["dv"])))
      chk("%d %s: its outer edge where it was" % (w, nm), [b0["box"], g["half"]], near(b0["box"][0], g["half"][0]) if g["up"] else near(b0["box"][2], g["half"][2]))
    chk("%d %s: its own box, the same words in the same order" % (w, nm), [b0["words"], g["words"]], b0["words"] == g["words"])
    chk("%d %s: the box gone from its place while open" % (w, nm), g["gone"], g["gone"] == "hidden")
    if len(g["mxs"]) == 2: chk("%d %s: the two Matrices at one scale, their rows one height and level" % (w, nm), g["mxs"], g["mxs"][0][0] == g["mxs"][1][0] and all(near(a, c, .6) for a, c in zip(g["mxs"][0][1], g["mxs"][1][1])) and near(g["mxs"][0][2], g["mxs"][1][2], .6))
    chk("%d %s: the Matrices' DOM is mxStd()'s" % (w, nm), g["std"], all(x is not False for x in g["std"]))
    if nm in ("Lunar Logistics", "Control Plane"):
      chk("%d %s: a band per Requirement that meets, on the centres of its two dots, in its colour" % (w, nm), g["bands"], len(g["bands"]) == g["nb"] and g["nb"] > 0 and all(x["ends"] and x["col"] == x["want"] for x in g["bands"]))
    if nm == "Control Plane": chk("%d Control Plane: one band amber, one grey" % w, sorted(x["col"] for x in g["bands"]), sorted(x["col"] for x in g["bands"]) == ["rgb(221, 225, 231)", "rgb(251, 227, 189)"])
    if nm == "General terms of sale": chk("%d Unidentified Operators: one Matrix, no band" % w, [len(g["mxs"]), g["bands"]], len(g["mxs"]) == 1 and g["bands"] == [])
    if nm == "Lingo": chk("%d a licence not known: its pale Matrix, ? on the seam, no band" % w, [g["pale"], g["seam"], g["bands"]], g["pale"] == "0.45" and g["seam"] == "?" and g["bands"] == [])
    chk("%d %s: the card 16px under, as wide" % (w, nm), [g["card"], g["half"], g["dv"]], near(g["card"][1] - max(g["half"][3], g["dv"][3]), 16) and near(g["card"][2] - g["card"][0], max(g["half"][2], g["dv"][2]) - min(g["half"][0], g["dv"][0])))
    chk("%d %s: the focus on the first yes/no, or Close" % (w, nm), g["focus"], g["focus"] in ("yesno", "lk prclose"))
    if SHOT and nm in ("Lunar Logistics", "Control Plane", "Lingo"): await E("document.querySelector('#view .prdock').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/509 - built, %s, %d.png" % (nm, w))
  # every way of closing
  id = await E(PID, "Lunar Logistics")
  for how in ("Close", "Escape", "outside"):
    await E("prPick", id); await pg.wait_for_timeout(250)
    if how == "Close": await pg.locator("#view .prcard .prclose").click()
    elif how == "Escape": await pg.keyboard.press("Escape")
    else: await E("document.querySelector('#view .cdw>.cdveil').click()")
    await pg.wait_for_timeout(300); t = await E("[prSel, !!document.querySelector('#view .prdock'), getComputedStyle(document.querySelector('#view .prbox[data-pr=\"%s\"]')).visibility, document.activeElement && document.activeElement.dataset.pr]" % id)
    chk("%d %s closes it, the box back in its place" % (w, how), t, t[0] is None and not t[1] and t[2] == "visible" and (how == "outside" or t[3] == id))
  # the sync panel inside the card, closed by the same link
  await E("prPick", await E(PID, "Sun Box")); await pg.wait_for_timeout(250)
  await pg.locator("#view .prcard .prsyl").click(); await pg.wait_for_timeout(250); a = await E("!!document.querySelector('#view .prcard .cmsyncp.one')")
  await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(250); c = await E("!!document.querySelector('#view .prcard .cmsyncp.one')")
  chk("%d Sync this AIC-DC licence opens the panel inside the card, in the party's record (510), and Edit folds it" % w, [a, c], a and not c)
  await E("prClose()"); await pg.wait_for_timeout(300)
  # motion: none under reduced motion, 420 ms otherwise
  await E("prPick", id); t = await E("[!!document.querySelector('#view .prdock.prmoving'), document.querySelector('#view .prdock .prhalf').style.width]"); await E("prClose()"); await pg.wait_for_timeout(300)
  chk("%d reduced motion: docked at once" % w, t, not t[0])
  await pg.emulate_media(reduced_motion="no-preference")
  if w == 1440:
    await E("prPick", id); await pg.wait_for_timeout(180); mid = await E("(() => { const h = document.querySelector('#view .prdock .prhalf'); return [document.querySelector('#view .prdock').classList.contains('prmoving'), h.getBoundingClientRect().width, getComputedStyle(h.querySelector('.nmx')).getPropertyValue('--mxs').trim()]; })()")
    await pg.wait_for_timeout(500); end = await E("(() => { const h = document.querySelector('#view .prdock .prhalf'); return [document.querySelector('#view .prdock').classList.contains('prmoving'), h.getBoundingClientRect().width, getComputedStyle(h.querySelector('.nmx')).getPropertyValue('--mxs').trim(), [...document.querySelectorAll('#view .prdock svg.prbands path')].length]; })()")
    chk("%d with motion: the box grows from its place, its Matrix scaling with it; then the bands" % w, [mid, end], mid[0] and 250 < mid[1] < 360 and .42 < float(mid[2]) < .62 and not end[0] and near(end[1], 360) and end[2] == "0.62" and end[3] > 0)
    await E("prClose()"); await pg.wait_for_timeout(180); t = await E("[!!document.querySelector('#view .prdock'), prSel]"); await pg.wait_for_timeout(500); t2 = await E("[!!document.querySelector('#view .prdock'), prSel]")
    chk("%d closing plays it back, then the box is in its place" % w, [t, t2], t[0] and t2 == [False, None])
  await pg.emulate_media(reduced_motion="reduce")
  # from a list box of 20
  await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); for (let n = 0; n < 18; n++) L.push({name: 'Fleet ' + n, has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: lu.deals}); remember(); prSel = null; draw(); })()"); await pg.wait_for_timeout(500)
  b0 = await E(BEFORE, await E(PID, "Fleet 3")); id = await E(PID, "Fleet 3")
  await E("document.querySelector('#view .prcol>.lbox').search('Fleet 3')"); await pg.wait_for_timeout(200)
  await pg.locator("#view .prcol>.lbox .lbbody>[data-id=\"%s\"]" % id).click(); await pg.wait_for_timeout(300)
  t = await E("""(() => { const R = e => e.getBoundingClientRect(), k = document.querySelector('#view .prd>.prdock'), l = document.querySelector('#view .prcol>.lbox'), d = document.querySelector('#view .prd'); if (!k) return null; const K = R(k.querySelector('.prdom')), L = R(l), D = R(d);
    return {w: Math.round(K.width), list: getComputedStyle(l).visibility, mid: Math.round(K.left + K.width / 2), want: Math.round((L.left > K.left ? (D.left + L.left - 24) / 2 : (L.right + 24 + D.right) / 2)), dv: Math.round(R(k.querySelector('.prdvh')).left), tile: Math.round(R(document.querySelector('#view .prmid>.prjk')).left)}; })()""")
  if w == 1440: chk("%d from a list of 20: the domino 610px, in the middle of the space beside the list, the list kept; the tile glided there" % w, t, t and t["w"] == 610 and t["list"] == "visible" and abs(t["mid"] - t["want"]) <= 1 and t["dv"] != t["tile"])
  else: chk("%d from a list of 20: the domino opens, the list kept" % w, t, t and t["list"] == "visible")
  if SHOT: await E("document.querySelector('#view .prdock').scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/509 - built, from the list, %d.png" % w)
  if w == 1440:
    id2 = await E(PID, "Fleet 4"); await E("document.querySelector('#view .prcol>.lbox').search('Fleet 4')"); await pg.wait_for_timeout(200); await pg.locator("#view .prcol>.lbox .lbbody>[data-id=\"%s\"]" % id2).click(); await pg.wait_for_timeout(300)
    t = await E("[prSel, document.querySelector('#view .prdock').dataset.pr]"); chk("%d another line, clicked with the mouse: one back, the other brought" % w, t, t == [id2, id2])
  await E("prClose()"); await pg.wait_for_timeout(300)
  if w == 420:
    await E("prPick", await E(PID, "Orbit A") if False else id); await pg.wait_for_timeout(250)
    t = await E("(() => { const k = document.querySelector('#view .prdock'), h = k.querySelector('.prhalf').getBoundingClientRect(), v = k.querySelector('.prdvh').getBoundingClientRect(), d = k.querySelector('.prdom').getBoundingClientRect(), ms = [...k.querySelectorAll('.prdom .nmx')].map(n => [getComputedStyle(n).getPropertyValue('--mxs').trim(), n.querySelector('tr').getBoundingClientRect().top]); return [k.classList.contains('narrow'), Math.abs(h.width - d.width / 2) <= 1 && Math.abs(v.width - d.width / 2) <= 1, Math.abs(h.top - v.top) <= 1, ms.map(m => m[0]), Math.abs(ms[0][1] - ms[1][1]) <= .6]; })()")
    chk("420 narrow: the halves side by side at half the column each, both Matrices at the boxes' scale and level", t, t[0] and t[1] and t[2] and t[3] == ["0.42", "0.42"] and t[4])
    await E("prClose()"); await pg.wait_for_timeout(300)
_prwalk.run("r509", body, (1440, 420))
