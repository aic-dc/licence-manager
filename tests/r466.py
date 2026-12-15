import asyncio, os, sys
from playwright.async_api import async_playwright
_T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _T)
import r451
SHOT = os.environ.get("SHOT466")
GEO = """(()=>{const b=document.querySelector('#view .stladdrow .cdadd'), d=document.querySelector('#view .stladdrow .stdown .lk'), l=document.querySelector('#view .cmlist'); if(!b||!d) return null; const B=b.getBoundingClientRect(), D=d.getBoundingClientRect(), c=getComputedStyle(b), t=getComputedStyle(b.querySelector('.cdat')), dl=b.querySelector('.cdadl'), dc=getComputedStyle(d);
  return {frame:[c.borderTopStyle, c.borderTopWidth, c.borderTopColor, c.backgroundColor, c.borderTopLeftRadius], title:[t.fontWeight, t.fontSize, t.color, b.querySelector('.cdat').textContent], drop: !!dl && dl.textContent.startsWith('or drop a spreadsheet of '), dl:[Math.round(D.top-B.bottom), Math.round(D.right-B.right), dc.fontSize, dc.textDecorationLine], scroll:[l.scrollWidth, l.clientWidth], oneLine: document.querySelectorAll('#view .staddrow, #view .stadd').length}})()"""
TITLE = {"map": "+ Add an AI Capability", "agree": "+ Add an agreement", "dnop": "+ Add a Downstream Operator"}
async def main():
  async with async_playwright() as p:
    b = await p.chromium.launch(); ok = True; errs = []
    def chk(name, got, cond):
      nonlocal ok; print(("" if cond else "XX ") + name + ":", got); ok &= bool(cond)
    for w in (1440, 420):
      pg = await b.new_page(viewport={"width": w, "height": 1100}); pg.on("pageerror", lambda e: errs.append(str(e)[:300])); E = pg.evaluate
      await pg.route("http://localhost:9/**", lambda r: r.fulfill(path=r451.PAGE, content_type="text/html"))
      await pg.goto("http://localhost:9/m.html"); await pg.wait_for_timeout(300); await E("PRE_RELEASE=false"); await E(r451.SETUP, False)
      await E("cdAgs().forEach(a=>{a.form=(a.form||'')+' with a long name for the wrapping'; a.dealing='Moon Box supplied to consumers across every market where it trades'}); S.cmView='list'; S.stView={agree:'list', dnop:'list'}; remember()")
      for st in ("dnop", "map", "agree"):
        await E("goId('%s')" % st); await pg.wait_for_timeout(600); g = await E(GEO)
        if st == "dnop": chk("%d - an empty Operators List: its header row and the add box under it" % w, [await E("[document.querySelectorAll('#view .cmlist thead th').length, document.querySelectorAll('#view .cmlist tbody tr').length]"), g and g["title"][3]], g and g["title"][3] == TITLE[st])
        chk("%d %s List - the add box as 462's: dashed 1px #7F9CBF, fill #F4F7FB, radius 8px, title 600 16px #185FA5, drop line inside; no one-line row" % (w, st), g and [g["frame"], g["title"], g["drop"], g["oneLine"]], g and g["frame"] == ["dashed", "1px", "rgb(127, 156, 191)", "rgb(244, 247, 251)", "8px"] and g["title"] == ["600", "16px", "rgb(24, 95, 165)", TITLE[st]] and g["drop"] and g["oneLine"] == 0)
        chk("%d %s List - the download 8px under the box, right edges aligned, 13px underlined" % (w, st), g and g["dl"], g and 0 <= g["dl"][0] <= 12 and abs(g["dl"][1]) <= 1 and g["dl"][2:] == ["13px", "underline"])
        if w == 1440: chk("1440 %s List - no sideways scroll" % st, g and g["scroll"], g and g["scroll"][0] <= g["scroll"][1])
        if SHOT: await E("document.querySelector('#view .stladdrow').scrollIntoView({block:'end'})"); await pg.wait_for_timeout(200); await pg.screenshot(path=SHOT + "/466 - built, %s, list, %d.png" % ({"map": "Component Map", "agree": "Carrying the Licence", "dnop": "Downstream Operators"}[st], w))
        if st == "dnop": await E("S.deployment.downstream_operators=[{name:'Lunar Logistics', has_own_licence:false, deals:[{agreement:agId(cdAgs()[0]), signed_on:'2025-03-03'}]}]; remember()")
      for st, n0, q in (("map", "capsOf().length", "#view .cmlpanel"), ("agree", "cdAgs().length", "#view .stlpanel"), ("dnop", "dnList().length", "#view .stlpanel")):
        await E("goId('%s')" % st); await pg.wait_for_timeout(500); n = await E(n0)
        await pg.locator("#view .stladdrow .cdadd").click(); await pg.wait_for_timeout(700)
        t = await E("[%s, !!document.querySelector('%s'), !!document.querySelector('#view .cmlist'), (S.cmView||'')+'/'+stView('%s'), document.activeElement && !!document.activeElement.closest('%s')]" % (n0, q, st if st != "map" else "agree", q))
        chk("%d %s List - + Add opens the new record over the list, the list staying behind, focus in it" % (w, st), [n, t], t[0] == n + 1 and t[1] and t[2] and t[4])
        await pg.keyboard.press("Escape"); await pg.wait_for_timeout(400)
      await pg.close()
    print("errors:", errs); ok &= not errs
    print("r466", "PASS" if ok else "FAIL")
if __name__ == "__main__": asyncio.run(main())
