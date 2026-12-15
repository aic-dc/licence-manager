import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT453")
LONG = "Master services agreement for the integration of the Moon Box interface into products supplied onward by reseller abroad"
OPS = """(()=>{const g=cdAgs(); g.push({form:'General terms of sale', dealing:'Moon Box to consumers', carriage:'referenced'}); const id=a=>agId(a); S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:id(g[0]), signed_on:'2025-03-03'}]}, {name:'Orbit Apps', has_own_licence:false, deals:[{agreement:id(g[0]), signed_on:'2025-04-01'},{agreement:id(g[1]), signed_on:'2024-06-12'}]}, {unidentified:true, deals:[{agreement:id(g[2])}]}]; remember(); draw()})()"""
# for each node: its name, and the Operators its arrows reach (by the arrows' end points)
ARROWS = """(()=>{const d=document.querySelector('#view .cdd.dnd'), D=d.getBoundingClientRect(), ns=[...d.querySelectorAll('.dncol>.dnnode')], bs=[...d.querySelectorAll('.dncol>.dnbox')], ps=[...d.querySelectorAll('svg.cdlinks path.dnl')].map(p=>{const v=p.getAttribute('d').match(/-?[\\d.]+/g).map(Number); return {sx:v[0]+D.left, sy:v[1]+D.top, ex:v[v.length-1]+7+D.left, ey:v[v.length-2]+D.top}});
  const inR=(x,y,r,m)=>x>=r.left-m&&x<=r.right+m&&y>=r.top-m&&y<=r.bottom+m, nm=b=>(b.querySelector('.dnmain>.nm')||b.querySelector('.dnmain>.k')).firstChild.nodeValue;
  return ns.map(n=>{const r=n.getBoundingClientRect(); return [n.getAttribute('aria-label'), ps.filter(p=>inR(p.sx,p.sy,r,2)).map(p=>{const b=bs.find(b=>inR(p.ex,p.ey,b.getBoundingClientRect(),2)); return b?nm(b):null}).sort()]})})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got if len(str(got)) < 700 else str(got)[:700] + "…"); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(500); await E(OPS); await pg.wait_for_timeout(700)
      t = await E("[...document.querySelectorAll('#view .dncol>.dnnode')].map(n=>[n.getAttribute('aria-label'), n.title, (n.querySelector('.pk')||{}).textContent||null])")
      chk("%d - three nodes in the agreements' order, the Pre-existing one marked" % w, t, t == [["API terms", "API terms", None], ["Reseller agreement 2024", "Reseller agreement 2024", "Pre-existing"], ["General terms of sale", "General terms of sale", None]])
      t = await E(ARROWS)
      chk("%d - arrows from API terms to both, from the Reseller node to Orbit Apps, from General terms to the unidentified box" % w, t, t == [["API terms", ["Lunar Logistics", "Orbit Apps"]], ["Reseller agreement 2024", ["Orbit Apps"]], ["General terms of sale", ["Unidentified Operators"]]])
      t = await E("(()=>{const ps=[...document.querySelectorAll('#view svg.cdlinks path.dnl')].map(p=>p.getAttribute('d').match(/-?[\\d.]+/g).map(Number)), ends=ps.map(v=>v[v.length-2]); return [ends.length, new Set(ends.map(String)).size]})()")
      chk("%d - Orbit Apps' two arrows join its box at distinct points" % w, t, t[0] == 4 and t[1] == 4)
      t = await E("(()=>{const n=document.querySelector('#view .dnnode'), r=n.getBoundingClientRect(), D=document.querySelector('#view .cdd.dnd').getBoundingClientRect(), fr=document.querySelector('#view .cdframe').getBoundingClientRect(); return [Math.round(r.width), getComputedStyle(n).borderTopColor, getComputedStyle(n).backgroundColor, getComputedStyle(n).borderTopLeftRadius, getComputedStyle(n).fontSize, getComputedStyle(n).color]})()")
      chk("%d - a node: at most 200px, its border, ground, radius, 12px, its colour" % w, t, t[0] <= 200 and t[1:] == ["rgb(157, 180, 204)", "rgb(244, 247, 251)", "14px", "12px", "rgb(31, 41, 55)"])
      if SHOT: await E("document.querySelector('#view .cdd.dnd').scrollIntoView({block:'start'})"); await pg.screenshot(path=SHOT + "/453 - built, three agreements, %d.png" % w, full_page=True)
      await E("cdAgs()[2].form=%r; remember(); draw()" % LONG); await pg.wait_for_timeout(500)
      t = await E("(()=>{const n=[...document.querySelectorAll('#view .dnnode')].pop(), s=n.querySelector('.nn'), lh=parseFloat(getComputedStyle(s).lineHeight); return [n.title, n.getAttribute('aria-label'), Math.round(s.getBoundingClientRect().height/lh), s.scrollHeight > s.clientHeight + 1, getComputedStyle(s).webkitLineClamp]})()")
      chk("%d - a 120-character name: two lines, cut with an ellipsis, the whole name in title and aria-label" % w, t, len(LONG) == 120 and t[0] == LONG and t[1] == LONG and t[2] == 2 and t[3] and t[4] == "2")
      if SHOT: await pg.screenshot(path=SHOT + "/453 - built, a long name, %d.png" % w, full_page=True)
      await pg.locator("#view .dnnode").first.click(); await pg.wait_for_timeout(700)
      t = await E("[S.at, cdSel, (document.querySelector('#view .cdopen .cd-form')||{}).value]")
      chk("%d - clicking a node opens the agreement in Carrying the Licence" % w, t, t == ["agree", 0, "API terms"])
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r453", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
