import asyncio, os, re
from playwright.async_api import async_playwright
import r479
SHOT = os.environ.get("SHOT506")

# One helper for the four steps: n records in the column, the closed boxes they would have, and the fresh record a test answers.
SET = {
  "agree": "n => { const A = cdAgs(); A.length = 0; for (let i = 0; i < n; i++) A.push({kind: 'Licence agreement', form: 'Agreement ' + i, dealing: 'Moon Box to buyers ' + i, carriage: 'referenced'}); A[n - 1].carriage = undefined; remember(); }",
  "dnop": "n => { const L = S.deployment.downstream_operators, g = agId(cdAgs()[0]); L.length = 0; for (let k = 0; k < n; k++) L.push({name: 'Operator ' + k, has_own_licence: false, deals: [{agreement: g, signed_on: '2026-12-01'}]}); delete L[n - 1].has_own_licence; remember(); }",
  "map": "n => { const C = S.deployment.ai_capabilities; C.length = 1; for (let i = 0; i < n; i++) C.push({name: 'Capability ' + i, part: 'Role ' + i, supplied: true, supplier: {name: 'Supplier ' + (i % 3), related_party: false, has_own_licence: false}}); delete C[n].supplier.has_own_licence; remember(); }",
  "prop": "n => { const L = S.deployment.downstream_operators, m = JSON.parse(JSON.stringify(L.find(o => o.hand_matrix).hand_matrix)), g = agId(cdAgs()[0]); L.length = 0; for (let k = 0; k < n; k++) L.push({name: 'Operator ' + k, has_own_licence: true, hand_matrix: JSON.parse(JSON.stringify(m)), deals: [{agreement: g, signed_on: '2026-12-01'}]}); remember(); }",
}
BOXES = {"agree": "#view .cdcol>.cdbox:not(.cdacc)", "dnop": "#view .dnbox", "map": "#view .cmd .cmcap:not(.deliv)", "prop": "#view .prbox.down"}
LIST = {"agree": "agree", "dnop": "dnop", "map": "map", "prop": "prdown"}
FIND = {"agree": "Agreement 4", "dnop": "Operator 4", "map": "Capability 4", "prop": "Operator 4"}
OTHER = {"agree": None, "dnop": "cdName(cdAgs()[0], 0).slice(2, 9)", "map": "'Supplier 1'", "prop": None}
# The line's skeleton: tags and classes, without the text.
SKEL = "e => { const f = x => x.tagName + '.' + [...x.classList].filter(c => !['on', 'act', 'missing', 'filled', 'done', 'cmst', 'cdst', 'obmk', 'prmk'].includes(c) && !c.startsWith('pr-')).sort().join('.') + '(' + [...x.children].map(f).join(',') + ')'; return f(e); }"

async def show(E, pg, st, n):
  await E(SET[st], n); await E("goId('%s')" % st); await pg.wait_for_timeout(500)

