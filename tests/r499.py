# an agreement opens where you are: a click on its page beside an open Operator opens it in the same row on Downstream Operators
import os, sys, re
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
SHOT = os.environ.get("SHOT499")
BOX = "(sel => { const b = document.querySelector(sel); if (!b) return null; const c = b.cloneNode(true); c.querySelectorAll('.cdpt').forEach(p => p.replaceWith(p.textContent)); c.querySelectorAll('.rqdot').forEach(p => p.remove()); c.classList.remove('cdraise', 'landed'); return c.outerHTML.replace(/ aria-describedby=\"[^\"]*\"/g, '').replace(/(fld|cdkl)\\d+/g, '$1').replace(/ style=\"height: [\\d.]+px;\"/g, ''); })"
ST = "[S.at, !!document.querySelector('#view .dnoprow .dnopen'), !!document.querySelector('#view .dnagopen .cdopen'), !!document.querySelector('#view .dnoprow .dnfold'), dnSel, dnAgSel]"
async def body(pg, E, chk, w):
  async def open_ag():
    await E("dnSel = null; dnAgSel = null; goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(700)
    await pg.locator("#view .dnoprow .agpage").first.click(); await pg.wait_for_timeout(700)
  await open_ag(); t = await E(ST)
  chk("%d - a click on the page keeps the step; the agreement opens in the row, the Operator folded beside it" % w, t, t == ["dnop", False, True, True, 0, 0])
  if w > 700:
    g = await E("(() => { const f = document.querySelector('#view .dnfold').getBoundingClientRect(), a = document.querySelector('#view .dnagopen .cdopen').getBoundingClientRect(), hd = [...document.querySelectorAll('#view svg.dntop path.hd')].map(h => h.getBoundingClientRect()); return [Math.round(f.width), Math.round(a.width), a.left > f.right, hd.some(h => Math.abs(h.left - f.right) <= 2)]; })()")
    chk("%d - the Operator folded to 290px at the left, the agreement 540px at the right, the arrow into the Operator" % w, g, g == [290, 540, True, True])
  else:
    g = await E("(() => { const f = document.querySelector('#view .dnfold').getBoundingClientRect(), a = document.querySelector('#view .dnagopen .cdopen').getBoundingClientRect(); return [a.top > f.bottom, Math.abs(a.width - f.width) <= 1]; })()")
    chk("%d - narrow: the folded Operator above, the agreement under it at full width" % w, g, g == [True, True])
  t = await E("[...document.querySelectorAll('#view .dnagopen .cdopen .cdqt')].map(q => [q.textContent, !!q.querySelector('.cdpt')])")
  chk("%d - reference and notice are plain words here" % w, t, t and all(not x[1] for x in t) and any("reference" in x[0] for x in t))
  if SHOT: await E("document.querySelector('#view .dnoprow').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/499 - built, the agreement open, %d.png" % w, full_page=True)
  await pg.locator("#view .dnagopen .cd-dealing").click(); await E("(()=>{const e=document.querySelector('#view .dnagopen .cd-dealing'); e.setSelectionRange(e.value.length, e.value.length)})()"); await pg.keyboard.type(" and resellers", delay=10); await pg.wait_for_timeout(300)
  t = await E("[cdAgs()[0].dealing, document.querySelector('#view .dnagopen .cdohead .obsub').textContent]")
  await E("remember(); draw()"); await pg.wait_for_timeout(300); here = await E(BOX, "#view .dnagopen .cdopen")
  chk("%d - a dealing typed here is the record's" % w, t, t[0] == "Moon Box to integrators and resellers")
  await E("dnClose(); cdSel = null; goId('agree')"); await pg.wait_for_timeout(600)
  t = await E("[...document.querySelectorAll('#view .cdcol>.cdbox[data-i=\"0\"] .dl')].map(x => x.textContent)")
  chk("%d - and shows in Carrying the Licence" % w, t, t == ["Moon Box to integrators and resellers"])
  await E("cdPick(0)"); await pg.wait_for_timeout(700); there = await E(BOX, "#view .cdcol>.cdopen")
  same = here == there
  if not same: k = next((n for n in range(min(len(here), len(there))) if here[n] != there[n]), None); print("diff at", k, here[k - 80:k + 120] if k else "", "|||", there[k - 80:k + 120] if k else "")
  chk("%d - the open box's DOM equals Carrying the Licence's for the same agreement, the two words aside" % w, len(here), same)
  await E("cdClose()"); await pg.wait_for_timeout(500)
  await open_ag(); await pg.locator("#view .dnagopen .cmclose").click(); await pg.wait_for_timeout(500); t = await E(ST)
  f = await E("document.activeElement.matches('#view .dnoprow .agpage')")
  chk("%d - Close brings the Operator back open, the focus on the page" % w, [t, f], t == ["dnop", True, False, False, 0, None] and f)
  await pg.keyboard.press("Enter"); await pg.wait_for_timeout(600); t = await E(ST); f = await E("document.activeElement.matches('#view .dnagopen .cmclose')")
  chk("%d - Enter on the page opens it, the focus on its Close" % w, [t, f], t[2] and f)
  await pg.keyboard.press("Escape"); await pg.wait_for_timeout(500); t = await E(ST)
  chk("%d - Escape brings the Operator back open" % w, t, t == ["dnop", True, False, False, 0, None])
  await open_ag(); v = await E("(() => { const vl = document.querySelector('#view .cdw>.cdveil'); for (let y = 10; y < innerHeight; y += 20) for (let x = 10; x < innerWidth; x += 20) if (document.elementFromPoint(x, y) === vl) return [x, y]; return [0, 0]; })()")
  await pg.mouse.click(v[0], v[1]); await pg.wait_for_timeout(500); t = await E(ST)
  chk("%d - a click outside closes both" % w, t, t == ["dnop", False, False, False, None, None])
  await open_ag(); rm = pg.locator("#view .dnagopen .obfoot button"); await rm.click(); await pg.wait_for_timeout(300)
  if await E("cdAgs().length") == 3: await rm.click(); await pg.wait_for_timeout(500)
  t = await E(ST + ".concat([cdAgs().length, JSON.stringify(dnRows(dnList()[0])), !!document.querySelector('#view .dnopen [data-dnag]')])")
  chk("%d - removing the agreement brings the Operator back, asking for the agreement it deals under" % w, t, t == ["dnop", True, False, False, 0, None, 2, "[{}]", True])
_prwalk.run("r499", body, (1440, 420))
