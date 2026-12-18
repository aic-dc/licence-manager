# a step's name on the bar: pointing at a segment, or reaching it by Tab, shows its name at once on a white card under the bar
import os, sys, time
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
SHOT = os.environ.get("SHOT503")
CARD = "(() => { const c = [...document.querySelectorAll('#stepname')].filter(x => !x.hidden && x.getClientRects().length), F = document.querySelector('.rail').getBoundingClientRect(); if (c.length !== 1) return [c.length]; const r = c[0].getBoundingClientRect(); return [1, c[0].textContent, Math.round(r.left - F.left), Math.round(F.right - r.right), Math.round(r.height), getComputedStyle(c[0]).pointerEvents]; })()"
SEGS = "[...document.querySelectorAll('#steps button[data-step]')].map(b => { const r = b.getBoundingClientRect(); return [b.dataset.step, b.dataset.name, r.left + r.width / 2, r.top + r.height / 2, r.bottom, (document.getElementById(b.getAttribute('aria-describedby')) || {textContent: ''}).textContent]; })"
async def body(pg, E, chk, w):
  await pg.mouse.move(2, 600); await E("window.scrollTo(0, 0)"); await pg.wait_for_timeout(300)
  segs = await E(SEGS); bad = []; seen = []
  for st, nm, x, y, bot, ti in segs:
    t0 = time.monotonic(); await pg.mouse.move(x, y); c = await E(CARD); dt = (time.monotonic() - t0) * 1000
    top = await E("(document.querySelector('#stepname') || {getBoundingClientRect: () => ({top: 0})}).getBoundingClientRect().top")
    seen.append([st, c[1] if len(c) > 1 else None])
    if not (c[0] == 1 and c[1] == nm + ti and c[2] >= 12 and c[3] >= 12 and c[4] <= (32 if not ti else 90) and c[5] == "none" and abs(top - bot - 9) <= 1.5 and dt < 100): bad.append([st, nm, c, round(dt), round(top - bot, 1)])
  chk("%d - every segment shows its full name at once, one card, 9px under it, inside the bar's frame by 12px, on one line, a striped one with its note under it (522), taking no pointer" % w, bad or len(seen), not bad and len(seen) == len(segs))
  t = await E("[...document.querySelectorAll('#steps button[data-step]')].filter(b => b.hasAttribute('title')).length")
  chk("%d - no segment has a title" % w, t, t == 0)
  if SHOT and w == 1440:
    for st, nm, x, y, bot, ti in segs:
      if st in ("ident", "dnop", "decl") or st == segs[-1][0]: await pg.mouse.move(x, y); await pg.wait_for_timeout(150); await pg.screenshot(path=SHOT + "/503 - built, %s, 1440.png" % nm, clip={"x": 0, "y": 0, "width": 1440, "height": 520})
  await pg.mouse.move(2, 600); await pg.wait_for_timeout(50); t = await E(CARD)
  chk("%d - leaving clears it" % w, t, t == [0])
  await E("document.querySelector('#steps button[data-step]').focus(); document.querySelector('#steps button[data-step]').blur(); (document.querySelector('#fmenu button, #fmenu a, #fmenu [tabindex]') || document.body).focus()")
  await E("const f = [...document.querySelectorAll('#steps button[data-step]:not([disabled])')][0]; const all = [...document.querySelectorAll('a, button, [tabindex]')].filter(e => !e.disabled && e.tabIndex >= 0 && e.getClientRects().length); const i = all.indexOf(f); all[i - 1].focus()")
  await pg.keyboard.press("Tab"); await pg.wait_for_timeout(50); t = await E(CARD); a = await E("document.activeElement.dataset.name")
  chk("%d - Tab to a segment shows its name" % w, [t, a], t[0] == 1 and t[1] == a)
  await pg.keyboard.press("Escape"); await pg.wait_for_timeout(50); t = await E(CARD)
  chk("%d - Escape clears it" % w, t, t == [0])
  cur = await E("S.at"); nb = await E("(() => { const bs = [...document.querySelectorAll('#steps button[data-step]')], i = bs.findIndex(b => b.dataset.step === S.at); const b = bs[i - 1]; const r = b.getBoundingClientRect(); return [b.dataset.step, r.left + r.width / 2, r.top + r.height / 2]; })()")
  await pg.mouse.move(nb[1], nb[2]); await pg.wait_for_timeout(80); await pg.mouse.click(nb[1], nb[2]); await pg.wait_for_timeout(600); t = [await E("S.at"), await E(CARD)]
  chk("%d - a click on the open segment beside the current step goes there, the card gone" % w, [cur, t], t == [nb[0], [0]])
_prwalk.run("r503", body, (1440, 1100))
