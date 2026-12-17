# one closed box on both sides, mirrored: the Component Map's card is the model for the Operators' and Propagation's boxes
import os, sys
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
SHOT = os.environ.get("SHOT497")
BOXES = {"map": "#view .cmd .cmcap.hasmx", "dnop": "#view .cdd .dncol>.dnbox:not(.cdopen)", "prop": "#view .prbox"}
INSIDE = r"""(sel => [...document.querySelectorAll(sel)].filter(b => b.querySelector('.cmspine .matrix')).map(b => { const R = e => e.getBoundingClientRect(), br = R(b), s = R(b.querySelector('.cmspine')), m = R(b.querySelector('.cmspine .matrix'));
  return {nm: (b.querySelector('.nm') || {}).textContent, inside: m.left >= br.left - .5 && m.right <= br.right + .5 && m.top >= br.top - .5 && m.bottom <= br.bottom + .5, l: Math.round(m.left - s.left), r: Math.round(s.right - m.right), pw: Math.round(s.width)}; }))"""
PAIR = r"""(() => { const one = side => { const b = document.querySelector('#view .prbox.' + side + '.hasmx'), R = e => e.getBoundingClientRect(), br = R(b), s = R(b.querySelector('.cmspine')), m = R(b.querySelector('.cmspine .matrix')), t = e => { const c = getComputedStyle(e); return [c.fontSize, c.fontWeight, c.letterSpacing, c.lineHeight, c.color, c.textTransform]; };
    return {w: Math.round(br.width), h: Math.round(br.height), pw: Math.round(s.width), k: t(b.querySelector('.k')), nm: t(b.querySelector('.nm')), line: b.querySelector('.dndeals') ? t(b.querySelector('.dndeals')) : null, toDeliv: Math.round(side === 'up' ? br.right - m.right : m.left - br.left)}; };
  return {up: one('up'), down: one('down')}; })()"""
MARKS = r"""(() => { const bs = [...document.querySelectorAll('#view .prd .prbox, #view .prd .prjk')].map(e => e.getBoundingClientRect()), hit = (a, b) => a.left < b.right && a.right > b.left && a.top < b.bottom && a.bottom > b.top;
  return [...document.querySelectorAll('#view .prmarks>.prmk')].map(m => { const r = m.getBoundingClientRect(), g = bs.map(b => Math.min(Math.abs(r.left - b.right), Math.abs(b.left - r.right))).filter((_, i) => bs[i].top < r.bottom && bs[i].bottom > r.top); return [m.textContent, bs.some(b => hit(r, b)), Math.round(Math.min(...g, 99))]; }); })()"""
FIT = r"""(() => { const p = document.querySelector('#view .prbox.down.hasmx .cmspine'), out = []; const was = [...p.childNodes];
  [stSay({k: 'fail', t: 'not read 16:55'}), stSay({k: 'nourl', t: 'no URL'}), stSay({k: 'chg', t: 'changed · review'}), h('span', {class: 'st prmk pr-nolic'}, 'No licence')].forEach(c => { p.replaceChildren(was[0], c); const P = p.getBoundingClientRect(), C = c.getBoundingClientRect(); out.push([c.textContent, Math.round(P.width), C.left >= P.left + 1 && C.right <= P.right - 1 && c.scrollWidth <= c.clientWidth + 1]); });
  p.replaceChildren(...was); const nl = document.querySelector('#view .prbox .prnolic'); if (nl) { const P = nl.getBoundingClientRect(), C = nl.firstChild.getBoundingClientRect(); out.push(['No licence, drawn', Math.round(P.width), C.left >= P.left && C.right <= P.right]); } return out; })()"""
