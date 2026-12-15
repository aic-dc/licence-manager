# shared probes for the spine rule (485), no column heads (486) and the one Matrix (487)
EDGES = """(() => { const px = v => parseFloat(v) || 0, out = [];
  const one = (sel, kind) => document.querySelectorAll(sel).forEach(b => { const s = getComputedStyle(b), mx = b.querySelector('.nmx'), nm = b.querySelector('.nm, .obnm'), M = mx && mx.getBoundingClientRect(), N = nm && nm.getBoundingClientRect();
    out.push({kind, nm: nm ? nm.textContent.slice(0, 30) : null, L: px(s.borderLeftWidth), R: px(s.borderRightWidth), T: px(s.borderTopWidth), tc: s.borderTopColor, lc: s.borderLeftColor, rc: s.borderRightColor, side: M && N && M.width ? (M.left >= N.right - 1 ? 'right' : M.right <= N.left + 1 ? 'left' : 'centre') : null}); });
  one('#view .cmd .cmcap:not(.dyel):not(.cmopencard)', 'up'); one('#view .cmd>.cmsup', 'up'); one('#view .cdd .prcol.up>.prbox', 'up');
  one('#view .cdd.cdag .cdcol>.cdbox:not(.cdopen), #view .cdd .agpage', 'page'); one('#view .cdd.cdagree:not(.cdag) .cdcol>.cdbox, #view .cdd:not(.prd):not(.dnd):not(.cdag) .cdcol>.cdbox', 'down'); one('#view .cdd .dncol>.dnbox', 'down'); one('#view .cdd .prcol.dn>.prbox', 'down');
  one('#view .cmd .cmcap.dyel:not(.cmopencard), #view .cddv', 'deliv');
  return out; })()"""
GOLD = "rgb(201, 162, 39)"
def edges_ok(es):
  bad = []
  for e in es:
    if e["kind"] == "up" and not (e["L"] == 4 and e["R"] <= 1 and e["side"] in (None, "right")): bad.append(e)
    if e["kind"] == "down" and not (e["R"] == 4 and e["L"] <= 1 and e["side"] in (None, "left")): bad.append(e)
    if e["kind"] == "page" and not (e["L"] <= 1 and e["R"] <= 1 and e["T"] <= 1): bad.append(e)  # agreements as pages, no edge (491)
    if e["kind"] == "deliv" and not (e["T"] == 5 and e["tc"] == GOLD and e["L"] <= 1 and e["R"] <= 1): bad.append(e)
  return bad
MATRICES = """(() => { const n = mxNat(), r0 = n.w / n.h, ok = new Set(['TABLE', 'TBODY', 'TR', 'TD']);
  return [...document.querySelectorAll('#view .matrix, .clcard .matrix')].filter(m => m.getBoundingClientRect().width > 0).map(m => { const r = m.getBoundingClientRect(), rows = [...m.querySelectorAll('tr')];
    const odd = [...m.querySelectorAll('*')].filter(e => !(ok.has(e.tagName) || (e.tagName === 'SPAN' && e.classList.contains('m')) || (e.tagName === 'BUTTON' && e.classList.contains('mk')))).map(e => e.tagName + '.' + e.className);
    const nx = m.closest('.nmx'), lab = (m.getAttribute('aria-label') || '') + ' ' + (nx && nx.getAttribute('aria-label') || '');
    return {where: (m.closest('[data-pr], [data-cap], [data-k], .prjk, .cmopen, .dnopen, .prwin') || {className: '?'}).className.split(' ').slice(0, 3).join(' '), ratio: Math.abs((r.width / r.height) / r0 - 1), odd, rows: rows.map(x => x.cells[0].textContent).join(''), heads: m.querySelectorAll('th, .mh, thead').length, lab: /Commitment|not held|Licence Matrix/.test(lab)}; }); })()"""
def mx_bad(ms):
  return [m for m in ms if m["ratio"] > .005 or m["odd"] or m["rows"] != "RSOGAV" or m["heads"] or not m["lab"]]
