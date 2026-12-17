import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT475")
FILL = """(()=>{capsOf().push({name:'Sun Box', part:'Lights the yard', supplied:true, supplier:{name:'Helios', related_party:false, has_own_licence:true, its_licence_page:'https://helios.example/l'}}); cdAgs()[1].carriage='notified'; cdAgs()[1].notified_on='2026-12-20'; S.deployment.downstream_operators=[{name:'Tęczowe Krasnale', has_own_licence:true, its_licence_page:'https://tecza.example/aic', deals:[{agreement:agId(cdAgs()[1]), signed_on:'2026-12-17'}]}, {unidentified:true, deals:[{agreement:agId(cdAgs()[0])}]}]; remember()})()"""
BOX = """(sel => { const o = document.querySelector(sel); if (!o) return null; o.scrollIntoView({block:'start'}); const r = o.getBoundingClientRect(), col = o.closest('.dncol, .cdcol, .cmd'), c = col.getBoundingClientRect(),
  hd = o.querySelector('.obhead'), hs = hd && getComputedStyle(hd), k = o.querySelector('.obtop>.k'), ks = k && getComputedStyle(k), nm = o.querySelector('.obnm'), ns = nm && getComputedStyle(nm), sub = o.querySelector('.obsub'),
  foot = o.querySelector('.obfoot'), rows = [...o.querySelectorAll('.obbody .seg')].map(s => { const sr = s.getBoundingClientRect(), row = s.parentElement.getBoundingClientRect(), q = s.parentElement.firstElementChild.getBoundingClientRect(); return [Math.round(sr.width), Math.round(row.right - sr.right), sr.left > q.right, Math.abs(sr.top - row.top) < 20 || Math.abs((sr.top + sr.bottom) / 2 - (q.top + q.bottom) / 2) < 20]; });
  return {w: Math.round(r.width), right: Math.round(c.right - r.right), pad: hs && hs.padding, line: hs && hs.borderBottomWidth, kind: k && [k.textContent, ks.textTransform, ks.color], name: nm && [nm.textContent, ns.fontWeight, ns.fontSize], sub: sub && sub.textContent,
    rows, foot: foot && [foot.textContent, getComputedStyle(foot).textAlign, foot.parentElement === o || foot.parentElement === o.firstElementChild] }; })"""
