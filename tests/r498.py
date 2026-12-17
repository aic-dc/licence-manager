# the agreement joined to the open Operator: the page's line runs into the open box's right edge, as a Supplier's into its capability, and on to the Operator's Deployments
import os, sys
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import _prwalk
SHOT = os.environ.get("SHOT498")
GEO = r"""(() => { const d = document.querySelector('#view .cdd.dnd'), top = d.querySelector(':scope>svg.dntop'); if (!top) return null; const O = top.getBoundingClientRect(), R = e => e.getBoundingClientRect();
  const segs = []; top.querySelectorAll('path.ln').forEach(p => { let cx = 0, cy = 0; (p.getAttribute('d').match(/[MHV][^MHV]*/g) || []).forEach(c => { const n = c.slice(1).trim().split(/\s+/).map(Number); if (c[0] === 'M') { cx = n[0]; cy = n[1]; } else if (c[0] === 'H') { segs.push([cx, cy, n[0], cy]); cx = n[0]; } else { segs.push([cx, cy, cx, n[0]]); cy = n[0]; } }); });
  const abs = s => [s[0] + O.left, s[1] + O.top, s[2] + O.left, s[3] + O.top], A = segs.map(abs), heads = [...top.querySelectorAll('path.hd')].map(h => { const r = R(h); return [r.left, r.right, (r.top + r.bottom) / 2, r.top, r.bottom]; });
  const ob = d.querySelector('.dnoprow>.dnbox'), B = R(ob), pages = [...d.querySelectorAll('.dnoprow .agpage')], cards = [...d.querySelectorAll('.dncol>.dnbox.dncard')].filter(c => c.dataset.k === ob.parentElement.dataset.k);
  const touches = r => A.some(([x1, y1, x2, y2]) => (Math.abs(Math.min(x1, x2) - r.left) <= 1 || Math.abs(Math.max(x1, x2) - r.left) <= 1 || Math.abs(Math.min(y1, y2) - r.top) <= 1 || Math.abs(Math.max(y1, y2) - r.top) <= 1) && Math.min(y1, y2) <= r.bottom + 1 && Math.max(y1, y2) >= r.top - 1 && Math.min(x1, x2) <= r.right + 1 && Math.max(x1, x2) >= r.left - 1);
  const onRight = r => heads.filter(h => Math.abs(h[0] - r.right) <= 2 && h[2] > r.top && h[2] < r.bottom).length, onBottom = r => heads.filter(h => Math.abs(h[3] - r.bottom) <= 2).length;
  const solid = [ob, ...pages, ...d.querySelectorAll('.dncol>.dnbox:not(.cdopen), .cdframe, .cddv, .dncol>.dnaddrow')].map(R).map(r => [r.left + 1, r.top + 1, r.right - 1, r.bottom - 1]);
  const cross = A.filter(([x1, y1, x2, y2]) => solid.some(([l, t, r, b]) => Math.max(x1, x2) > l && Math.min(x1, x2) < r && Math.max(y1, y2) > t && Math.min(y1, y2) < b)).length;
  let z = e => { while (e && e !== document.body) { const c = getComputedStyle(e); if (c.zIndex !== 'auto' && c.position !== 'static') return +c.zIndex; e = e.parentElement; } return 0; };
  return {pages: pages.map(p => touches(R(p))), box: B.left < R(pages[0]).left ? onRight(B) : onBottom(B), heads: heads.length, cards: cards.map(c => onRight(R(c))), cross, above: z(top) > z(document.querySelector('#view .cdveil')), old: d.querySelectorAll('svg.cdlinks path.dnl').length}; })()"""
MX = "mxNorm([{profile:'O', upstream:false, core:true, downstream:false}])"
CASES = (("one agreement", "", 1, 0), ("two agreements", "S.deployment.downstream_operators[0].deals.push({agreement: agId(cdAgs()[1]), signed_on: '2026-12-03'})", 2, 0),
  ("two Deployments read", "Object.assign(S.deployment.downstream_operators[0], {its_licence_page: 'https://krasnale.example/x', found: [{deliverable: 'Rainbow Planner', page: 'https://krasnale.example/p', matrix: %s}, {deliverable: 'Rainbow Tutor', page: 'https://krasnale.example/t', matrix: %s}]})" % (MX, MX), 2, 2))
async def body(pg, E, chk, w):
  for state, js, np, nc in CASES:
    if js: await E(js + "; remember()")
    await E("dnSel = null; goId('dnop')"); await pg.wait_for_timeout(600); await E("dnPick(0)"); await pg.wait_for_timeout(900)
    t = await E(GEO)
    chk("%d %s - every page on the line; one head into the open box%s; no line through a box, a page or text; above the veil; the old lines gone" % (w, state, ", one into each Deployment's box" if nc else ""), t,
        t and len(t["pages"]) == np and all(t["pages"]) and t["box"] == 1 and (w <= 700 or t["cards"] == [1] * nc) and t["cross"] == 0 and t["above"] and t["old"] == 0 and t["heads"] == (1 + nc if w > 700 else 1))
    if w > 700:
      g = await E("(() => { const d = document.querySelector('#view .dnoprow'), b = d.querySelector(':scope>.dnbox').getBoundingClientRect(), p = d.querySelector('.agpage').getBoundingClientRect(); return [Math.round(p.left - b.right), Math.round(d.getBoundingClientRect().width)]; })()")
      chk("%d %s - the gap 48px, the row 788px" % (w, state), g, g == [48, 788])
    if SHOT: await E("document.querySelector('#view .dnoprow').scrollIntoView({block: 'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/498 - built, %s, %d.png" % (state, w), full_page=True)
_prwalk.run("r498", body, (1440, 420))
