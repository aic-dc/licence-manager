# the add boxes in the diagrams, the Deliverable's line out of the Deployment, Access on each page, the boxes beside the card opening there, and the page and the focus kept on a dot
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _prwalk
SHOT = os.environ.get("SHOT516")
STEPS = (("map", "AI Capability", "AI Capabilities"), ("agree", "agreement", "agreements"), ("dnop", "Downstream Operator", "Downstream Operators"))
KEEP = "window._dep = JSON.stringify(S.deployment)"
# n records on each step; the Component Map counts the Deliverable's own apart
SETN = """(n => { S.deployment = JSON.parse(window._dep); capSel = supSel = cdSel = dnSel = prSel = prEd = null;
  const caps = capsOf(), sp = caps[1]; while (caps.length > n + 1) caps.pop(); while (caps.length < n + 1) caps.push({...JSON.parse(JSON.stringify(sp)), name: 'More ' + caps.length});
  const g = cdAgs(); while (g.length > n) g.pop(); while (g.length < n) g.push({kind: 'Licence agreement', form: 'More terms ' + g.length, dealing: 'Moon Box', carriage: 'referenced'});
  const o = S.deployment.downstream_operators; while (o.length > n) o.pop(); while (o.length < n) o.push({name: 'Operator ' + o.length, has_own_licence: false, deals: g[0] ? [{agreement: agId(g[0]), signed_on: '2026-12-01'}] : []}); remember(); })"""
ADD = """(() => { const R = e => { const r = e.getBoundingClientRect(); return {l: r.left, t: r.top, r: r.right, b: r.bottom, w: r.width, h: r.height}; }, all = [...document.querySelectorAll('#view .stladdrow')], a = all[0]; if (!a) return null; const bt = a.querySelector('.cdadd'), d = a.closest('.cmd, .cdd'), fr = document.querySelector('#view .cmd>.cmframe'), dl = [...document.querySelectorAll('#view .cmdown')];
  const recs = d ? [...d.querySelectorAll(d.matches('.cmd') ? '.cmcap, .lbox' : '.cdcol>.cdbox:not([data-acc]), .cdcol>.lbox')].map(R) : [], svg = d && d.querySelector(':scope>svg.cdlinks'), O = svg && svg.getBoundingClientRect(), num = p => p.getAttribute('d').match(/-?[\\d.]+/g).map(Number);
  return {n: all.length, words: a.textContent, box: R(bt), dash: getComputedStyle(bt).borderTopStyle, diag: !!d, recs, frame: fr ? R(fr) : null, dls: dl.map(R), O: O && {l: O.left, t: O.top}, hd: svg ? [...svg.querySelectorAll('path.hd:not(.acc)')].map(num) : [], dashed: svg ? [...svg.querySelectorAll('path.ln.dash')].map(p => [num(p), getComputedStyle(p).strokeDasharray]) : []}; })()"""
DROP = """(() => { const b = document.querySelector('#view .stladdrow .cdadd'), dt = new DataTransfer(); dt.items.add(new File([(S.at === 'map' ? SH_COLS : S.at === 'agree' ? AG_COLS : DN_COLS).map(c => '"' + c + '"').join(',') + '\\n"Dropped One"\\n'], 'more.csv', {type: 'text/csv'})); const r = b.closest('.stladdrow'), ev = t => b.dispatchEvent(new DragEvent(t, {bubbles: true, cancelable: true, dataTransfer: dt})); ev('dragenter'); ev('dragover'); const on = r.classList.contains('over'), st = getComputedStyle(b).borderTopStyle; ev('drop'); return [on, st, r.classList.contains('over')]; })()"""
OUT = """(() => { const d = document.querySelector('#view .cmd'), s = d.querySelector('svg.cmlinks'), O = s.getBoundingClientRect(), T = d.querySelector('.cmcap.deliv').getBoundingClientRect(), F = d.querySelector('.cmframe').getBoundingClientRect(), n = p => p.getAttribute('d').match(/-?[\\d.]+/g).map(Number), l = s.querySelector('path.ln.out'), h = s.querySelector('path.hd.out'), C = getComputedStyle(l);
  return {ln: n(l), hd: n(h), st: [C.stroke, C.strokeWidth], T: [T.left - O.left, T.top - O.top, T.right - O.left, T.bottom - O.top], F: F.right - O.left}; })()"""
