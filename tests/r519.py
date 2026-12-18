# the closing screen after the Value Chain: not a step; its mark in the bar's gap, its words, the ways there and back
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT519")
CLOSE = """(() => { LETTERS.forEach(l => { const p = ensureP(l); p.core = true; }); const full = LETTERS.map(l => ({profile: l, upstream: false, core: true, downstream: false}));
  capsOf().forEach(c => { if (c.supplier) { c.supplier.has_own_licence = true; c.supplier.hand_matrix = mxNorm(full); } }); dnList().forEach(o => { if (dnIdent(o) !== 'u') { o.has_own_licence = true; o.hand_matrix = mxNorm(full); } });
  prParties().forEach(P => prReqs(P).filter(r => r.set).forEach(r => prSet(P, r, true))); remember(); draw(); })()"""
SEEN = """(() => { const V = document.querySelector('#view'), q = s => V.querySelector(s), tx = e => e ? e.textContent : null, cs = e => getComputedStyle(e), h = q('.vendh'), p = q('.vendp'), b = q('.vendb'), k = q('.vendk');
  return {at: S.at, cur: document.querySelectorAll('#steps [aria-current=step]').length, red: [...document.querySelectorAll('.app>svg.hereline')].filter(e => cs(e).display !== 'none').length, kick: !!q('.kicker'), n: document.querySelectorAll('#steps button[data-step]').length, inSteps: steps().some(x => x.id === S.at),
    h: tx(h), p: tx(p), save: tx(b.querySelector('p')), k: tx(k), li: [...b.querySelectorAll('li')].map(tx), bold: [...b.querySelectorAll('li>b')].map(tx),
    look: [cs(h).fontSize, /lora|serif/i.test(cs(h).fontFamily.split(',')[0]), cs(p).fontSize, cs(b).borderTopWidth, cs(b).borderLeftWidth, cs(b).borderTopColor, cs(b).borderLeftColor, cs(b).borderTopLeftRadius, cs(b).backgroundColor, cs(k).textTransform], bw: Math.round(b.getBoundingClientRect().width), vw: Math.round(p.parentElement.clientWidth),
    foot: [(q('.nav .dk.b .nm') || {}).textContent, !!q('.nav .dk.n')], forms: V.querySelectorAll('input, textarea, select, form, a[href]').length, over: document.documentElement.scrollWidth <= innerWidth}; })()"""
