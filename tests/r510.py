# everything about a party is edited under the domino: its own record, the records it depends on beside it, opened in the same card
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT510")
PID = "(nm => prParties().find(P => P.nm === nm).id)"
TXT = "(e => { if (!e) return null; const c = e.cloneNode(true); c.querySelectorAll('.obhead, .cmohead, .prbes, .prnmrow, .cmrm, .obfoot').forEach(x => x.remove()); return c.textContent.replace(/\\s+/g, ' ').trim(); })"
FOOT = "(() => { const f = document.querySelector('#view .prcard>.prfoot'); return f ? [...f.querySelectorAll('button')].map(b => [b.className, b.textContent, Math.round(b.getBoundingClientRect().left), Math.round(b.getBoundingClientRect().top)]) : null; })()"
BES = """(() => { const card = document.querySelector('#view .prcard'), C = card.getBoundingClientRect(), up = card.closest('.prdock').classList.contains('up');
  return [...card.querySelectorAll('.prbes')].map(b => { const f = b.previousElementSibling, c = f.querySelector('.dnagf>:last-child, select.cmwho'), F = c.getBoundingClientRect(), B = b.firstElementChild.getBoundingClientRect();
    return {out: b.classList.contains('out'), by: B.top + B.height / 2, fy: F.top + F.height / 2, bx: up ? B.left - C.left : B.right - C.left, fyc: F.top + F.height / 2 - C.top, edge: up ? C.width : 0, cw: C.width, w: Math.round(B.width), gap: up ? B.left - C.right : C.left - B.right, top: B.top, bottom: B.bottom}; }); })()"""
LINES = """(() => { const s = document.querySelector('#view .prcard>svg.prbesl'); return s ? [...s.querySelectorAll('path')].map(p => [p.getAttribute('class'), p.getAttribute('d').match(/-?[\\d.]+/g).map(Number)]) : []; })()"""
async def opened(pg, E, nm, w):
  await E("prSel = null; prEd = null; goId('prop')"); await pg.wait_for_timeout(250); id = await E(PID, nm); await E("prPick", id); await pg.wait_for_timeout(300); return id
async def shot(pg, name, w):
  if SHOT:
    await pg.evaluate("document.querySelector('#view .prdock') && document.querySelector('#view .prdock').scrollIntoView({block: 'start'}); window.scrollBy(0, -40)"); await pg.wait_for_timeout(250)
    await pg.screenshot(path=os.path.join(SHOT, "510 - built, %s, %d.png" % (name, w)))