ACC = """(() => { const d = document.querySelector('#view .cdd.cdag'), s = d.querySelector(':scope>svg.cdlinks'), O = s.getBoundingClientRect(), bx = [...d.querySelectorAll('.cdcol>.cdbox')].map(b => { const r = b.getBoundingClientRect(); return {acc: b.matches('[data-acc], .cdaccm'), l: r.left - O.left, r: r.right - O.left, t: r.top - O.top, b: r.bottom - O.top}; });
  return {bx, pills: [...s.querySelectorAll('.atile')].map(g => { const r = g.querySelector('rect'), C = getComputedStyle(r), T = getComputedStyle(g.querySelector('text')), v = k => +r.getAttribute(k); return {x: v('x'), y: v('y'), w: v('width'), h: v('height'), say: [g.getAttribute('aria-label'), g.querySelector('title').textContent, g.querySelector('text').textContent], st: [C.fill, C.stroke, C.strokeWidth, T.fontWeight]}; }), hd: [...s.querySelectorAll('path.hd')].map(p => p.getAttribute('d').match(/-?[\\d.]+/g).map(Number))}; })()"""
MARK = "(n => { S.deployment = JSON.parse(window._dep); cdSel = null; const g = cdAgs(); while (g.length < 5) g.push({kind: 'Licence agreement', form: 'More terms', dealing: 'Moon Box', carriage: 'referenced'}); g.forEach((a, i) => { delete a._access; if (i < n) a._access = {free: true}; }); remember(); goId('agree'); })"
BES = """(() => { const c = document.querySelector('#view .prcard'), C = c.getBoundingClientRect(), b = c.querySelector('.prbes.on'), x = b && b.firstElementChild, B = x && x.getBoundingClientRect(), D = document.querySelector('#view .prd').getBoundingClientRect(), f = b && b.previousElementSibling, F = f && (f.querySelector('.dnagf>:last-child, select.cmwho')).getBoundingClientRect(), up = c.closest('.prdock').classList.contains('up'), s = c.querySelector('svg.prbesl'), L = s ? [...s.querySelectorAll('path')].map(p => [p.getAttribute('class'), p.getAttribute('d').match(/-?[\\d.]+/g).map(Number)]) : [];
  return {rec: !!c.querySelector('.prrec'), on: !!b, n: document.querySelectorAll('#view .prbes.on').length, out: b && b.classList.contains('out'), w: B && B.width, gap: B && (up ? B.left - C.right : C.left - B.right), edge: B && (up ? D.right - B.right : B.left - D.left), raised: x && getComputedStyle(x).boxShadow !== 'none', under: B && B.top >= F.bottom - 1 && B.left >= C.left && B.right <= C.right, top: B && B.top - F.bottom, L, fy: F && F.top + F.height / 2 - C.top, bx: B && (up ? B.left - C.left : B.right - C.left), by: B && [B.top - C.top, B.bottom - C.top], wide: B && x.scrollWidth <= x.clientWidth + 1,
    seg: x ? [...x.querySelectorAll('.seg')].map(g => { const q = g.previousElementSibling || g.parentElement.querySelector('label, .qt'); return g.getBoundingClientRect().top >= q.getBoundingClientRect().bottom - 1; }) : []}; })()"""