MARK = """(() => { const m = document.querySelector('#steps>li.vend'); if (!m) return null; const R = e => e.getBoundingClientRect(), t = m.querySelector('svg'), w = m.querySelector('span'), ns = [...document.querySelectorAll('#steps button[data-step]>.n')], k = ns.findIndex(n => n.closest('li').classList.contains('later')), a = R(ns[k - 1]), b = R(ns[k]), T = R(t), W = R(w), s = getComputedStyle(w);
  return {words: w.textContent, tri: [T.width, T.height, t.querySelector('path').getAttribute('fill')], gap: [a.right, b.left], mid: (T.left + T.right) / 2, wmid: (W.left + W.right) / 2, tip: T.top - b.bottom, under: W.top >= T.bottom - .5, look: [s.fontSize, s.color], rail: W.bottom <= R(document.querySelector('#view .vendh')).top - 8, before: m.previousElementSibling.querySelector('button').dataset.step, after: m.nextElementSibling.classList.contains('later')}; })()"""
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout
  await E("PRE_RELEASE = true; draw()")   # as the tool is given out: the whole of Issue is striped
  # something open on Propagation: its foot stops as before
  await E("goId('prop')"); await wait(400); t = await E("[prOpen().length > 0, !!document.querySelector('#view .nav .dk.n'), document.querySelector('#view .nav .dst').textContent]")
  chk("%d something open on Propagation: its line, no way on" % w, t, t == [True, False, "3 Mismatches are still open here. They have to be resolved before you can go on."])
  dep = await E("JSON.stringify([S.deployment, S.decl.entries.profiles])"); n0 = await E("document.querySelectorAll('#steps button[data-step]').length")
  await E(CLOSE); await wait(400); t = await E("[prOpen().length, (document.querySelector('#view .nav .dk.n .nm') || {}).textContent]"); chk("%d nothing open: the foot shows End of this version at the right" % w, t, t == [0, "End of this version"])
  await pg.locator("#view .nav .dk.n").click(); await wait(1800); s = await E(SEEN)
  chk("%d it opens the screen, which is no step: none current, no red line, no kicker, none more in the bar" % w, [s["at"], s["cur"], s["red"], s["kick"], s["n"], s["inSteps"]], [s["at"], s["cur"], s["red"], s["kick"], s["inSteps"]] == ["vend", 0, 0, False, False] and s["n"] == n0)
  chk("%d its words" % w, [s["h"], s["p"], s["save"], s["k"], s["li"]], s["h"] == "This version of the Licence Manager ends here." and s["p"] == "AIC-DC licences can be issued once the first edition of the Standard is published. The steps that lead to issuing a licence, and to looking after it once issued, will come with it."
    and s["save"] == "Your licence is saved on your drive as far as you have taken it. You can come back to any step and change it." and s["k"] == "Still to come, in later versions"
    and s["li"] == ["Deployment Scope: what the Deployment covers.", "Records: the records each Profile asks for.", "Issue: the Deployment Declaration, signing it and publishing the licence.", "After issue: keeping the licence up to date, its changes and its end."])
  g = await E("[...document.querySelectorAll('#steps li.grp')].map(e => e.firstChild.textContent).slice(-3)"); chk("%d its three names are the bar's" % w, g, g == s["bold"][:3])
  chk("%d its look: the heading 26px in the serif, the line 16px, a plain white box with no blue edge, at most 760px" % w, [s["look"], s["bw"]], s["look"] == ["26px", True, "16px", "1px", "1px", "rgb(213, 220, 228)", "rgb(213, 220, 228)", "10px", "rgb(255, 255, 255)", "uppercase"] and (s["bw"] == 760 if w == 1440 else s["bw"] <= 400) and s["over"])
  if w == 1440: o = await E("(() => { const r = document.createRange(); r.selectNodeContents(document.querySelector('#view .vendb>p')); return r.getClientRects().length; })()"); chk("%d the box's sentence on one line" % w, o, o == 1)
  chk("%d the foot: Propagation back, nothing at the right; nothing is asked and no link leads out" % w, [s["foot"], s["forms"]], s["foot"] == ["Propagation", False] and s["forms"] == 0)
  if SHOT: await pg.screenshot(path=os.path.join(SHOT, "519 - built, %d.png" % w), full_page=True)
  if w == 1440:
    m = await E(MARK); chk("%d the mark: 12 by 7, grey, its tip 4px under the bar, in the middle of the gap, its words under it, centred" % w, m, m["words"] == "End of this version" and m["tri"] == [12, 7, "#6B7280"] and abs(m["mid"] - sum(m["gap"]) / 2) <= .6 and m["gap"][0] < m["mid"] < m["gap"][1] and abs(m["wmid"] - m["mid"]) <= .6 and abs(m["tip"] - 4) <= .6 and m["under"] and m["look"] == ["12px", "rgb(75, 85, 99)"] and m["rail"] and m["before"] == "prop" and m["after"])
    await pg.set_viewport_size({"width": 1100, "height": 1300}); await wait(400); m = await E(MARK); chk("%d at another width the mark follows the gap" % w, m["mid"], abs(m["mid"] - sum(m["gap"]) / 2) <= .6); await pg.set_viewport_size({"width": w, "height": 1300}); await wait(300)
  else:
    f = await E("document.querySelector('.rail>.fold .fl').textContent"); chk("%d the folded bar names the screen, with no number" % w, f, f == "End of this version")
    await pg.locator(".rail>.fold").click(); await wait(400); m = await E(MARK); o = await E("(() => { const r = document.querySelector('#steps>li.vend span').getBoundingClientRect(); document.querySelector('#steps>li.vend').scrollIntoView({block: 'center'}); const q = document.querySelector('#steps>li.vend').getBoundingClientRect(), e = document.elementFromPoint(q.left + 30, q.top + q.height / 2); return !!e && !!e.closest('.rail'); })()")
    chk("%d opened, its list has the mark between the Value Chain and Deployment Scope, over the page" % w, [m, o], m["words"] == "End of this version" and m["before"] == "prop" and m["after"] and m["under"] and o)
    if SHOT: await pg.screenshot(path=os.path.join(SHOT, "519 - built, the folded bar opened, %d.png" % w))
    await pg.locator(".rail>.fold").click(); await wait(300)
  # back, and the mark goes
  await pg.locator("#view .nav .dk.b").click(); await wait(1800); t = await E("[S.at, !!document.querySelector('#steps>li.vend'), document.querySelector('#steps [aria-current=step]').dataset.step]"); chk("%d Propagation goes back and is marked again, the mark gone" % w, t, t == ["prop", False, "prop"])
  # each striped band, also with something open
  await E("d => { const [a, b] = JSON.parse(d); S.deployment = a; S.decl.entries.profiles = b; remember(); goId('agree'); }", dep); await wait(400)
  if w == 1440:
    n = await E("document.querySelectorAll('#steps li.later, #steps li.shut').length"); hit = []
    for k in range(n):
      li = pg.locator("#steps li.later:not(.grp), #steps li.shut").nth(k)
      if k >= await pg.locator("#steps li.later:not(.grp), #steps li.shut").count(): break
      r = await li.bounding_box(); ti = await li.evaluate("e => document.getElementById(e.querySelector('button').getAttribute('aria-describedby')).textContent"); await pg.mouse.click(r["x"] + r["width"] / 2, r["y"] + 6); await wait(200); hit.append([await E("S.at"), ti]); await E("goId('agree')"); await wait(150)
    chk("%d a click on each striped segment opens it, the note its description (522)" % w, hit, len(hit) == n - 2 and all(x[0] == "vend" for x in hit) and {x[1] for x in hit} == {"Not yet included in this version of the Licence Manager.", "Opens with the first edition of the Standard."})
    out = []
    for nm in ("Deployment Scope", "Records", "Issue"):
      await pg.locator("#steps li.grp", has_text=nm).last.focus(); await pg.keyboard.press("Enter"); await wait(200); out.append(await E("S.at")); await E("goId('agree')"); await wait(150)
    chk("%d the keyboard on each band's name opens it too" % w, out, out == ["vend"] * 3)
  # the address and the place last seen
  await E("goId('vend')"); await wait(300); t = await E("[location.hash.split('/').pop(), atOf('end-of-this-version')]"); chk("%d its address" % w, t, t == ["end-of-this-version", "vend"])
  # with Propagation not in the bar, the last step of the Value Chain leads here
  await E("(() => { LETTERS.forEach(l => { const p = ensureP(l); p.upstream = p.downstream = false; }); S.buildOn = false; S.deployment.downstream_operators = []; capsOf().forEach(c => { c.supplied = false; delete c.supplier; }); remember(); draw(); })()"); await wait(400)
  last = await E("(() => { const s = steps(), i = s.findIndex(x => x.id === LATER_BEFORE); return s[i - 1].id; })()"); await E("goId('%s')" % last); await wait(400)
  t = await E("[steps().some(x => x.id === 'prop'), S.at, (document.querySelector('#view .nav .dk.n .nm') || {}).textContent]"); chk("%d Propagation absent: the last Value Chain step leads here" % w, t, t[0] is False and t[1] in ("map", "dnop") and t[2] == "End of this version")
  await E("goId('vend')"); await wait(300); t = await E("[(document.querySelector('#view .nav .dk.b .nm') || {}).textContent, shortT(steps().find(x => x.id === '%s'))]" % last); chk("%d ... and its foot goes back to that step" % w, t, t[0] == t[1])
_prwalk.run("r519", body, (1440, 420))