async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []; skel = {}
    def chk(name, got, cond):
      nonlocal ok; print(name + ":", got); ok &= bool(cond)
    for st in ("agree", "dnop", "map", "prop"):
      pg, E, er = await r479.page(b, 1440); L = '#view .lbox[data-lb="%s"]' % LIST[st]
      await show(E, pg, st, 5)
      t = [await E("document.querySelectorAll('%s').length" % BOXES[st]), await E("document.querySelectorAll('%s').length" % L)]
      chk("%s - five records give five boxes and no list" % st, t, t == [5, 0])
      await show(E, pg, st, 6)
      t = [await E("document.querySelectorAll('%s').length" % BOXES[st]), await E("document.querySelectorAll('%s').length" % L)]
      chk("%s - six give one list box and none of the boxes" % st, t, t == [0, 1])
      h6 = await E("document.querySelector('%s').getBoundingClientRect().height" % L)
      t = await E("""(() => { const b = document.querySelector('%s'), hs = [...b.querySelectorAll('.lbbody>.lbh')].map(h => [+h.querySelector('.lbhn').textContent, h]); const lines = [...b.querySelectorAll('.lbl')];
        const per = hs.map(([c, h]) => { let k = 0, e = h.nextElementSibling; while (e && e.classList.contains('lbl')) { k++; e = e.nextElementSibling; } return [c, k]; });
        return {head: b.querySelector('.lbk').textContent, todo: b.querySelector('.lbtodo') ? b.querySelector('.lbtodo').textContent : '', ids: new Set(lines.map(l => l.dataset.id)).size, todoLines: new Set(lines.filter(l => l.querySelector('.missing, .pr-mis, .pr-todo')).map(l => l.dataset.id)).size, per}; })()""" % L)
      chk("%s - the head counts six, the to do count its lines to do, each heading its lines" % st, t, t["head"].startswith("6 ") and t["ids"] == 6 and (t["todo"] == ("%d to do" % t["todoLines"]) if t["todoLines"] else t["todo"] == "") and all(c == k for c, k in t["per"]))
      line = await E("document.querySelector('%s .lbl').outerHTML.length && (%s)(document.querySelector('%s .lbl'))" % (L, SKEL, L)); skel[st] = line
      # search
      await E("document.querySelector('%s').search(%r)" % (L, FIND[st].lower())); await pg.wait_for_timeout(100)
      t = await E("[...document.querySelectorAll('%s .lbl .lbnm')].map(e => e.textContent)" % L)
      chk("%s - a search for part of a name leaves its line" % st, t, t == [FIND[st]])
      if OTHER[st]:
        await E("document.querySelector('%s').search(%s)" % (L, OTHER[st])); await pg.wait_for_timeout(100)
        t = await E("document.querySelectorAll('%s .lbl').length" % L)
        chk("%s - a search for part of %s leaves its lines" % (st, "a Supplier" if st == "map" else "an agreement's name"), t, t == (2 if st == "map" else 6))
      await E("document.querySelector('%s').search('nothing like it')" % L); await pg.wait_for_timeout(100)
      t = await E("[document.querySelectorAll('%s .lbl').length, !document.querySelector('%s .lbnone').hidden]" % (L, L))
      chk("%s - no match: Nothing found." % st, t, t == [0, True])
      await E("document.querySelector('%s').search('')" % L)
      # 600 records: the same height
      await show(E, pg, st, 600)
      t = [h6, await E("document.querySelector('%s').getBoundingClientRect().height" % L), await E("document.querySelector('%s .lbk').textContent" % L), await E("document.querySelectorAll('%s .lbl').length" % L)]
      chk("%s - 600 records: the same height, counted, only the lines in view drawn" % st, t, abs(t[0] - t[1]) < 1 and t[2].startswith("600 ") and t[3] < 40)
      # open, change, close
      await E("document.querySelector('%s .lbsc').scrollTop = 900" % L); await pg.wait_for_timeout(200)
      top = await E("document.querySelector('%s .lbsc').scrollTop" % L)
      await E("document.querySelectorAll('%s .lbl')[3].click()" % L); await pg.wait_for_timeout(700)
      a = await E("[document.querySelectorAll('%s').length, (document.querySelector('%s .lbl.on') || {}).dataset ? document.querySelector('%s .lbl.on').dataset.id : null]" % (L, L, L))
      op = await E("!!document.querySelector('#view .lbright, #view .cmmid.cmopen, #view .prwin')")
      chk("%s - a line opens its record beside the list, which stays, the line lit" % st, [a, op], a[0] == 1 and a[1] and op)
      await E("[...document.querySelectorAll('%s .lbl')].filter(l => !l.classList.contains('on'))[4].click()" % L); await pg.wait_for_timeout(700)
      b2 = await E("(document.querySelector('%s .lbl.on') || {dataset: {}}).dataset.id" % L)
      chk("%s - another line changes the record" % st, [a[1], b2], b2 and b2 != a[1])
      await pg.keyboard.press("Escape"); await pg.wait_for_timeout(700)
      t = await E("[!!document.querySelector('%s .lbl.on'), document.querySelector('%s .lbsc').scrollTop]" % (L, L))
      chk("%s - Escape closes it, the list back at the same scroll" % st, [top, t], not t[0] and abs(t[1] - top) < 2)
      if SHOT:
        await show(E, pg, st, 30); await E("document.querySelector('%s').scrollIntoView({block: 'center'})" % L); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SHOT + "/506 - built, %s, closed, 1440.png" % st, full_page=True)
        await E("document.querySelectorAll('%s .lbl')[1].click()" % L); await pg.wait_for_timeout(800)
        await pg.screenshot(path=SHOT + "/506 - built, %s, one open, 1440.png" % st, full_page=True)
      errs += er; await pg.close()
    # an answer in the open box changes the line's mark (the step's last record is the one left unanswered)
    for st, q in (("agree", "yes"), ("dnop", "no"), ("map", "no")):
      pg, E, er = await r479.page(b, 1440); L = '#view .lbox[data-lb="%s"]' % LIST[st]; await show(E, pg, st, 6)
      lid = await E("(() => { const l = [...document.querySelectorAll('%s .lbl')].find(l => l.querySelector('.missing')); return l ? l.dataset.id : null; })()" % L)
      await E("document.querySelector('%s .lbl[data-id=\"' + %r + '\"]').click()" % (L, lid)); await pg.wait_for_timeout(700)
      await pg.locator("#view .lbright, #view .cmmid.cmopen").get_by_role("button", name=q, exact=True).first.click()
      await pg.wait_for_timeout(600)
      t = await E("(() => { const l = document.querySelector('%s .lbl[data-id=\"%s\"]'); return l ? [l.querySelector('.st').textContent, (document.querySelector('%s .lbtodo') || {}).textContent || ''] : null; })()" % (L, lid, L))
      chk("%s - answered in the open box: its line Done, the head's to do gone" % st, [lid, t], t and t[0].endswith("Done") and t[1] == "")
      errs += er; await pg.close()
    v = list(skel.values()); chk("a line's DOM is the same on the four steps", skel, all(x == v[0] for x in v))
    if SHOT:
      for st in ("agree", "dnop", "map", "prop"):
        pg, E, er = await r479.page(b, 420); L = '#view .lbox[data-lb="%s"]' % LIST[st]; await show(E, pg, st, 30)
        await E("document.querySelector('%s').scrollIntoView({block: 'start'})" % L); await pg.wait_for_timeout(300)
        await pg.screenshot(path=SHOT + "/506 - built, %s, closed, 420.png" % st, full_page=True)
        await E("document.querySelectorAll('%s .lbl')[1].click()" % L); await pg.wait_for_timeout(900)
        await pg.screenshot(path=SHOT + "/506 - built, %s, one open, 420.png" % st, full_page=True); errs += er; await pg.close()
    print("errors:", errs); ok &= not errs
    print("r506", "PASS" if ok else "FAIL")
asyncio.run(main())