GAPS = "(() => { const m = document.querySelector('#view .cmmxbox .matrix.hand'), M = m.getBoundingClientRect(), b = m.closest('.cmmxbox').getBoundingClientRect(); return [M.left - b.left, b.right - M.right]; })()"
DOT = "#view .cmmxbox .matrix.hand button[data-dot='V:core']"
CLR = "(q => { const c = document.querySelector(q + ' .seg>.segclr').getBoundingClientRect(), s = document.querySelector(q + ' .seg').getBoundingClientRect(), w = document.querySelector(q).closest('.cmlic, .oblic').getBoundingClientRect(), nx = document.querySelector(q).nextElementSibling; return [c.top >= s.bottom - .5, c.left >= s.left - 1 && c.right <= s.right + 1, c.left >= w.left && c.right <= w.right && c.bottom <= w.bottom, !nx || c.bottom <= nx.getBoundingClientRect().top + .5]; })"
near = lambda a, b, t=1.5: abs(a - b) <= t
async def shot(pg, name, w, full=True):
  if not SHOT: return
  v = pg.viewport_size
  if full: await pg.set_viewport_size({"width": w, "height": await pg.evaluate("document.documentElement.scrollHeight") + 60})
  await pg.wait_for_timeout(350); await pg.screenshot(path=os.path.join(SHOT, "516 - built, %s, %d.png" % (name, w)), full_page=full)
  if full: await pg.set_viewport_size(v); await pg.wait_for_timeout(250)
