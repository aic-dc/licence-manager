# the Operators' closed boxes cut down: kind, mark, name, Matrix with its caption; the unidentified named by their first agreement
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk, r479
SHOT = os.environ.get("SHOT488")
BOX = """(nm => { const b = [...document.querySelectorAll('#view .dncol>.dnbox')].find(x => (x.querySelector('.dnmain>.k') || {}).textContent === nm[0] && (!nm[1] || (x.querySelector('.nm') || {}).textContent === nm[1])); if (!b) return null; const n = b.querySelector('.nm'), cs = getComputedStyle(n);
  return {k: b.querySelector('.dnmain>.k').textContent, mark: (b.querySelector('.cdst') || {}).textContent, nm: n.textContent, title: n.title, more: (b.querySelector('.dnmore0') || {}).textContent || null, mx: !!b.querySelector('.cmspine .nmx'), cap: !!b.querySelector('.cmspine .cmscap') === !!partySt(dnList().find(o => o.name === nm[1]) || {}),
    text: b.innerText, ell: [cs.textOverflow, cs.whiteSpace]}; })"""
async def body(pg, E, chk, w):
  await E("dnList()[2].deals.push({agreement: agId(cdAgs()[1])}); remember(); goId('dnop')"); await pg.wait_for_timeout(800)
  t = await E(BOX, ["Downstream Operator", "Tęczowe Krasnale"])
  chk("%d Tęczowe Krasnale: kind, mark, name, Matrix with its caption; no AIC-DC LICENCE, no Under line" % w, t, t and t["mark"] in ("To do", "Done") and t["mx"] and t["cap"] and "AIC-DC Licence" not in t["text"] and not __import__("re").search(r"\bUnder\b", t["text"]))
  t = await E(BOX, ["Unidentified Operators", None])
  chk("%d unidentified under two agreements: the first one's name, and 1 other agreement" % w, t, t and t["nm"] == "General terms of sale" and t["more"] == "and 1 other agreement" and "Under" not in t["text"])
  chk("%d long names end in an ellipsis on one line, the full name in title" % w, t["ell"] + [t["title"]], t["ell"] == ["ellipsis", "nowrap"] and t["title"] == t["nm"])
  if SHOT: await pg.screenshot(path=SHOT + "/488 - built, %d.png" % w, full_page=True)
  await E("dnPick(0)"); await pg.wait_for_timeout(600)
  t = await E("document.querySelector('#view .dnopen').innerText.includes('1 December 2026') || [...document.querySelectorAll('#view .dnopen input')].some(i => i.value === '2026-12-01')"); chk("%d the date still in the open box" % w, t, t)
  await E("dnClose(); S.stView={dnop:'list'}; draw()"); await pg.wait_for_timeout(500)
  t = await E("document.querySelector('#view .cmlist').innerText.includes('1 December 2026') || document.querySelector('#view .cmlist').innerText.includes('2026-12-01')"); chk("%d and in the List" % w, t, t)
  await E("S.stView={}; draw()")
_prwalk.run("r488", body, (1440, 420))
