import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r425
SHOT = os.environ.get("SHOT464")
GEO = """(()=>{const R=s=>{const e=document.querySelector(s); return e&&e.getBoundingClientRect()}, p=R('#cdrefp'), n=R('#cdnotp'), o=R('#view .cdopen'), z=s=>{let e=document.querySelector(s); while(e&&e!==document.body){const c=getComputedStyle(e); if(c.zIndex!=='auto'&&c.position!=='static') return +c.zIndex; e=e.parentElement;} return 0};
  return {dRef: Math.round(p.top-o.top), order: n.top>p.top, above: Math.round(o.top-n.bottom), z: [z('#cdrefp'), z('#cdnotp')], veil: z('#view .cdveil')}})()"""
LINE = """(()=>{const s=document.querySelector('#view .cdd>svg.cdptr'), ps=[...s.querySelectorAll('.ptr')]; if(!ps.length) return null; let L=1e9,T=1e9,Rr=-1e9,B=-1e9; ps.forEach(e=>{const r=e.getBoundingClientRect(); L=Math.min(L,r.left);T=Math.min(T,r.top);Rr=Math.max(Rr,r.right);B=Math.max(B,r.bottom)}); const d=document.querySelector('#view .cdd').getBoundingClientRect(), m=/polygon\(0px ([\d.]+)px, [\d.]+px [\d.]+px, [\d.]+px ([\d.]+)px/.exec(s.style.clipPath); if(m){T=Math.max(T,d.top+ +m[1]); B=Math.min(B,d.top+ +m[2]);} const f=document.querySelector('#view>.nav.dock').getBoundingClientRect();
  return {inDiagram: L>=d.left-1&&Rr<=d.right+1&&T>=d.top-1&&B<=d.bottom+1, aboveFoot: B<=f.top+1, clip: s.style.clipPath.startsWith('polygon')}})()"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1000}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r425.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r425.SETUP, True)
      await E("ensureP('A').core=true; remember(); goId('agree')"); await pg.wait_for_timeout(600); await E("cdClose()"); await pg.wait_for_timeout(900)
      before = await E("(()=>{const p=document.querySelector('#cdrefp').getBoundingClientRect(), d=document.querySelector('#view .cdd').getBoundingClientRect(); return Math.round(p.top-d.top)})()")
      await E("cdPick(1)"); await pg.wait_for_timeout(900); g = await E(GEO)
      if w == 1440: chk("1440 - the second agreement open: the reference panel's top level with the box's, the notice panel under it; collapsed, both under the veil (470)", g, abs(g["dRef"]) <= 2 and g["order"] and max(g["z"]) < g["veil"])
      else: chk("420 - the second agreement open: both panels directly above the open box; collapsed, under the veil (470)", g, g["order"] and 0 <= g["above"] <= 40 and max(g["z"]) < g["veil"])
      x, y = await E("(()=>{const e=[...document.querySelectorAll('#view .cdopen .cdpt')].find(x=>x.textContent==='reference'); e.scrollIntoView({block:'center'}); const r=e.getBoundingClientRect(); return [r.left+r.width/2, r.top+r.height/2]})()")
      await pg.mouse.move(x, y); await pg.wait_for_timeout(1000); t = await E(LINE)
      chk("%d - hovering reference: the line lies inside the diagram and above the foot bar, clipped to it" % w, t, t and t["inDiagram"] and t["aboveFoot"] and t["clip"])
      if SHOT: await pg.screenshot(path=SHOT + "/464 - built, reference hovered, %d.png" % w)
      await pg.mouse.move(2, 2); await E("cdClose()"); await pg.wait_for_timeout(900)
      if SHOT: await pg.screenshot(path=SHOT + "/464 - built, box closed, %d.png" % w)
      await E("cdPanSet(null)"); await pg.wait_for_timeout(400)
      after = await E("(()=>{const p=document.querySelector('#cdrefp').getBoundingClientRect(), d=document.querySelector('#view .cdd').getBoundingClientRect(); return Math.round(p.top-d.top)})()")
      chk("%d - the box closed (and the panel collapsed again): the panels back in their place" % w, [before, after], abs(before - after) <= 2)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r464", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