async def body(pg, E, chk, w):
  wide = w > 700
  await pg.emulate_media(reduced_motion="reduce"); await E(KEEP)
  # the add box in the diagram
  for n in (0, 1, 5, 6):
    await E(SETN, n)
    for st, one, many in STEPS:
      await E("s => goId(s)", st); await pg.wait_for_timeout(350); a = await E(ADD); say = "%d %s, %d records" % (w, st, n)
      if n == 0 and st == "map" and not a["recs"]: a["recs"] = []
      bx, rc = a["box"], a["recs"]
      chk(say + ": one add box, in the diagram, dashed, with its words", [a["n"], a["words"], a["dash"]], a["n"] == 1 and a["diag"] and a["dash"] == "dashed" and a["words"].startswith("+ Add a") and one in a["words"] and "or drop a spreadsheet of %s here (.xlsx or .csv)" % many in a["words"])
      chk(say + ": the download alone under the diagram, at the right", a["dls"], len(a["dls"]) == 1 and a["dls"][0]["t"] >= bx["b"])
      if st == "map":
        if wide: chk(say + ": 250px, under the last record, inside the Deployment's frame", [bx, a["frame"]], near(bx["w"], 250) and all(bx["t"] >= r["b"] - 1 or bx["l"] >= r["r"] or bx["r"] <= r["l"] for r in rc) and bx["t"] >= max([r["b"] for r in rc] or [0]) and bx["b"] < a["frame"]["b"] and bx["l"] > a["frame"]["l"] and bx["r"] < a["frame"]["r"])
      else:
        x, y = (bx["l"] - a["O"]["l"], bx["t"] - a["O"]["t"]); h = bx["h"]
        if st == "agree": ok = any(near(p[2], x + bx["w"] / 2) and near(p[3], y - 1, 2) for p in a["hd"]); size = near(bx["w"], 200) and near(h, 230)
        else: ok = any(near(p[2], x - 1, 2) and near(p[3], y + h / 2) for p in a["hd"]); size = near(bx["w"], rc[-1]["w"], 2) if rc and n < 6 else True
        chk(say + ": its size, its dashed branch and its whole head", [bx, a["dashed"][:1]], size and ok and len(a["dashed"]) >= 1 and all(d[1] != "none" for d in a["dashed"]))
        if rc: chk(say + ": after the last record", [rc[-1], bx], bx["t"] >= rc[-1]["t"] - 1 and (bx["t"] >= rc[-1]["b"] or bx["l"] >= rc[-1]["r"]))
      if SHOT and n in (0, 5, 6): await shot(pg, "%s, %d records" % ({"map": "Component Map", "agree": "Carrying the Licence", "dnop": "Downstream Operators"}[st], n), w)
  # the drop, and the bar under the List
  await E(SETN, 3)
  for st, one, many in STEPS:
    await E("s => goId(s)", st); await pg.wait_for_timeout(300); n0 = await E("[capsOf().length, cdAgs().length, dnList().length]"); t = await E(DROP); await pg.wait_for_timeout(500)
    got = await E("[!!cmSheet, capsOf().length, cdAgs().length, dnList().length]")
    chk("%d %s: the whole add box takes the drop and shows it" % (w, st), [t, n0, got], t[0] and t[1] == "solid" and not t[2] and (got[0] if st == "map" else got[2 if st == "agree" else 3] == n0[1 if st == "agree" else 2] + 1))
    await E("cmSheet = null; draw()")
    await E("s => { if (s === 'map') S.cmView = 'list'; else (S.stView = S.stView || {})[s] = 'list'; draw(); }", st); await pg.wait_for_timeout(300); a = await E(ADD)
    chk("%d %s: under the List the bar, with the download" % (w, st), [a["n"], a["diag"], len(a["dls"])], a["n"] == 1 and not a["diag"] and len(a["dls"]) == 1 and "or drop a spreadsheet of" in a["words"])
    await E("s => { if (s === 'map') S.cmView = 'map'; else S.stView[s] = 'map'; draw(); }", st)
  # the add box still adds
  await E(SETN, 3)
  for st, one, many in STEPS:
    await E("s => goId(s)", st); await pg.wait_for_timeout(300); await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(400)
    t = await E("[capSel, cdSel, dnSel]"); chk("%d %s: a click opens a new record" % (w, st), t, t[{"map": 0, "agree": 1, "dnop": 2}[st]] is not None); await E("capSel = cdSel = dnSel = null; draw()")
  await E("S.deployment = JSON.parse(window._dep); cmNewDone(); remember(); goId('map')"); await pg.wait_for_timeout(350)
  # the Deliverable goes out of the Deployment
  t = await E(OUT); T = t["T"]
  if wide: ok = near(t["ln"][0], T[2]) and near(t["ln"][1], (T[1] + T[3]) / 2) and near(t["hd"][2], T[2] + 52) and t["hd"][2] > t["F"]
  else: ok = near(t["ln"][0], (T[0] + T[2]) / 2) and near(t["ln"][1], T[3]) and near(t["hd"][3], T[3] + 32)
  chk("%d a line leaves the Deliverable's tile %s" % (w, "at the right, 52px, past the frame" if wide else "down, 32px"), t, ok and t["st"] == ["rgb(107, 114, 128)", "1.5px"])
  # Access, a chip on each page
  for n in (0, 1, 2, 3, 5):
    await E(MARK, n); await pg.wait_for_timeout(350); t = await E(ACC); ac = [b for b in t["bx"] if b["acc"]]
    chk("%d %s: a chip for each page that sets the Access terms, and no other" % (w, n or "none marked"), [len(t["pills"]), len(ac)], len(t["pills"]) == len(ac) == max(1, n))
    ok = all(near(p["x"] + p["w"] / 2, (b["l"] + b["r"]) / 2) and near(p["y"] + p["h"], b["t"] - 10) and p["h"] == 22 and p["say"] == ["Access"] * 3 and p["st"][2] == "1.3px" and p["st"][3] == "600" for p, b in zip(t["pills"], ac))
    head = all(any(near(h[2], (b["l"] + b["r"]) / 2) and near(h[3], b["t"] - 1) and h[1] >= p["y"] + p["h"] for h in t["hd"]) for p, b in zip(t["pills"], ac))
    free = all(p["y"] >= b["b"] + 2 or p["y"] + p["h"] <= b["t"] or p["x"] + p["w"] <= b["l"] or p["x"] >= b["r"] for p in t["pills"] for b in t["bx"])
    chk("%d %s: on its branch, 2px under the line, its head whole, touching no page" % (w, n or "none marked"), [t["pills"][:2], ac[:2]], ok and head and free)
    if n in (0, 2): await shot(pg, "Access, %s" % ("none marked" if not n else "two pages"), w)
  await E("S.deployment = JSON.parse(window._dep); remember()")
  # Propagation: the boxes beside open where they stand
  for nm, kind, closed, field in (("Control Plane", "the Supplier", ".cmsup", "Its role"), ("Lunar Logistics", "the agreement", ".agpage", "")):
    up = kind == "the Supplier"
    await E("prSel = null; prEd = null; goId('prop')"); await pg.wait_for_timeout(250); await E("nm => prPick(prParties().find(P => P.nm === nm).id)", nm); await pg.wait_for_timeout(300); await E("prEdit()"); await pg.wait_for_timeout(300)
    who = "#view .prcard .prrec " + (".prnmrow .cmhf.pt" if up else ".dnname"); typed = "Runs the whole fleet" if up else "Lunar Logistics Ltd"
    await pg.locator(who).fill(typed); await pg.wait_for_timeout(500)
    await pg.locator("#view .prcard .prbes " + closed).click(); await pg.wait_for_timeout(350); y = await E("scrollY"); t = await E(BES)
    chk("%d %s opens where it stands, raised, the card open beside it" % (w, kind), t, t["on"] and t["rec"] and t["n"] == 1 and t["raised"] and t["wide"])
    chk("%d %s: what was typed in the card is kept" % (w, kind), await pg.locator(who).input_value(), await pg.locator(who).input_value() == typed)
    chk("%d %s: each question above its yes/no" % (w, kind), t["seg"], len(t["seg"]) >= 1 and all(t["seg"]))
    if wide:
      ln = [p for c, p in t["L"] if c.startswith("ln")]; hd = [p for c, p in t["L"] if c.startswith("hd")]
      chk("%d %s: 48px from the card, to the board's edge, its line from the open box to the field" % (w, kind), [t["w"], t["gap"], t["edge"], t["L"], t["fy"]], near(t["gap"], 48) and near(t["edge"], 0) and t["w"] > 250 and near(ln[0][0], t["bx"]) and near(hd[0][3], t["fy"]) and t["by"][0] < ln[0][1] < t["by"][1])
    else: chk("%d %s: under the field that names it, in the card" % (w, kind), t["under"], t["under"] and not t["out"])
    await shot(pg, "%s beside the card" % ("Advisio" if up else "an agreement"), w)
    await pg.evaluate("document.querySelector('#view .prbes.on').scrollIntoView({block: 'center'})"); await shot(pg, "%s beside the card, near" % ("Advisio" if up else "an agreement"), w, False)
    # a change there reaches the record beside it, without losing the focus or moving the page
    y = await E("scrollY"); nm2 = "#view .prbes.on " + (".cmhf.nm" if up else ".cd-form"); await pg.locator(nm2).click(); await pg.keyboard.press("End"); await pg.keyboard.type(" Two", delay=60); await pg.wait_for_timeout(600)
    g = await E("""q => [document.activeElement === document.querySelector(q), document.querySelector(q).value, document.querySelector('#view .prbes.on .obnm').textContent, (document.querySelector('#view .prcard select.cmwho') || {selectedOptions: [document.querySelector('#view .prcard [data-dnag]')]}).selectedOptions[0].textContent]""", nm2)
    full = "Advisio Two" if up else "API terms Two"; chk("%d %s: renamed there, renamed in the field, the focus kept" % (w, kind), g, g[0] and g[1] == full and g[2] == full and full in g[3])
    no = pg.locator("#view .prbes.on .seg button", has_text="no").first; await no.evaluate("e => e.scrollIntoView({block: 'center'})"); await pg.wait_for_timeout(250); y = await E("scrollY"); await no.click(); await pg.wait_for_timeout(400)
    g = [await E("scrollY"), await E("!!document.querySelector('#view .prbes.on') && !!document.querySelector('#view .prrec')")]; chk("%d %s: an answer there leaves it open and the page where it was" % (w, kind), [y, g], near(g[0], y) and g[1])
    # Close, its head, Escape
    async def back(how):
      t = await E("[!!document.querySelector('#view .prbes.on'), !!document.querySelector('#view .prrec'), prEd, !!document.activeElement.closest('.prbes')]"); chk("%d %s: %s folds it back to its closed box, the record open" % (w, kind, how), t, t == [False, True, "rec", True])
    await pg.locator("#view .prbes.on .cmclose").click(); await pg.wait_for_timeout(300); await back("Close")
    await pg.locator("#view .prcard .prbes " + closed).click(); await pg.wait_for_timeout(300); await pg.locator("#view .prbes.on .obhead .obnm").click(); await pg.wait_for_timeout(300); await back("a second click")
    await pg.locator("#view .prcard .prbes " + closed).click(); await pg.wait_for_timeout(300); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300); await back("Escape")
    await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300); a1 = await E("[prEd, prSel != null]"); await pg.keyboard.press("Escape"); await pg.wait_for_timeout(300); a2 = await E("prSel")
    chk("%d %s: Escape again closes the record, then the domino" % (w, kind), [a1, a2], a1 == [None, True] and a2 is None)
    await E("S.deployment = JSON.parse(window._dep); remember()")
  # a dot: the page still, the focus on it, the Matrix in the middle; Clear inside its section
  await pg.set_viewport_size({"width": w, "height": 900})
  for where, go in (("Component Map", "goId('map'); capPick(capsOf().findIndex(c => c.name === 'Control Plane'))"), ("Downstream Operators", "goId('dnop'); dnSel = dnList().findIndex(o => o.name === 'Lunar Logistics'); draw()"),
                    ("Propagation, a Supplier's", "goId('prop'); prPick(prParties().find(P => P.nm === 'Control Plane').id); prEdit()"), ("Propagation, an Operator's", "prClose(); goId('prop'); prPick(prParties().find(P => P.nm === 'Lunar Logistics').id); prEdit()")):
    await E(go); await pg.wait_for_timeout(500); await E("q => document.querySelector(q).scrollIntoView({block: 'center'})", DOT); await pg.wait_for_timeout(300)
    for how in ("a click", "a second click", "the space bar"):
      y = await E("scrollY"); v = await E("q => document.querySelector(q).getAttribute('aria-checked')", DOT)
      if how == "the space bar": await pg.keyboard.press("Space")
      else: await pg.locator(DOT).click()
      await pg.wait_for_timeout(700); t = await E("q => [scrollY, document.activeElement === document.querySelector(q), document.querySelector(q).getAttribute('aria-checked')]", DOT)
      chk("%d %s: %s on a dot stores it, the page still, the focus on it" % (w, where, how), [y, v, t], near(t[0], y, .6) and y > 0 and t[1] and t[2] != v)
    g = await E(GAPS); chk("%d %s: the Matrix in the middle of its section" % (w, where), g, near(g[0], g[1], 1) and (g[0] > 0 or not wide))
    q = "#view .cmlicq" if where in ("Component Map", "Propagation, a Supplier's") else "#view .dnlicq"; c = await E(CLR, q); chk("%d %s: Clear inside its section%s" % (w, where, "" if where == "Component Map" else ", under its yes/no"), c, all(c[2:] if where == "Component Map" else c))
    if where.startswith("Propagation"): await shot(pg, "the Matrix, %s" % ("a Supplier's Capability" if "Supp" in where else "an Operator"), w, False)
_prwalk.run("r516", body, (1440, 420))
