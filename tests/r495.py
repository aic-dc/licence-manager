# the word Access on its own agreement's arrow: a white pill reading Access, centred where the marked agreement's branch turns down to its page, drawn after every branch
import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r455
SHOT = os.environ.get("SHOT495")
MARKS = r"""(()=>{const svg=document.querySelector('#view .cdd>svg.cdlinks'), kids=[...svg.children], gs=[...svg.querySelectorAll('g.atile')], H=[...svg.querySelectorAll('path.ln')].map(p=>p.getAttribute('d').match(/^M([\d.]+) ([\d.]+) H([\d.]+) V([\d.]+)$/)).filter(Boolean).map(m=>[+m[1], +m[2], +m[3]]);
  const R=e=>e.getBoundingClientRect(), hit=(a,b)=>a.left<b.right-.5&&a.right>b.left+.5&&a.top<b.bottom-.5&&a.bottom>b.top+.5, texts=[...document.querySelectorAll('#view .cdcol>.cdbox .k, #view .cdcol>.cdbox .nm, #view .cdcol>.cdbox .dl, #view .cdcol>.cdbox .cdohead .nm')].map(R);
  const boxes=[...document.querySelectorAll('#view .cdcol>[data-i], #view .cdcol>[data-acc]')];
  return {marks: gs.map(g=>{const r=g.querySelector('rect'), t=g.querySelector('text'), cx=+r.getAttribute('x')+(+r.getAttribute('width'))/2, cy=+r.getAttribute('y')+11, br=H.filter(h=>Math.abs(h[1]-cy)<=1).sort((a,b)=>a[2]-b[2])[0], turn=!!br&&Math.abs((br[0]+br[2])/2-cx)<=1, rr=R(r), tb=R(t);
      return {text: t.textContent, title: g.querySelector('title').textContent, turn: !!turn, holds: tb.left>=rr.left&&tb.right<=rr.right&&tb.top>=rr.top-1&&tb.bottom<=rr.bottom+1, overText: texts.some(x=>hit(x, rr)), overPill: gs.some(o=>o!==g&&hit(R(o.querySelector('rect')), rr))}}),
    lastPath: Math.max(...kids.map((k,i)=>k.tagName==='path'?i:-1)), firstMark: gs.length ? kids.indexOf(gs[0]) : Infinity,
    heads: svg.querySelectorAll('path.hd').length, boxes: boxes.length, rows: new Set(boxes.filter(b=>b.matches('[data-acc]')||(accessOn()&&accMarked(cdAgs()[+b.dataset.i]||{}))).map(b=>Math.round(R(b).top))).size, unmarked: boxes.filter(b=>!(b.matches('[data-acc]')||b.classList.contains('cdaccm')||(accessOn()&&accMarked(cdAgs()[+b.dataset.i]||{})))).length}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 900 else str(got)[:900] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r455.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r455.SETUP); await pg.wait_for_timeout(900)
      for state, js, n in (("one marked", "", 1), ("two marked", "cdAgs()[1]._access={free:true, terms:true}; remember(); draw()", 2),
                           ("a marked one open", "cdPick(0)", 2), ("none marked", "cdClose(); cdAgs().forEach(a=>delete a._access); remember(); draw()", 1)):
        if js: await E(js); await pg.wait_for_timeout(900)
        t = await E(MARKS); m = t["marks"]
        chk("%d %s - one mark a row of the Access agreements (511), each reading Access, titled Access, the word inside its pill" % (w, state), m, len(m) == t["rows"] and all(x["text"] == "Access" and x["title"] == "Access" and x["holds"] for x in m))
        chk("%d %s - each in the middle of the piece before its row's first arrow turns down (511)" % (w, state), [x["turn"] for x in m], all(x["turn"] for x in m))
        chk("%d %s - drawn last: no path after a mark" % (w, state), [t["lastPath"], t["firstMark"]], t["lastPath"] < t["firstMark"])
        chk("%d %s - every agreement has its arrowhead, a marked one too (511)" % (w, state), [t["heads"], t["boxes"]], t["heads"] == t["boxes"])
        chk("%d %s - no pill over a page's text or another pill" % (w, state), [[x["overText"], x["overPill"]] for x in m], not any(x["overText"] or x["overPill"] for x in m))
        if SHOT: await E("document.querySelector('#view .cdd').scrollIntoView({block:'start'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/495 - built, %s, %d.png" % (state, w))
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r495", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
