# no points to the suggested term: hovered, focused or clicked, the no of a yes/no in the first part of a party's card opens its term and runs the pointer to it
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT517")
KEEP = "window._dep = JSON.stringify(S.deployment)"
OPEN = "(nm => { prSel = null; prEd = null; cdPan = null; cdPtr = null; goId('prop'); prPick(prParties().find(P => P.nm === nm).id); })"
ST = """(() => { const c = document.querySelector('#view .prcard'), C = c.getBoundingClientRect(), s = document.querySelector('#view .prd>svg.cdptr'), O = s && s.getBoundingClientRect(), L = s && s.querySelector('path.pl, path.pg'), R = e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }, on = c.querySelector('.cdpt.on'), T = [...c.querySelectorAll('.cdref')], op = T.filter(x => x.classList.contains('on'));
  const n = L ? L.getAttribute('d').match(/-?[\\d.]+/g).map(Number) : [], pts = []; for (let i = 0; i < n.length; i += 2) pts.push([n[i] + O.left, n[i + 1] + O.top]);
  return {open: op.map(x => T.indexOf(x)), lit: T.filter(x => x.classList.contains('cdlit')).map(x => T.indexOf(x)), on: on && R(on), say: on && on.getAttribute('aria-describedby') === (op[0] || {}).id, pts, dots: s ? s.querySelectorAll('circle.pd').length : 0, panel: op[0] ? R(op[0]) : null, card: [C.left, C.top, C.right, C.bottom],
    btn: [...c.querySelectorAll('.seg>button')].filter(b => b !== on && b.getClientRects().length).map(R), txt: [...c.querySelectorAll('.prw, .prsh, .prrm, .prhead>span, .cdref .t, .cdref .cl')].filter(b => b.getClientRects().length).map(R), foc: !!document.activeElement.closest('.prno'), ans: [...c.querySelectorAll('.prpart.mine .prrow')].map(r => (r.querySelector('.seg>button[aria-pressed=true]') || {textContent: null}).textContent), y: scrollY}; })()"""
near = lambda a, b, t=1.2: abs(a - b) <= t
def touches(pts, r):
  for (x1, y1), (x2, y2) in zip(pts, pts[1:]):
    if min(x1, x2) < r[2] - .5 and max(x1, x2) > r[0] + .5 and min(y1, y2) < r[3] - .5 and max(y1, y2) > r[1] + .5: return True
  return False
def good(t, k):
  p = t["pts"]
  return bool(t["open"] == [k] and t["lit"] == [k] and t["on"] and t["say"] and len(p) == 5 and t["dots"] == 2
    and near(p[0][0], t["on"][2]) and t["on"][1] < p[0][1] < t["on"][3] and near(p[1][0], p[0][0] + 10) and near(p[2][1], t["panel"][1] - 10) and near(p[3][0], t["panel"][2] - 18) and near(p[4][1], t["panel"][1])
    and p[1][0] < t["card"][2] and not any(touches(p, r) for r in t["btn"] + t["txt"]))