async def body(pg, E, chk, w):
  await pg.emulate_media(reduced_motion="reduce")
  # the Component Map: the Supplier beside an open Capability opens, and Close goes back; its question stands clear of its buttons
  await E("goId('map')"); await pg.wait_for_timeout(300)
  if w == 1440:
    t = await E("[...document.querySelectorAll('#view .cmd>.cmsup')].map(b => Math.round(b.getBoundingClientRect().width))"); chk("%d map - the Suppliers' closed boxes are 250px wide" % w, t, len(t) > 0 and all(x == 250 for x in t))
  ci = await E("capsOf().findIndex(c => c.name === 'Control Plane')"); await E("capPick", ci); await pg.wait_for_timeout(400)
  t = await E("(b => b && [b.tagName, b.getAttribute('role'), b.tabIndex])(document.querySelector('#view .cmd .cmsup.cmbeside'))"); chk("%d map - the Supplier beside the open Capability is a control" % w, t, t == ["DIV", "button", 0])
  await pg.locator("#view .cmd .cmsup.cmbeside").click(); await pg.wait_for_timeout(500)
  t = await E("[supSel, capSel, !!document.querySelector('#view .cmsupopen')]"); chk("%d map - a click opens the Supplier where it stands, the Capability folding" % w, t, t == ["advisio", None, True])
  t = await E("""(() => { const q = document.querySelector('#view .cmsupopen .cmsoq'), qt = q.querySelector('.qt').getBoundingClientRect(), bs = [...q.querySelectorAll('.seg button')].map(b => b.getBoundingClientRect());
    return {w: Math.round(qt.width), clear: bs.every(b => b.top >= qt.bottom - .5 || b.left >= qt.right - .5)}; })()""")
  chk("%d map - in the Supplier's open box no word lies under a button" % w, t, t["clear"] and t["w"] > 80)
  await pg.locator("#view .cmsupopen .cmclose").click(); await pg.wait_for_timeout(500)
  t = await E("[supSel, capSel === %d, document.activeElement.classList.contains('cmbeside')]" % ci); chk("%d map - Close brings the Capability's open box back" % w, t, t == [None, True, True])
  await pg.keyboard.press("Enter"); await pg.wait_for_timeout(400); t = await E("supSel"); chk("%d map - with the keyboard, Enter opens it" % w, t, t == "advisio")
  await E("supSel = null; capSel = null; supBack = null; draw()")
  if w == 1100: return
  # a second agreement for Tęczowe Krasnale
  await E("(() => { const o = dnList().find(o => o.name === 'Tęczowe Krasnale'); dnDealsW(o).push({agreement: agId(cdAgs()[1]), signed_on: '2026-12-01'}); remember(); })()")
  # the card's foot
  id = await opened(pg, E, "Lunar Logistics", w); await shot(pg, "the card closed", w)
  t = await E(FOOT); chk("%d the foot: Edit <name>, Sync this AIC-DC licence, Close, from the left" % w, t, t and [x[1] for x in t] == ["Edit Lunar Logistics▾", "Sync this AIC-DC licence", "Close"] and (w < 700 or sorted(t, key=lambda x: (x[3], x[2])) == t) and t[2][2] > t[0][2])
  # Edit unfolds the record, as on its own step, the head aside
  await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300)
  t = await E("[prEd, document.querySelector('#view .prcard .pred').getAttribute('aria-expanded'), document.querySelector('#view .prcard .pred .prtri').textContent, !!document.querySelector('#view .prcard .prsyl'), document.activeElement.classList.contains('pred')]")
  chk("%d Edit unfolds the record; the triangle turns up; the red link goes" % w, t, t == ["rec", "true", "▴", False, True])
  here = await E(TXT + "(document.querySelector('#view .prcard .prrec'))"); k = await E("dnList().findIndex(o => o.name === 'Lunar Logistics')")
  await E("goId('dnop'); dnPick(%d)" % k); await pg.wait_for_timeout(300); there = await E(TXT + "(document.querySelector('#view .dnopen'))")
  chk("%d Lunar Logistics: the record's body is the one of Downstream Operators" % w, [here[:80], there[:80]], here and here == there)
  # an answer given there is here, and the other way round
  await pg.locator("#view .dnopen .dnlicq .seg button", has_text="no").click(); await pg.wait_for_timeout(200)
  await opened(pg, E, "Lunar Logistics", w)
  t = await E("[!!document.querySelector('#view .prdock'), document.querySelector('#view .prdock .prhalf .pr-nolic') ? 'nolic' : 'mx']"); chk("%d an answer given on Downstream Operators shows in the domino" % w, t, t == [True, "nolic"])
  await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(250); await pg.locator("#view .prrec .dnlicq .seg button", has_text="yes").click(); await pg.wait_for_timeout(300)
  t = await E("dnList()[%d].has_own_licence" % k); chk("%d an answer given here stands on the other step" % w, t, t is True)
  t = await E("[prEd, !!document.querySelector('#view .prdock .prhalf .nmx')]"); chk("%d ... and the domino follows without closing" % w, t, t == ["rec", True])
  # a dot changed below changes the tile, the band and the mark, without a click elsewhere
  b0 = await E("(() => { const k = document.querySelector('#view .prdock'); return [k.querySelector('.prhalf .matrix').outerHTML, [...k.querySelectorAll('path.prband')].map(p => p.getAttribute('class')).join(), k.querySelector('.prseam').textContent]; })()")
  await pg.locator("#view .prrec .matrix.hand tr[data-l='O'] td:nth-child(3) button").click(); await pg.wait_for_timeout(300)
  b1 = await E("(() => { const k = document.querySelector('#view .prdock'); return [k.querySelector('.prhalf .matrix').outerHTML, [...k.querySelectorAll('path.prband')].map(p => p.getAttribute('class')).join(), k.querySelector('.prseam').textContent, !!document.querySelector('#view .prrec')]; })()")
  chk("%d a dot changed below: the tile, the band and the mark change at once" % w, [b0[1:], b1[1:]], b0[0] != b1[0] and b0[1] != b1[1] and b0[2] != b1[2] and b1[3])
  await pg.locator("#view .prrec .matrix.hand tr[data-l='O'] td:nth-child(3) button").click(); await pg.wait_for_timeout(300)
  # the agreement's page beside, level with its field
  g = await E(BES); ln = await E(LINES)
  if w == 1440:
    chk("%d Lunar Logistics: its agreement's page beside the card, at the left, 48px from it, level with its field" % w, g, len(g) == 1 and g[0]["out"] and abs(g[0]["gap"] - 48) <= 1 and abs(g[0]["by"] - g[0]["fy"]) <= 2)
    chk("%d ... joined by a line with its arrowhead at the card's edge" % w, ln, len(ln) == 2 and abs(ln[0][1][0] - g[0]["bx"]) <= 1 and abs(ln[1][1][2] - g[0]["edge"]) <= 1.5 and abs(ln[1][1][3] - g[0]["fyc"]) <= 2)
  else:
    chk("%d Lunar Logistics: narrow, the page stands in the card's column under its field, with no line" % w, [g, len(ln)], len(g) == 1 and not g[0]["out"] and len(ln) == 0)
  await shot(pg, "the Operator being edited", w)
  # what is typed stays while the agreement is open and after
  await pg.locator("#view .prrec .dnname").click(); await pg.keyboard.press("End"); await pg.keyboard.type(" North", delay=15); await pg.wait_for_timeout(300)
  t = await E("[document.activeElement.classList.contains('dnname'), document.activeElement.value, dnList()[%d].name, document.querySelector('#view .prdock .prhalf .sbtx .nm').textContent, document.querySelector('#view .prcard .pred .prenm').textContent]" % k)
  chk("%d a name typed to its end keeps the focus, and the domino and the link follow" % w, t, t == [True] + ["Lunar Logistics North"] * 4)
  await pg.locator("#view .prrec input.dnsig").click(); await pg.keyboard.type("05122026", delay=20); await pg.wait_for_timeout(300)
  t = await E("[document.activeElement.classList.contains('dnsig'), dnList()[%d].deals[0].signed_on]" % k); chk("%d a date typed to its end keeps the focus" % w, t, t == [True, "2026-12-05"])
  await pg.locator("#view .prrec .prbes .agpage").click(); await pg.wait_for_timeout(300)
  t = await E("[JSON.stringify(prEd), !!document.querySelector('#view .prcard .prbes.on .cdopen'), !!document.querySelector('#view .prcard .prrec'), !!document.querySelector('#view .prcard>.prfoot'), document.querySelectorAll('#view .prcard .prrow').length, (document.querySelector('#view .prbes.on .cdohead .k') || {}).textContent, document.activeElement.className]")
  chk("%d the agreement opens where it stands, the record and its row staying (516)" % w, t, t[0] == '["ag",1]' and t[1] and t[2] and t[3] and t[4] >= 1 and t[5] == "Carrying Agreement" and "cmclose" in t[6])
  t = await E("(() => { const b = document.querySelector('#view .prbes.on .cdopen'); return [!!b.querySelector('.cdpt'), b.querySelector('.cdqt').textContent]; })()"); chk("%d ... with reference as plain words" % w, t, t == [False, "Does it carry the reference?"])
  await shot(pg, "the agreement open", w)
  await pg.locator("#view .prbes.on .cd-form").click(); await pg.keyboard.press("End"); await pg.keyboard.type(" v2", delay=15); await pg.wait_for_timeout(250)
  t = await E("[document.activeElement.classList.contains('cd-form'), cdAgs()[1].form, document.querySelector('#view .prdock .prhalf .sbtx').textContent.includes('API terms v2')]"); chk("%d an agreement renamed here: for every Operator under it, the domino's line too" % w, t, t == [True, "API terms v2", True])
  await pg.locator("#view .prbes.on .cmclose").click(); await pg.wait_for_timeout(300)
  t = await E("[prEd, document.querySelector('#view .prrec .dnname').value, document.querySelector('#view .prrec input.dnsig').value, document.activeElement.classList.contains('agpage')]"); chk("%d Close brings the record back with what was typed" % w, t, t == ["rec", "Lunar Logistics North", "2026-12-05", True])
  await pg.locator("#view .prrec .prbes .agpage").click(); await pg.wait_for_timeout(250)
  await pg.locator("#view .prdock .prhalf").click(); await pg.wait_for_timeout(250); t = await E("prEd"); chk("%d a click on the party's tile brings the record back too" % w, t, t == "rec")
  # Escape: one level at a time
  await pg.locator("#view .prrec .prbes .agpage").click(); await pg.wait_for_timeout(250); seq = []
  for n in range(3):
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(250); seq.append(await E("[JSON.stringify(prEd), prSel]"))
  chk("%d Escape three times: the agreement, the record, the domino" % w, seq, seq[0] == ['"rec"', id] and seq[1] == ["null", id] and seq[2][1] is None)
  # the sync link: the record with its panel, the focus in it
  await opened(pg, E, "Lunar Logistics North", w); await pg.locator("#view .prcard .prsyl").click(); await pg.wait_for_timeout(400)
  t = await E("[prEd, !!document.activeElement.closest('#view .prrec .oblic, #view .prrec .cmurl'), document.querySelectorAll('#view .prdock .oblic').length]"); chk("%d the red link: the record, its sync panel, the focus in it; the panel there once" % w, t, t[0] == "rec" and t[1] and t[2] == 1)
  # an Operator with two agreements: a page at each one's field, or one under another 18px apart
  await opened(pg, E, "Tęczowe Krasnale", w); await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300); g = await E(BES); ln = await E(LINES)
  if w == 1440:
    ok = len(g) == 2 and all(x["out"] for x in g) and (all(abs(x["by"] - x["fy"]) <= 2 for x in g) or abs(g[1]["top"] - g[0]["bottom"] - 18) <= 1) and len(ln) == 4
    chk("%d Tęczowe Krasnale: two pages, at their fields or 18px apart, each joined to its field" % w, [[round(x["by"]), round(x["fy"]), round(x["top"]), round(x["bottom"])] for x in g], ok and all(abs(ln[2 * n + 1][1][3] - g[n]["fyc"]) <= 2 for n in range(2)))
  else:
    chk("%d Tęczowe Krasnale: two pages in the column" % w, len(g), len(g) == 2 and not any(x["out"] for x in g))
  await shot(pg, "the Operator with its agreement beside", w)
  # Unidentified Operators
  await opened(pg, E, "General terms of sale", w); t = await E(FOOT); chk("%d Unidentified Operators: Edit and Close, no sync link" % w, [x[1] for x in t], [x[1] for x in t] == ["Edit Unidentified Operators▾", "Close"])
  await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300); here = await E(TXT + "(document.querySelector('#view .prcard .prrec'))"); uk = await E("dnList().findIndex(o => dnIdent(o) === 'u')")
  await E("goId('dnop'); dnPick(%d)" % uk); await pg.wait_for_timeout(300); there = await E(TXT + "(document.querySelector('#view .dnopen'))")
  chk("%d Unidentified Operators: the record's body is the one of Downstream Operators" % w, [here[:60], there[:60]], here and here == there)
  await opened(pg, E, "General terms of sale", w); await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300)
  await pg.locator("#view .prrec .obfoot button").click(); await pg.wait_for_timeout(400)
  t = await E("[prSel, !!document.querySelector('#view .prdock'), prParties().some(P => P.un)]"); chk("%d removing the party closes the domino, its box gone from the board" % w, t, t == [None, False, False])
  # a Supplier's AI Capability
  await opened(pg, E, "Control Plane", w); await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300)
  here = await E(TXT + "(document.querySelector('#view .prcard .prrec .cmed'))"); nr = await E("[...document.querySelectorAll('#view .prrec .prnmrow .f')].map(f => [f.querySelector('label').textContent, f.querySelector('textarea, input').value])")
  chk("%d Control Plane: Name and Its role in the Deployment as two labelled fields in the first row" % w, nr, nr == [["Name", "Control Plane"], ["Its role in the Deployment", "Runs the fleet"]])
  await E("goId('map'); capPick(%d)" % ci); await pg.wait_for_timeout(300); there = await E(TXT + "(document.querySelector('#view .cmopencard .cmed'))")
  chk("%d Control Plane: the record's body is the one of the Component Map" % w, [here[:80], there[:80]], here and here == there)
  await E("capSel = null; draw()"); await opened(pg, E, "Control Plane", w); await pg.locator("#view .prcard .pred").click(); await pg.wait_for_timeout(300)
  g = await E(BES); ln = await E(LINES)
  if w == 1440:
    chk("%d Control Plane: the Supplier's closed box beside, at the right, 250px, 48px away, level with Who supplies it?" % w, g, len(g) == 1 and g[0]["out"] and g[0]["w"] == 250 and abs(g[0]["gap"] - 48) <= 1 and abs(g[0]["by"] - g[0]["fy"]) <= 2)
    chk("%d ... its line touches both, the arrowhead at the card's edge" % w, ln, len(ln) == 2 and abs(ln[0][1][0] - g[0]["bx"]) <= 1 and abs(ln[1][1][2] - g[0]["edge"]) <= 1.5 and abs(ln[1][1][3] - g[0]["fyc"]) <= 2)
  else:
    chk("%d Control Plane: narrow, the Supplier's box under Who supplies it?, no line" % w, [g, len(ln)], len(g) == 1 and not g[0]["out"] and len(ln) == 0)
  await shot(pg, "the Capability with its Supplier beside", w)
  await pg.locator("#view .prrec .prnmrow .f:nth-child(2) textarea, #view .prrec .prnmrow .f:nth-child(2) input").click(); await pg.keyboard.press("End"); await pg.keyboard.type(" and the yard", delay=15); await pg.wait_for_timeout(250)
  await pg.locator("#view .prrec .prbes .cmsup").click(); await pg.wait_for_timeout(300)
  t = await E("[JSON.stringify(prEd), !!document.querySelector('#view .prcard .prbes.on .cmsupopen'), !!document.querySelector('#view .prcard .prrec'), (document.querySelector('#view .prbes.on .obnm') || {}).textContent, document.activeElement.className]")
  chk("%d the Supplier opens where it stands with its own head, the record staying (516)" % w, t, t[0].startswith('["sup"') and t[1] and t[2] and t[3] == "Advisio" and "cmclose" in t[4])
  t = await E("""(() => { const q = document.querySelector('#view .prbes.on .cmsoq'), qt = q.querySelector('.qt').getBoundingClientRect(), s = q.querySelector('.seg').getBoundingClientRect(); return [qt.right <= s.left + .5 || s.top >= qt.bottom - .5, Math.abs(qt.top - s.top) < 30]; })()""")
  chk("%d ... its question clear of the buttons%s" % (w, ", above them (516)" if w == 1440 else ""), t, t[0] and (not t[1] or w < 700))
  await shot(pg, "the Supplier open", w)
  await pg.locator("#view .prbes.on .cmhf.nm").click(); await pg.keyboard.press("End"); await pg.keyboard.type(" Ltd", delay=15); await pg.wait_for_timeout(300)
  t = await E("[document.activeElement.classList.contains('nm'), capsOf().filter(c => c.supplier && c.supplier.name === 'Advisio Ltd').map(c => c.name), document.querySelector('#view .prdock .prhalf .sbtx').textContent.includes('Advisio Ltd'), supSel]")
  chk("%d a Supplier renamed here is renamed for both its Capabilities, the domino's line too" % w, t, t == [True, ["Control Plane", "Astral Plane"], True, None])
  await pg.locator("#view .prbes.on .cmclose").click(); await pg.wait_for_timeout(300)
  t = await E("[prEd, document.querySelector('#view .prrec .prnmrow .f:nth-child(2) textarea, #view .prrec .prnmrow .f:nth-child(2) input').value, (document.querySelector('#view .prrec .prbes .cmsup .nm') || {}).textContent]")
  chk("%d Close brings the record back with what was typed, the box beside renamed" % w, t, t == ["rec", "Runs the fleet and the yard", "Advisio Ltd"])
  # made a Native one, the pair goes
  await pg.locator("#view .prrec .cmsrc input[type=radio]").first.click(); await pg.wait_for_timeout(400)
  t = await E("[prSel, !!document.querySelector('#view .prdock'), prParties().some(P => P.nm === 'Control Plane')]"); chk("%d made a Native Capability, the domino closes, its box gone" % w, t, t == [None, False, False])
_prwalk.run("r510", body, (1440, 1100, 420))