LIC = """(() => { const l = document.querySelector('#view .dnopen .oblic'); if (!l) return null; const s = getComputedStyle(l); return [s.backgroundColor, s.borderTopWidth + ' ' + s.borderTopColor, s.borderTopLeftRadius, [...l.children].map(x => x.classList.contains('dnlicq') ? 'q' : x.classList.contains('cmsyncp') ? 'sync' : x.classList.contains('cmmx') ? 'matrix' : x.className)]; })()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.route("https://**/*", lambda r: r.fulfill(status=404, body="no"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await E(FILL)
      await E("goId('agree')"); await pg.wait_for_timeout(500); await E("cdPick(1)"); await pg.wait_for_timeout(700)
      t = await E(BOX, "#view .cdcol>.cdopen")
      if w == 1440:
        chk("1440 agreement box: 540px, at the column's right edge", [t["w"], t["right"]], t["w"] == 540 and abs(t["right"]) <= 1)
        chk("its header band: padding, hairline, kind in grey small caps, the name 600 17px", [t["pad"], t["line"], t["kind"], t["name"]], t["pad"] == "14px 20px 12px" and t["line"] == "1px" and t["kind"][0] == "Pre-existing Agreement" and t["kind"][1] == "uppercase" and t["kind"][2] == "rgb(107, 114, 128)" and t["name"][1:] == ["600", "17px"])
        chk("its line of what it is: the dealing", t["sub"], "Moon Box to resellers" in (t["sub"] or ""))
        chk("each yes/no fills a 250px column at the right, beside its question", t["rows"], t["rows"] and all(r[0] == 250 and abs(r[1]) <= 1 and r[2] and r[3] for r in t["rows"]))
        chk("Remove at the foot, right", t["foot"], t["foot"] and t["foot"][0].startswith("Remove") and t["foot"][1] == "right" and t["foot"][2])
      else:
        cw = await E("Math.round(document.querySelector('#view .cdcol').getBoundingClientRect().width)")
        chk("420 agreement box: the full width", [t["w"], cw], t["w"] >= cw - 1)
      if SHOT: await pg.screenshot(path=SHOT + "/475 - built, agreement, %d.png" % w)
      await E("cdClose(); goId('dnop')"); await pg.wait_for_timeout(500); await E("dnPick(0)"); await pg.wait_for_timeout(700)
      t = await E(BOX, "#view .dnoprow>.dnbox.cdopen")
      if w == 1440:
        pgs = await E("(()=>{const o=document.querySelector('#view .dnoprow>.dnbox.cdopen').getBoundingClientRect(), c=document.querySelector('#view .dncol').getBoundingClientRect(), p=[...document.querySelectorAll('#view .dnoprow .agpage')].map(e=>e.getBoundingClientRect()); return p.length ? [Math.round(Math.min(...p.map(r=>r.left)) - o.right), Math.round(c.right - Math.max(...p.map(r=>r.right)))] : null})()")
        chk("1440 Operator box: 540px, its agreement page(s) beside it to the right (492), ending at the column's right edge", [t["w"], pgs], t["w"] == 540 and pgs and pgs[0] > 0 and abs(pgs[1]) <= 1)
        chk("its header: Downstream Operator, the name, Under <agreement> · from <date>", [t["kind"][0], t["name"][0], t["sub"]], t["kind"][0] == "Downstream Operator" and t["name"][0] == "Tęczowe Krasnale" and (t["sub"] or "").startswith("Under ") and " · from 17 December 2026" in t["sub"])
        q = await E("(() => { const q = document.querySelector('#view .dnopen .dnidq'); return q && [q.querySelector('.qt').textContent, !!q.querySelector('.segclr')]; })()")
        chk("the question labelled Operator, with no Clear", q, q == ["Operator", False])
        chk("Identified/Unidentified: two equal halves of 250px", t["rows"][:1], t["rows"] and t["rows"][0][0] == 250 and t["rows"][0][3])
        dd = await E("(() => { const d = document.querySelector('#view .dnopen .dnagdd'), r = d.getBoundingClientRect(), l = d.parentElement.querySelector('label').getBoundingClientRect(); return [Math.round(r.width), r.left > l.right]; })()")
        chk("the agreement dropdown in the 250px column beside its label", dd, dd == [250, True])
        nmf = await E("(() => { const n = document.querySelector('#view .dnopen .dnname'), l = n.parentElement.querySelector('label'); return [n.getBoundingClientRect().top > l.getBoundingClientRect().bottom - 1, Math.round(n.getBoundingClientRect().width), Math.round(n.closest('.obbody').getBoundingClientRect().width) - 40]; })()")
        chk("the name under its label, full width", nmf, nmf[0] and abs(nmf[1] - nmf[2]) <= 2)
        t2 = await E(LIC)
        chk("the licence in a tinted section: question, red sync panel, Matrix", t2, t2 and t2[0] == "rgb(244, 246, 249)" and t2[1] == "1px rgb(227, 232, 238)" and t2[2] == "8px" and t2[3][:3] == ["q", "sync", "matrix"])
        chk("Remove this Operator at the foot", t["foot"], t["foot"] and t["foot"][0] == "Remove this Operator" and t["foot"][1] == "right")
        veil = await E("(() => { const v = document.querySelector('#view .cdveil'), o = document.querySelector('#view .dnbox.cdopen'); return [!!v, v && +getComputedStyle(o).zIndex > +getComputedStyle(v).zIndex || getComputedStyle(o.closest('.cdcol') || o).zIndex]; })()")
        chk("over the veil", veil, veil[0])
      else:
        cw = await E("Math.round(document.querySelector('#view .cdcol').getBoundingClientRect().width)")
        chk("420 Operator box: the full width", [t["w"], cw], t["w"] >= cw - 1)
      if SHOT: await pg.screenshot(path=SHOT + "/475 - built, Operator, %d.png" % w)
      await E("dnClose(); dnPick(1)"); await pg.wait_for_timeout(700)
      t = await E(BOX, "#view .dnoprow>.dnbox.cdopen")
      if w == 1440:
        chk("1440 unidentified Operators: the same box", [t["w"], t["kind"][0], t["pad"], t["foot"] and t["foot"][0]], t["w"] == 540 and t["kind"][0] == "Unidentified Operators" and t["pad"] == "14px 20px 12px" and t["foot"][0] == "Remove these Operators")
      if SHOT: await pg.screenshot(path=SHOT + "/475 - built, unidentified Operators, %d.png" % w)
      await E("dnClose(); goId('map')"); await pg.wait_for_timeout(500); await E("supPick(supKey({name:'Helios'}))"); await pg.wait_for_timeout(800)
      t = await E(BOX, "#view .cmsupopen")
      if w == 1440:
        chk("1440 Supplier box: the same header, Supplies <Capabilities>; as wide as its column, clear of its cards (354)", [t["w"], t["pad"], t["kind"][0], t["name"], t["sub"]], t["w"] >= 200 and t["pad"] == "14px 20px 12px" and t["kind"][0] == "Upstream Supplier" and t["name"][0] == "Helios" and t["sub"] == "Supplies Sun Box.")
        chk("its Related Party answer under its question, the box's full width, in a box under 480px (510)", t["rows"], t["rows"] and abs(t["rows"][0][1]) <= 1 and not t["rows"][0][2] and t["rows"][0][0] >= t["w"] - 60)
      if SHOT: await pg.screenshot(path=SHOT + "/475 - built, Supplier, %d.png" % w)
      await E("supClose()"); i = await E("capsOf().findIndex(c=>c.supplied===true)"); await E("capPick(%d)" % i); await pg.wait_for_timeout(700)
      cw = await E("(() => { const o = document.querySelector('#view .cmopencard'); return o && [Math.round(o.getBoundingClientRect().width), o.classList.contains('obox')]; })()")
      chk("%d the map's capability card stays as it is" % w, cw, cw and cw[0] == (522 if w == 1440 else 292) and not cw[1])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r475", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