async def body(pg, E, chk, w):
  await pg.emulate_media(reduced_motion="reduce"); await E(KEEP); await E("document.querySelector('.rail') && 0")
  NO = pg.locator("#view .prcard .prpart.mine .prno"); wait = pg.wait_for_timeout
  async def away(): await pg.mouse.move(3, 3); await wait(150)
  async def shot(name):
    if SHOT: await wait(300); await pg.screenshot(path=os.path.join(SHOT, "517 - built, %s, %d.png" % (name, w)))
  for nm, who in (("Control Plane", "a Supplier"), ("Lunar Logistics", "an Operator")):
    await E(OPEN, nm); await wait(500); n = await NO.count(); await away()
    for k in sorted({0, n - 1}):
      b = NO.nth(k); await b.evaluate("e => e.scrollIntoView({block: 'center'})"); await wait(200); await E("document.activeElement.blur()")
      t0 = await E(ST); chk("%d %s, line %d: nothing open before" % (w, who, k + 1), [t0["open"], t0["pts"]], t0["open"] == [] and not t0["pts"])
      await b.hover(); await wait(300); t = await E(ST); chk("%d %s, line %d: hovering no opens the term and the pointer runs from its edge into it, over no button and no word" % (w, who, k + 1), [t["open"], t["pts"], t["on"], t["panel"], t["dots"]], good(t, 0) and near(t["y"], t0["y"], .6))
      await shot("no hovered, %s, line %d" % (who, k + 1))
      await away(); t = await E(ST); chk("%d %s, line %d: leaving clears the line and the frame, the term stays open" % (w, who, k + 1), [t["open"], t["lit"], t["pts"], t["dots"]], t["open"] == [0] and not t["lit"] and not t["pts"] and not t["dots"])
      await pg.locator("#view .prcard .prhead .prti").first.click(); await wait(200); t = await E(ST); chk("%d %s, line %d: a click outside the term folds it, the card open" % (w, who, k + 1), t["open"], t["open"] == [])
      await away(); await b.evaluate("e => e.previousElementSibling.focus()"); await pg.keyboard.press("Tab"); await wait(300); t = await E(ST); chk("%d %s, line %d: the keyboard on no does the same, and keeps it" % (w, who, k + 1), [t["open"], t["foc"]], good(t, 0) and t["foc"])
      await pg.keyboard.press("Shift+Tab"); await wait(200); t = await E(ST); chk("%d %s, line %d: leaving it with the keyboard clears the line" % (w, who, k + 1), [t["open"], t["pts"]], t["open"] == [0] and not t["pts"])
      await E("prTermFold()"); await away()
      y = pg.locator("#view .prcard .prpart.mine .prrow .seg").nth(k).locator("button", has_text="yes"); await y.hover(); await wait(200); a = await E(ST); await y.click(); await wait(300); c = await E(ST)
      chk("%d %s, line %d: yes opens nothing, hovered or clicked" % (w, who, k + 1), [a["open"], c["open"], c["ans"]], a["open"] == c["open"] == [] and not c["pts"] and c["ans"][k] == "yes")
      cl = pg.locator("#view .prcard .prpart.mine .prrow .seg").nth(k).locator(".segclr"); r = await E("(() => { const e = [...document.querySelectorAll('#view .prcard .prpart.mine .segclr')].find(x => x.getClientRects().length), c = document.querySelector('#view .prcard').getBoundingClientRect(), r = e.getBoundingClientRect(), g = e.closest('.seg').getBoundingClientRect(); return [r.right <= c.right && r.left >= c.left, r.top >= g.bottom, Math.abs(r.right - g.right) <= 1 && r.width < 50]; })()"); chk("%d %s, line %d: Clear under its yes/no, inside the card" % (w, who, k + 1), r, all(r)); await cl.hover(); await cl.click(); await wait(300); c = await E(ST); chk("%d %s, line %d: Clear opens nothing" % (w, who, k + 1), [c["open"], c["ans"]], c["open"] == [] and c["ans"][k] is None)
      await away(); await NO.nth(k).click(); await wait(300); t = await E(ST); chk("%d %s, line %d: a click on no stores it and points" % (w, who, k + 1), [t["open"], t["ans"], t["pts"]], good(t, 0) and t["ans"][k] == "no")
      await away(); await NO.nth(k).evaluate("e => { document.activeElement.blur(); prTermFold(); e.click(); }"); await wait(300); t = await E(ST); chk("%d %s, line %d: a tap, with no hover before it, too" % (w, who, k + 1), t["open"], good(t, 0))
      await pg.locator("#view .prcard .cdref .refcopy").first.click(); await wait(200); t = await E(ST); chk("%d %s, line %d: Copy reached, the term still open" % (w, who, k + 1), t["open"], t["open"] == [0] and not t["pts"])
      await pg.locator("#view .prcard .cdref .hd .t").first.click(); await wait(250); t = await E(ST); chk("%d %s, line %d: its own minus folds it" % (w, who, k + 1), t["open"], t["open"] == [])
      await NO.nth(k).hover(); await wait(200); await pg.locator("#view .prcard>.prfoot .prclose").click(); await wait(300); await away(); await E("nm => prPick(prParties().find(P => P.nm === nm).id)", nm); await wait(400); t = await E(ST); chk("%d %s, line %d: the card closed and opened again: folded" % (w, who, k + 1), t["open"], t["open"] == [])
      await E("S.deployment = JSON.parse(window._dep); remember()"); await E(OPEN, nm); await wait(400)
    g = await E("[...document.querySelectorAll('#view .prcard .cdpt')].every(b => b.matches('.prpart.mine .seg>button:nth-child(2)') && document.getElementById(b.getAttribute('aria-describedby')).matches('.cdref'))"); chk("%d %s: only no points, and says so" % (w, who), g, g)
  # the fold does not take the focus from what was clicked
  await E(OPEN, "Lunar Logistics"); await wait(400); await E("prEdit()"); await wait(300); await NO.first.hover(); await wait(200); await pg.locator("#view .prrec .dnname").click(); await wait(250); await pg.keyboard.type("X"); await wait(200)
  t = [await E("document.activeElement.matches('.dnname')"), (await E(ST))["open"]]; chk("%d a click into a field of the record folds it and keeps the field" % w, t, t == [True, []])
  # two agreements, one term for both (521)
  await E("S.deployment = JSON.parse(window._dep); (o => dnDealsW(o).push({agreement: agId(cdAgs()[0]), signed_on: '2026-12-01'}))(dnList().find(o => o.name === 'Lunar Logistics')); remember()")
  await E(OPEN, "Lunar Logistics"); await wait(500); n = await NO.count(); chk("%d two agreements: a no in each block" % w, n, n == 2)
  for k in range(n):
    await away(); b = NO.nth(k); await b.evaluate("e => e.scrollIntoView({block: 'center'})"); await wait(200); await b.hover(); await wait(300); t = await E(ST); chk("%d two agreements: the no of block %d points to the one term" % (w, k + 1), [t["open"], t["pts"]], good(t, 0)); await shot("two agreements, from the %s" % ("first", "second")[k])
  # with motion: the comet runs, the frame comes at its arrival
  await pg.emulate_media(reduced_motion="no-preference"); await E("S.deployment = JSON.parse(window._dep); remember()"); await E(OPEN, "Control Plane"); await wait(1800); await NO.first.evaluate("e => e.scrollIntoView({block: 'center'})"); await wait(400); await away()
  bx = await NO.first.bounding_box(); t = await E("""q => new Promise(ok => { const b = document.querySelector(q); b.dispatchEvent(new MouseEvent('mouseenter')); const o = []; const t0 = performance.now(), k = () => { o.push([performance.now() - t0, !!document.querySelector('#view .prcard .cdref.cdlit'), !!document.querySelector('#view .prd>svg.cdptr .comet'), !!document.querySelector('#view .prd>svg.cdptr path.pl')]); performance.now() - t0 < 1600 ? requestAnimationFrame(k) : ok(o); }; requestAnimationFrame(k); })""", "#view .prcard .prno")
  run = [x for x in t if x[0] < 380]; chk("%d with motion: the comet runs first, the frame at its arrival, the line stays" % w, [len(t), t[-1]], run and all(not x[1] and x[2] for x in run[1:]) and t[-1][1] and t[-1][3] and not t[-1][2])
if __name__ == "__main__": _prwalk.run("r517", body, (1440, 420))