async def body(pg, E, chk, w):
  await E("S.deployment.downstream_operators[0].name='Tęczowe Krasnale Spółka Akcyjna'; remember(); goId('map')"); await pg.wait_for_timeout(700)
  for st in ("map", "dnop", "prop"):
    await E("goId('%s')" % st); await pg.wait_for_timeout(900)
    t = await E(INSIDE, BOXES[st])
    chk("%d %s - every closed box's Matrix wholly inside it, centred in its 110px panel (within 1px)" % (w, st), t, t and all(x["inside"] and abs(x["l"] - x["r"]) <= 1 and x["pw"] == 110 for x in t))
    if st == "map" and w > 1000:
      t = await E("[...document.querySelectorAll('#view .cmd>.cmsup')].map(b => Math.round(b.getBoundingClientRect().width))")
      chk("%d map - the Suppliers' closed boxes 250px wide, as every other (510)" % w, t, len(t) > 0 and all(x == 250 for x in t))
    if st != "map":
      t = await E("[...document.querySelectorAll('%s .nm')].map(n => { const lh = parseFloat(getComputedStyle(n).lineHeight); return [n.textContent, Math.round(n.getBoundingClientRect().height / lh), n.scrollHeight <= n.clientHeight + 1]; }).filter(x => /Spółka/.test(x[0]))" % BOXES[st])
      if w > 700 and st == "dnop": chk("%d %s - a long name on two lines, shown whole" % (w, st), t, t and all(x[1] == 2 and x[2] for x in t))
      elif w > 700: chk("%d %s - a long name on no more than two lines in the 250px box" % (w, st), t, t and all(x[1] <= 2 for x in t))
      else: chk("%d %s - a long name no more than two lines" % (w, st), t, t and all(x[1] <= 2 for x in t))
    if st == "dnop":
      t = await E("[...document.querySelectorAll('#view .cdd .dncol>.dnbox:not(.cdopen), #view .cdd .dncol>.dnaddrow')].map(b => Math.round(b.getBoundingClientRect().width))")
      chk("%d dnop - the boxes and the add box %s" % (w, "290px wide" if w > 700 else "at one width"), t, len(set(t)) == 1 and (t[0] == 290 or w <= 700))
      t = await E("[...document.querySelectorAll('#view .cdd .dncol>.dnbox.hasmx')].map(b => { const m = b.querySelector('.cdst'), k = b.querySelector('.k'); return m ? [m.getBoundingClientRect().bottom <= k.getBoundingClientRect().top + 1, Math.abs(m.getBoundingClientRect().right - b.querySelector('.dnmain').getBoundingClientRect().right) <= 16] : null; })")
      chk("%d dnop - the mark in its own row above the kind, at the right" % w, t, t and all(x and x[0] and x[1] for x in t))
    if SHOT: await E("document.querySelector('#view .kicker').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/497 - built, %s, %d.png" % ({"map": "Component Map", "dnop": "Downstream Operators", "prop": "Propagation"}[st], w), full_page=True)
  t = await E(PAIR)
  chk("%d prop - a Supplier's and an Operator's box: the same width, height, panel and type; the Matrix as far from the Deliverable's side" % w, t, t["up"]["w"] == t["down"]["w"] and (w <= 700 or t["up"]["h"] == t["down"]["h"]) and t["up"]["pw"] == t["down"]["pw"] == 110 and t["up"]["k"] == t["down"]["k"] and t["up"]["nm"] == t["down"]["nm"] and abs(t["up"]["toDeliv"] - t["down"]["toDeliv"]) <= 1)
  if w > 700:
    t = await E("[getComputedStyle(document.querySelector('#view .prd')).gridTemplateColumns, Math.min(...[...document.querySelectorAll('#view .prbox')].map(b => Math.round(b.getBoundingClientRect().height))), Math.round(document.querySelector('#view .prsec').getBoundingClientRect().width), Math.round(document.querySelector('#view .cdsec, #view .prsec').getBoundingClientRect().width)]")
    chk("%d prop - columns 250, 250, 250; every box at least 136px high; the panel as wide as the Component Map's" % w, t, t[0] == "250px 250px 250px" and t[1] >= 136 and t[2] >= 1030)
    t = await E(MARKS)
    chk("%d prop - no lane's mark over a box, each at least 5px from the boxes beside it" % w, t, t and not any(x[1] for x in t) and all(x[2] >= 5 for x in t))
  t = await E(FIT)
  chk("%d prop - not read, no URL, changed and No licence fit the panel" % w, t, all(x[2] for x in t))
_prwalk.run("r497", body, (1440, 420))
