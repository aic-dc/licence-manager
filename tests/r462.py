import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT462")
STEPS = [("map", "Component Map", "#view .cmaddrow button.cmadd", ".cmdrl", "#view .cmaddrow .cmdownrow .lk"),
         ("agree", "Carrying the Licence", "#view .cdaddrow .cdadd", ".cdadl", "#view .cdaddrow .stdown .lk"),
         ("dnop", "Downstream Operators", "#view .dnaddrow .cdadd", ".cdadl", "#view .dnaddrow .stdown .lk")]
GEO = """(([box, drop, dl])=>{const b=document.querySelector(box), d=b.querySelector(drop), l=document.querySelector(dl), B=b.getBoundingClientRect(), D=d.getBoundingClientRect(), L=l.getBoundingClientRect(), c=getComputedStyle(b), t=getComputedStyle(b.querySelector('.cmat, .cdat')), dc=getComputedStyle(d), lc=getComputedStyle(l);
  return {border:[c.borderTopStyle, c.borderTopWidth, c.borderTopColor, c.backgroundColor, c.borderTopLeftRadius], title:[t.fontWeight, t.fontSize, t.color], drop:[dc.fontWeight, dc.fontSize, dc.color, D.left>=B.left && D.right<=B.right && D.top>=B.top && D.bottom<=B.bottom, d.textContent],
    dl:[Math.round(L.top-B.bottom), Math.round(L.right-B.right), lc.fontSize, lc.textDecorationLine, lc.color], dlCount: document.querySelectorAll('#view .stdown, #view .cmdownrow').length, outside: [...document.querySelectorAll('#view .cdadl, #view .cmdrl')].filter(x=>!x.closest('button')).length}})"""
DRAG = """(box=>{const b=document.querySelector(box), dt=new DataTransfer(); dt.items.add(new File(['a,b'], 'x.csv', {type:'text/csv'})); b.dispatchEvent(new DragEvent('dragenter', {bubbles:true, cancelable:true, dataTransfer:dt})); b.dispatchEvent(new DragEvent('dragover', {bubbles:true, cancelable:true, dataTransfer:dt})); const c=getComputedStyle(b), out=[c.borderTopStyle, c.borderTopWidth, c.borderTopColor, c.backgroundColor]; b.dispatchEvent(new DragEvent('dragleave', {bubbles:true, cancelable:true, dataTransfer:dt, relatedTarget:document.body})); return out})"""
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1400}, device_scale_factor=2); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False); await pg.wait_for_timeout(500)
      await E("S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-03-03'}]}]; remember()")
      for st, nm, box, drop, dl in STEPS:
        await E("cdPanSet(null); goId('%s')" % st); await pg.wait_for_timeout(700)
        g = await E(GEO, [box, drop, dl])
        chk("%d %s - the frame: 1px dashed #7F9CBF, fill #F4F7FB, radius 8px" % (w, nm), g["border"], g["border"] == ["dashed", "1px", "rgb(127, 156, 191)", "rgb(244, 247, 251)", "8px"])
        chk("%d %s - the title 600 16px #185FA5; the drop line 400 12.5px #4B5563 inside the box, none outside" % (w, nm), [g["title"], g["drop"], g["outside"]], g["title"] == ["600", "16px", "rgb(24, 95, 165)"] and g["drop"][:4] == ["400", "12.5px", "rgb(75, 85, 99)", True] and g["drop"][4].startswith("or drop a spreadsheet of ") and g["outside"] == 0)
        chk("%d %s - the download 8px under the box, its right edge the box's, 13px underlined #185FA5, the only one" % (w, nm), [g["dl"], g["dlCount"]], 0 <= g["dl"][0] <= 12 and abs(g["dl"][1]) <= 1 and g["dl"][2:] == ["13px", "underline", "rgb(24, 95, 165)"] and g["dlCount"] == 1)
        t = await E(DRAG, box); chk("%d %s - a file dragged over: the frame solid 1.5px #1D4F91 (Chrome draws it at 1px), the fill darker" % (w, nm), t, t[0] == "solid" and t[1] in ("1.5px", "1px") and t[2:] == ["rgb(29, 79, 145)", "rgb(230, 237, 246)"])
        t = await E("getComputedStyle(document.querySelector('%s')).borderTopStyle" % box); chk("%d %s - and back to dashed after" % (w, nm), t, t == "dashed")
        if SHOT: await E("document.querySelector('%s').scrollIntoView({block:'center'})" % box); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/462 - built, %s, %d.png" % (nm, w))
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r462", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
