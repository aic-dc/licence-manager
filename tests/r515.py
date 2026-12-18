# the term on the agreement: Propagation's shared answer asked in the agreement's box, and the third red panel on Carrying the Licence
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r479
SHOT = os.environ.get("SHOT515")

DN = lambda ls: "(() => { LETTERS.forEach(l => { ensureP(l).downstream = %s.includes(l); }); remember(); draw(); })()" % repr(list(ls))
OPEN = "(i => { cdSel = i; cdPan = null; goId('agree'); })"
ROWS = "[...document.querySelectorAll('#view .cdopen .cdtq')].map(r => [r.dataset.l, r.querySelector('.cdqt').textContent, r.querySelector('.cl').textContent, (r.querySelector('.seg button[aria-pressed=true]') || {}).textContent || null])"
PANEL = "(() => { const p = document.querySelector('#view .cdref.cdtrmp'); return p && {title: p.querySelector('.hd .t').textContent, cite: p.querySelector('.hd .cl').textContent, help: p.querySelector('.help').textContent, txt: p.querySelector('.reftxt').textContent, open: p.classList.contains('on'), i: [...p.parentElement.children].indexOf(p), n: p.parentElement.children.length}; })()"
API = "agId(cdAgs()[1])"
LUN = "prParties().find(P => P.who === 'Lunar Logistics')"
HELP = "It can stand in any agreement: it binds only Recipients who supply Moon Box onward in a product or service of their own."
T1 = "Throughout this agreement, a Recipient that integrates Moon Box into its own product or service supplied onward shall hold the Profile Openness as its own Commitment, under an AIC-DC licence issued for that product or service. Its failure to hold it is a breach that entitles Orbit Works to end this agreement."
T2 = "Throughout this agreement, a Recipient that integrates Moon Box into its own product or service supplied onward shall hold the Profiles Openness and Value as its own Commitments, under an AIC-DC licence issued for that product or service. Its failure to hold any of them is a breach that entitles Orbit Works to end this agreement."

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in ((1440, 1100, 420) if SHOT else (1440, 420)):
      pg, E, er = await r479.page(b, w); await pg.emulate_media(reduced_motion="reduce"); await pg.wait_for_timeout(300)
      E2 = lambda js, *a: E(js, *a)
      async def at(i=1): await E(OPEN + "(%d)" % i); await pg.wait_for_timeout(600)
      ops = await E("JSON.stringify(S.deployment.downstream_operators)")
      # no Profile required Downstream
      await E(DN("")); await at()
      chk("%d no Profile required Downstream: no row, no panel" % w, [await E(ROWS), await E(PANEL)], await E(ROWS) == [] and await E(PANEL) is None)
      # one and two required, no Operator
      await E("(() => { S.deployment.downstream_operators = []; remember(); })()"); await E(DN("O")); await at()
      t = [await E(ROWS), await E(PANEL)]
      chk("%d one required, no Operator: the panel, folded, under the other two, no row" % w, t, t[0] == [] and t[1] and t[1]["title"] == "Suggested term for Downstream Operators" and t[1]["cite"] == "UT.7.1" and t[1]["help"] == HELP and t[1]["txt"] == T1 and not t[1]["open"] and t[1]["i"] == t[1]["n"] - 1)
      if SHOT: await E("cdSel = null; draw()"); await pg.wait_for_timeout(400); await pg.screenshot(path=SHOT + "/515 - built, the third panel folded, %d.png" % w, full_page=True); await at()
      await E(DN("OV")); await pg.wait_for_timeout(400); t = [await E(ROWS), await E(PANEL)]
      chk("%d two required: the two Profiles, still no row" % w, t[1] and t[1]["txt"], t[0] == [] and t[1]["txt"] == T2)
      # the text is 514's, letter for letter
      await E("(() => { S.deployment.downstream_operators = JSON.parse(%s); remember(); })()" % repr(ops)); await E(DN("O"))
      await E("cdSel = null; prSel = null; prEd = null; goId('prop')"); await pg.wait_for_timeout(400); await E("prPick(" + LUN + ".id)"); await pg.wait_for_timeout(500)
      t = [await E("document.querySelector('#view .prcard .cdref .reftxt').textContent"), await E(PANEL)]
      await E("prClose()"); await at(); t[1] = await E(PANEL)
      chk("%d the text equals 514's, letter for letter" % w, t[0] == t[1]["txt"], t[0] == t[1]["txt"] == T1)
      # an Operator under the agreement: a row for each Profile, with Propagation's answer
      await E(DN("OV")); await at(); t = await E(ROWS)
      chk("%d an Operator under API terms: a row for each Profile required Downstream, in the Matrix's order, after the reference, before Access" % w, t, [x[:3] for x in t] == [["O", "Does it carry the term requiring Openness?", "UT.7.1"], ["V", "Does it carry the term requiring Value?", "UT.7.1"]] and await E("(() => { const q = [...document.querySelectorAll('#view .cdopen .obbody>*')], r = q.findIndex(x => x.querySelector && x.querySelector('.cdpt[aria-describedby=cdrefp]')), a = q.findIndex(x => x.classList.contains('cdtq')); return r >= 0 && a > r && q.slice(a).every((x, k) => k < 2 ? x.classList.contains('cdtq') : !x.classList.contains('cdtq')); })()"))
      await E(DN("O")); await at()
      await pg.locator("#view .cdopen .cdtq .seg button", has_text="yes").click(); await pg.wait_for_timeout(400)
      t = await E("[prAns(%s, prReqs(%s).find(r => r.set)), JSON.stringify(S.deployment.propagation)]" % (LUN, LUN))
      chk("%d answered here: Propagation's answer for the agreement" % w, t, t[0] is True and ('"a:' in t[1]))
      await E("cdSel = null; prSel = null; prEd = null; goId('prop')"); await pg.wait_for_timeout(400); await E("prPick(" + LUN + ".id)"); await pg.wait_for_timeout(500)
      t = await E("(document.querySelector('#view .prcard .prpart.mine .seg button[aria-pressed=true]') || {}).textContent")
      chk("%d read there: yes in Propagation's card" % w, t, t == "yes")
      await pg.locator("#view .prcard .prpart.mine .prrow .seg button", has_text="no").click(); await pg.wait_for_timeout(400); await E("prClose()"); await at()
      t = await E(ROWS); chk("%d answered no there: no here" % w, t, t[0][3] == "no")
      await pg.locator("#view .cdopen .cdtq .seg .segclr, #view .cdopen .cdtq .clr, #view .cdopen .cdtq button:has-text('Clear')").first.click(); await pg.wait_for_timeout(400)
      t = [await E(ROWS), await E("prAns(%s, prReqs(%s).find(r => r.set))" % (LUN, LUN))]
      chk("%d cleared here: cleared there" % w, t, t[0][0][3] is None and t[1] is None)
      # never counts on the agreement
      before = await E("[cdTodo(cdAgs()[1]), stepDone('agree'), stepOK('agree'), document.querySelector('#view .stepfoot, #view .foot') && document.querySelector('#view .stepfoot, #view .foot').textContent, document.querySelectorAll('#view .cdopen .rqdot').length, document.querySelector('#view .cdopen .obhead .st, #view .cdopen .obtop .st') && document.querySelector('#view .cdopen .obhead .st, #view .cdopen .obtop .st').textContent]")
      await E("(() => { const id = %s; prPut('a:' + id, 'O:down', true); remember(); draw(); })()" % API); await pg.wait_for_timeout(400)
      after = await E("[cdTodo(cdAgs()[1]), stepDone('agree'), stepOK('agree'), document.querySelector('#view .stepfoot, #view .foot') && document.querySelector('#view .stepfoot, #view .foot').textContent, document.querySelectorAll('#view .cdopen .rqdot').length, document.querySelector('#view .cdopen .obhead .st, #view .cdopen .obtop .st') && document.querySelector('#view .cdopen .obhead .st, #view .cdopen .obtop .st').textContent]")
      chk("%d unanswered or yes, the agreement, the step and its foot are the same, no amber dot" % w, [before, after], before == after and before[4] == 0)
      await E("(() => { prPut('a:' + %s, 'O:down', undefined); remember(); draw(); })()" % API)
      t = [await E("cdTodo(cdAgs()[1])"), await E("prSt(%s)" % LUN)]
      chk("%d unanswered: the agreement not to do, while Propagation says To do" % w, t, not t[0] and t[1] == "todo")
      # one of three answered alone, then all three
      await E("(() => { const L = S.deployment.downstream_operators, lu = L.find(o => o.name === 'Lunar Logistics'); ['Orbit A', 'Orbit B'].forEach(n => L.push({name: n, has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(lu.hand_matrix)), deals: [{agreement: %s, signed_on: '2026-12-01'}]})); remember(); })()" % API)
      ALONE = "(n => { const P = prParties().find(P => P.who === n); prAloneSet(P, prReqs(P).find(r => r.set), true); })"
      await E(ALONE + "('Lunar Logistics')"); await at(); t = await E(ROWS)
      chk("%d one of three answered alone: the row stays" % w, len(t), len(t) == 1)
      await E(ALONE + "('Orbit A')"); await E(ALONE + "('Orbit B')"); await at(); t = await E(ROWS)
      chk("%d all three answered alone: no row" % w, t, t == [])
      await E("(() => { prAgTidy && 0; const A = S.deployment.propagation; Object.keys(A).forEach(k => { Object.keys(A[k]).filter(f => f.endsWith('!')).forEach(f => delete A[k][f]); if (!Object.keys(A[k]).length) delete A[k]; }); S.deployment.downstream_operators = S.deployment.downstream_operators.filter(o => !/^Orbit /.test(o.name || '')); remember(); })()")
      # the Operator removed and put back: the answer kept
      await E("(() => { prPut('a:' + %s, 'O:down', true); remember(); })()" % API)
      await E("(() => { window.__lu = S.deployment.downstream_operators.splice(1, 1)[0]; remember(); })()"); await at(); t = await E(ROWS)
      chk("%d the Operator removed: no row" % w, t, t == [])
      await E("(() => { S.deployment.downstream_operators.splice(1, 0, window.__lu); remember(); })()"); await at(); t = await E(ROWS)
      chk("%d put back: the row, with its answer" % w, t, len(t) == 1 and t[0][3] == "yes")
      # term as reference: hover, focus, tap
      LIT = "(id => [!!document.querySelector('#view .cdref.' + id + '.cdlit'), cdPtr && cdPtr[1]])"
      res = {}
      for word, id in (("reference", "cdrefp"), ("term", "cdtrmp")):
        loc = pg.locator("#view .cdopen .cdpt[aria-describedby=%s]" % id).first; r = []
        await loc.hover(); await pg.wait_for_timeout(450); r.append(await E(LIT + "('%s')" % id)); await pg.mouse.move(2, 2); await pg.wait_for_timeout(200); r.append(await E(LIT + "('%s')" % id))
        await loc.focus(); await pg.wait_for_timeout(450); r.append(await E(LIT + "('%s')" % id)); await E("document.activeElement.blur()"); await pg.wait_for_timeout(200)
        await loc.click(); await pg.wait_for_timeout(450); r.append(await E(LIT + "('%s')" % id)); await E("document.activeElement.blur(); cdPtOff(document.querySelector('#view .cdpt.on'))"); await pg.wait_for_timeout(200)
        res[word] = [[x[0], x[1] == id if x[1] else None] for x in r]
      chk("%d term opens its panel as reference does: hover, leave, focus, tap" % w, res, res["term"] == res["reference"] and res["term"][0][0] and res["term"][2][0])
      if SHOT: await E("cdPanSet('cdtrmp')"); await pg.wait_for_timeout(500); await E("document.querySelector('#view .cdopen').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/515 - built, the agreement open, the term unfolded, %d.png" % w); await E("cdPanSet(null)")
      # the box equal on the three steps, the plain words aside
      SK = "(() => [...document.querySelectorAll('%s .cdtq')].map(r => [r.querySelector('.cdqt').textContent, r.querySelector('.cl').textContent, [...r.querySelectorAll('.seg button')].map(b => b.textContent + b.getAttribute('aria-pressed')).join(','), !!r.querySelector('.cdpt'), getComputedStyle(r).fontSize]))()"
      a1 = await E(SK % "#view .cdopen")
      await E("dnSel = null; dnAgSel = null; cdSel = null; goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(1)"); await pg.wait_for_timeout(600); await E("dnAgOpen(1)"); await pg.wait_for_timeout(600)
      a2 = await E(SK % "#view .dnagopen .cdopen")
      await E("dnSel = null; dnAgSel = null; prSel = null; prEd = null; goId('prop')"); await pg.wait_for_timeout(400); await E("prPick(" + LUN + ".id)"); await pg.wait_for_timeout(500); await E("prSubOpen(['ag', 1])"); await pg.wait_for_timeout(600)
      a3 = await E(SK % "#view .prcard .prbes.on .cdopen")
      chk("%d the rows the same on the three steps; term pointing only on Carrying the Licence" % w, [a1, a2, a3], len(a1) == 1 and [x[:3] + x[4:] for x in a1] == [x[:3] + x[4:] for x in a2] == [x[:3] + x[4:] for x in a3] and a1[0][3] and not a2[0][3] and not a3[0][3])
      if SHOT: await E("document.querySelector('#view .prcard').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(300); await pg.screenshot(path=SHOT + "/515 - built, the agreement in Propagation's card, %d.png" % w)
      errs += er; await pg.close()
    chk("no errors", errs, not errs)
    await b.close(); print("r515", "PASS" if ok else "FAIL")
asyncio.run(main())
