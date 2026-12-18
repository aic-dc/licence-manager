# a striped band's note is the second line of the name card, not a browser tip
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT522")
LATER = "Not yet included in this version of the Licence Manager."; ISSUE = "Opens with the first edition of the Standard."
CARD = """(() => { const c = document.getElementById('stepname'); if (!c || c.hidden) return null; const n = c.querySelector('.sn'), s = n && getComputedStyle(n), r = c.getBoundingClientRect(), F = document.querySelector('.rail').getBoundingClientRect(); return {name: c.firstChild.textContent, note: n && n.textContent, look: s && [s.fontSize, s.color, s.fontFamily === getComputedStyle(c).fontFamily, s.fontWeight], under: !n || n.getBoundingClientRect().top >= r.top + 18, w: Math.ceil(r.width), whole: c.scrollWidth <= c.clientWidth && c.scrollHeight <= c.clientHeight, in: r.left >= F.left && r.right <= F.right}; })()"""
SEGS = """[...document.querySelectorAll('#steps button[data-step]')].map(b => { const r = b.getBoundingClientRect(), li = b.closest('li'), d = document.getElementById(b.getAttribute('aria-describedby')); return {id: b.dataset.step, name: b.dataset.name, x: r.left + r.width / 2, y: r.top + r.height / 2, kind: li.classList.contains('later') ? 'later' : li.classList.contains('shut') ? 'shut' : 'step', dis: b.disabled, say: d && d.textContent, bg: getComputedStyle(b.querySelector('.n')).backgroundImage.includes('repeating')}; })"""
async def body(pg, E, chk, w):
  wait = pg.wait_for_timeout; await E("PRE_RELEASE = true; goId('agree')"); await wait(500); await pg.mouse.move(3, 700); await E("scrollTo(0, 0)")
  want = {"later": LATER, "shut": ISSUE, "step": None}
  t = await E("[...document.querySelectorAll('#steps [title], #steps[title], .rail>.fold[title]')].map(e => e.outerHTML.slice(0, 90))"); chk("%d no element of the bar has a title" % w, t, t == [])
  segs = await E(SEGS); kinds = {s["kind"] for s in segs}; chk("%d each striped segment described by its note, the steps by none" % w, [[s["id"], s["say"]] for s in segs], kinds == {"later", "shut", "step"} and all(s["say"] == want[s["kind"]] for s in segs) and (w != 1440 or all(s["bg"] for s in segs if s["kind"] != "step")))
  if w == 1440:
    good = lambda c, s: bool(c) and c["name"] == s["name"] and c["note"] == want[s["kind"]] and c["whole"] and c["in"] and c["under"] and (not c["note"] or (c["w"] <= 260 and c["look"] == ["12px", "rgb(107, 114, 128)", True, "400"]))
    hov, foc = [], []
    for s in segs:
      await pg.mouse.move(s["x"], s["y"]); await wait(60); c = await E(CARD)
      if not good(c, s): hov.append([s["id"], c])
      if SHOT and s["id"] in ("caps", "later-0-0", "publish"): await pg.screenshot(path=os.path.join(SHOT, "522 - built, %s hovered, 1440.png" % s["name"]), clip={"x": 0, "y": 0, "width": 1440, "height": 520})
    chk("%d hovered: the name, and on a striped segment the note under it, 12px grey, at most 260px wide" % w, hov or len(segs), not hov)
    await pg.mouse.move(3, 700); await wait(60)
    for s in segs:
      if s["dis"]: continue
      await E("id => document.querySelector('#steps button[data-step=\"' + id + '\"]').focus()", s["id"]); await wait(30); c = await E(CARD)
      if not good(c, s): foc.append([s["id"], c])
    chk("%d focused: the same, Issue's too" % w, foc or sum(not s["dis"] for s in segs), not foc and not any(s["dis"] for s in segs if s["kind"] != "step"))
    last = [s for s in segs if s["kind"] == "shut"][0]; await E("id => document.querySelector('#steps button[data-step=\"' + id + '\"]').focus()", last["id"]); await pg.keyboard.press("Enter"); await wait(300); t = await E("S.at"); chk("%d the keyboard on Issue's segment opens the closing screen" % w, t, t == "vend")
    await E("goId('agree')"); await wait(200); t = await E("[...document.querySelectorAll('#steps .gnote')].map(e => e.getClientRects().length)"); chk("%d the note is not in the bar itself" % w, t, t == [0, 0, 0])
  else:
    await pg.locator(".rail>.fold").click(); await wait(400)
    t = await E("[...document.querySelectorAll('#steps li.grp')].map(g => { const n = g.querySelector('.gnote'); if (!n) return [g.firstChild.textContent, null]; const s = getComputedStyle(n), r = document.createRange(); r.selectNode(g.firstChild); const a = r.getBoundingClientRect(), b = n.getBoundingClientRect(); return [g.firstChild.textContent, n.textContent, s.fontSize, s.color, s.textTransform, b.top >= a.bottom - 1, b.right <= innerWidth, b.width > 0]; })")
    L = ["12px", "rgb(107, 114, 128)", "none", True, True, True]; chk("%d in the folded bar's list the note stands under the band's name, the same grey" % w, t, t[-3:] == [["Deployment Scope", LATER] + L, ["Records", LATER] + L, ["Issue", ISSUE] + L] and all(x[1] is None for x in t[:-3]))
    if SHOT:
      v = pg.viewport_size; await pg.set_viewport_size({"width": w, "height": 1500}); await wait(300); await pg.screenshot(path=os.path.join(SHOT, "522 - built, the folded bar opened, 420.png")); await pg.set_viewport_size(v)
_prwalk.run("r522", body, (1440, 420))
